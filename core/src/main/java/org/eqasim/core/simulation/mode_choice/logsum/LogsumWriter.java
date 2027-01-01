package org.eqasim.core.simulation.mode_choice.logsum;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.atomic.AtomicReference;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.matsim.api.core.v01.population.Person;
import org.matsim.api.core.v01.population.Population;
import org.matsim.contribs.discrete_mode_choice.modules.DiscreteModeChoiceModule;
import org.matsim.core.config.Config;
import org.matsim.core.config.groups.ReplanningConfigGroup.StrategySettings;
import org.matsim.core.controler.OutputDirectoryHierarchy;
import org.matsim.core.controler.events.ShutdownEvent;
import org.matsim.core.controler.listener.ShutdownListener;
import org.matsim.core.population.PopulationUtils;

import com.google.inject.Inject;
import com.google.inject.Provider;

/** Writes dmc_logsums.csv. The value of a person who never chooses modes is NaN. */
public class LogsumWriter implements ShutdownListener {
	public static final String FILE_NAME = "dmc_logsums.csv";

	// Before the shutdown listeners of the other modules: they may close the routers and the caches that the evaluation
	// needs. MATSim calls its own listeners earlier in any case: when the evaluation starts, the final files are written,
	// and the Swiss runner has undone its temporary changes of the attributes, the network and the bicycle routes
	private static final double PRIORITY = Double.MAX_VALUE;

	private final static Logger logger = LogManager.getLogger(LogsumWriter.class);

	private final Config config;
	private final Population population;
	private final OutputDirectoryHierarchy outputDirectoryHierarchy;
	private final Provider<LogsumEvaluator> evaluatorProvider;

	@Inject
	public LogsumWriter(Config config, Population population, OutputDirectoryHierarchy outputDirectoryHierarchy,
			Provider<LogsumEvaluator> evaluatorProvider) {
		this.config = config;
		this.population = population;
		this.outputDirectoryHierarchy = outputDirectoryHierarchy;
		this.evaluatorProvider = evaluatorProvider;
	}

	@Override
	public double priority() {
		return PRIORITY;
	}

	@Override
	public void notifyShutdown(ShutdownEvent event) {
		if (event.isUnexpected()) {
			return;
		}

		// A failure here must not cost the other outputs of the run
		try {
			write();
		} catch (InterruptedException e) {
			Thread.currentThread().interrupt();
			logger.error("Interrupted: {} is not written", FILE_NAME, e);
		} catch (Throwable e) {
			logger.error("{} is not written", FILE_NAME, e);
		}
	}

	private void write() throws Throwable {
		long start = System.nanoTime();

		Set<String> choosingSubpopulations = new HashSet<>();

		for (StrategySettings settings : config.replanning().getStrategySettings()) {
			if (DiscreteModeChoiceModule.STRATEGY_NAME.equals(settings.getStrategyName()) && settings.getWeight() > 0) {
				choosingSubpopulations.add(settings.getSubpopulation());
			}
		}

		List<Person> persons = new ArrayList<>(population.getPersons().values());
		boolean[] chooses = new boolean[persons.size()];
		double[] logsums = new double[persons.size()];

		for (int i = 0; i < persons.size(); i++) {
			chooses[i] = choosingSubpopulations.contains(PopulationUtils.getSubpopulation(persons.get(i)));
			logsums[i] = Double.NaN;
		}

		evaluate(persons, chooses, logsums);

		Path path = Path.of(outputDirectoryHierarchy.getOutputFilename(FILE_NAME));

		try (BufferedWriter writer = Files.newBufferedWriter(path, StandardCharsets.UTF_8)) {
			writer.write("person_id;logsum\n");

			for (int i = 0; i < persons.size(); i++) {
				writer.write(persons.get(i).getId().toString() + ";" + Double.toString(logsums[i]) + "\n");
			}
		} catch (IOException e) {
			throw new IOException("Cannot write " + path, e);
		}

		int withoutChoice = 0;
		int infeasible = 0;
		String infeasibleExample = null;

		for (int i = 0; i < persons.size(); i++) {
			if (!chooses[i]) {
				withoutChoice++;
			} else if (Double.isNaN(logsums[i])) {
				infeasible++;
				infeasibleExample = persons.get(i).getId().toString();
			}
		}

		if (infeasible > 0) {
			logger.warn("{} persons have no feasible alternative and their logsum is NaN, for example person {}",
					infeasible, infeasibleExample);
		}

		logger.info("Logsums: {} persons, {} without mode choice, {} without a feasible alternative, {} seconds",
				persons.size(), withoutChoice, infeasible, (System.nanoTime() - start) / 1e9);
	}

	private void evaluate(List<Person> persons, boolean[] chooses, double[] logsums) throws Throwable {
		int numberOfThreads = Math.max(1, config.global().getNumberOfThreads());

		// The split is fixed and there is no shared queue: the bicycle router draws noise from a random generator of
		// its own per thread, so a split that depends on the timing would give other values in each run
		List<Thread> threads = new ArrayList<>(numberOfThreads);
		AtomicReference<Throwable> failure = new AtomicReference<>();

		for (int thread = 0; thread < numberOfThreads; thread++) {
			// Created here, one after the other, because the injection is not meant to run in parallel
			LogsumEvaluator evaluator = evaluatorProvider.get();
			int first = thread;

			threads.add(new Thread(() -> {
				try {
					for (int i = first; i < persons.size() && failure.get() == null; i += numberOfThreads) {
						if (Thread.currentThread().isInterrupted()) {
							return;
						}

						if (chooses[i]) {
							logsums[i] = evaluator.evaluate(persons.get(i));
						}
					}
				} catch (Throwable e) {
					failure.compareAndSet(null, e);
				}
			}, "logsum-" + thread));
		}

		threads.forEach(Thread::start);

		InterruptedException interruption = null;

		for (Thread thread : threads) {
			while (thread.isAlive()) {
				try {
					thread.join();
				} catch (InterruptedException e) {
					// Stop the threads, but do not leave before they have ended
					interruption = e;
					threads.forEach(Thread::interrupt);
				}
			}
		}

		if (interruption != null) {
			throw interruption;
		}

		if (failure.get() != null) {
			throw failure.get();
		}
	}
}
