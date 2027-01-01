package org.eqasim.core.simulation.mode_choice.logsum;

import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Optional;
import java.util.Random;
import java.util.Set;

import org.matsim.api.core.v01.population.Person;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilityCandidate;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilitySelector;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilitySelectorFactory;

/**
 * Decorates a selector factory and adds up the logsums of the tours of one person. The selection stays the one of the
 * original selector. The rules of the utilities (cap and minimum) are those of the MultinomialLogitSelector.
 *
 * Not thread-safe: each evaluator needs its own factory.
 */
public class LogsumSelectorFactory implements UtilitySelectorFactory {
	private final UtilitySelectorFactory delegate;
	private final double maximumUtility;
	private final double minimumUtility;
	private final boolean considerMinimumUtility;

	// Identity, because a trip is only equal to itself
	private final Set<DiscreteModeChoiceTrip> chosenTrips = Collections.newSetFromMap(new IdentityHashMap<>());

	private double logsum = 0.0;
	private boolean noFeasibleAlternative = false;

	public LogsumSelectorFactory(UtilitySelectorFactory delegate, double maximumUtility, double minimumUtility,
			boolean considerMinimumUtility) {
		this.delegate = delegate;
		this.maximumUtility = maximumUtility;
		this.minimumUtility = minimumUtility;
		this.considerMinimumUtility = considerMinimumUtility;
	}

	/** Starts a new person. */
	public void reset() {
		chosenTrips.clear();
		logsum = 0.0;
		noFeasibleAlternative = false;
	}

	/** Sum of the logsums of the tours with a choice. */
	public double getLogsum() {
		return logsum;
	}

	public boolean hasNoFeasibleAlternative() {
		return noFeasibleAlternative;
	}

	/** Whether the trip belongs to a tour whose logsum is in the sum. */
	public boolean isChosen(DiscreteModeChoiceTrip trip) {
		return chosenTrips.contains(trip);
	}

	@Override
	public UtilitySelector createUtilitySelector(Person person, List<DiscreteModeChoiceTrip> tourTrips) {
		UtilitySelector selector = delegate.createUtilitySelector(person, tourTrips);
		List<Double> utilities = new ArrayList<>();

		return new UtilitySelector() {
			@Override
			public void addCandidate(UtilityCandidate candidate) {
				utilities.add(candidate.getUtility());
				selector.addCandidate(candidate);
			}

			@Override
			public Optional<UtilityCandidate> select(Random random) {
				Optional<UtilityCandidate> selected = selector.select(random);

				if (selected.isEmpty()) {
					noFeasibleAlternative = true;
				} else {
					logsum += computeLogsum(utilities);
					chosenTrips.addAll(tourTrips);
				}

				return selected;
			}
		};
	}

	private double computeLogsum(List<Double> utilities) {
		double[] values = utilities.stream() //
				.mapToDouble(Double::doubleValue) //
				.filter(u -> !considerMinimumUtility || u > minimumUtility) //
				.map(u -> Math.min(u, maximumUtility)) //
				.toArray();

		double largest = Double.NEGATIVE_INFINITY;

		for (double value : values) {
			largest = Math.max(largest, value);
		}

		if (largest == Double.NEGATIVE_INFINITY) {
			return largest;
		}

		// Relative to the largest utility, because exp underflows for very low utilities
		double sum = 0.0;

		for (double value : values) {
			sum += Math.exp(value - largest);
		}

		return largest + Math.log(sum);
	}
}
