package org.eqasim;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.zip.GZIPInputStream;

import org.apache.commons.io.FileUtils;
import org.eqasim.TestConfigurator.TestModeAvailability;
import org.eqasim.core.components.config.EqasimConfigGroup;
import org.eqasim.core.simulation.EqasimConfigurator;
import org.eqasim.core.simulation.mode_choice.AbstractEqasimExtension;
import org.eqasim.core.simulation.mode_choice.parameters.ModeParameters;
import org.eqasim.core.simulation.modes.drt.mode_choice.DrtModeAvailabilityWrapper;
import org.eqasim.core.simulation.modes.drt.utils.AdaptConfigForDrt;
import org.eqasim.core.simulation.modes.drt.utils.CreateDrtVehicles;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.matsim.api.core.v01.Scenario;
import org.matsim.api.core.v01.population.Person;
import org.matsim.contribs.discrete_mode_choice.modules.config.DiscreteModeChoiceConfigGroup;
import org.matsim.core.config.CommandLine.ConfigurationException;
import org.matsim.core.config.Config;
import org.matsim.core.config.ConfigUtils;
import org.matsim.core.controler.Controler;
import org.matsim.core.router.TripStructureUtils;
import org.matsim.core.scenario.ScenarioUtils;

public class TestLogsumOutput {
	private static final String ROOT = "melun_logsum_test";
	private static final String LOGSUMS = "dmc_logsums.csv";

	// The only files that may differ: they hold clock times or the configuration
	private static final Set<String> IGNORED = Set.of("logfile.log", "logfileWarningsErrors.log", "stopwatch.csv",
			"output_config.xml", "output_config_reduced.xml");

	// Two runs without the option already write the lines of these files in another order, so only the lines are
	// compared for them
	private static final List<String> UNORDERED = List.of("events.xml.gz", "eqasim_activities.csv", "eqasim_legs.csv",
			"eqasim_trips.csv", "eqasim_drt_vehicle_activities.csv", "eqasim_drt_vehicle_movements.csv");

	@Before
	public void setUp() throws IOException {
		URL fixtureUrl = getClass().getClassLoader().getResource("melun");
		FileUtils.copyDirectory(new File(fixtureUrl.getPath()), new File(ROOT + "/input"));
	}

	@After
	public void tearDown() throws IOException {
		FileUtils.deleteDirectory(new File(ROOT));
	}

	private static Config loadConfig() {
		return ConfigUtils.loadConfig(ROOT + "/input/config.xml");
	}

	private static Config loadRobotaxiConfig() throws Exception {
		CreateDrtVehicles.main(new String[] { //
				"--network-path", ROOT + "/input/network.xml.gz", //
				"--output-vehicles-path", ROOT + "/input/drt_vehicles.xml.gz", //
				"--vehicles-number", "50" });

		AdaptConfigForDrt.main(new String[] { //
				"--input-config-path", ROOT + "/input/config.xml", //
				"--output-config-path", ROOT + "/input/config_drt.xml", //
				"--vehicles-paths", ROOT + "/input/drt_vehicles.xml.gz", //
				"--eqasim-configurator", TestConfigurator.class.getName() });

		return ConfigUtils.loadConfig(ROOT + "/input/config_drt.xml");
	}

	private static Scenario run(Config config, String outputPath, boolean writeLogsums, String selector)
			throws ConfigurationException {
		EqasimConfigurator configurator = new TestConfigurator();
		configurator.updateConfig(config);

		config.controller().setOutputDirectory(outputPath);
		config.controller().setLastIteration(1);
		// MATSim's DRT module leaves the files of its pictures open, and Windows does not delete open files
		config.controller().setCreateGraphsInterval(0);
		EqasimConfigGroup.get(config).setTravelTimeRecordingInterval(1000);
		EqasimConfigGroup.get(config).setWriteLogsums(writeLogsums);

		if (selector != null) {
			DiscreteModeChoiceConfigGroup.getOrCreate(config).setSelector(selector);
		}

		Scenario scenario = ScenarioUtils.createScenario(config);
		configurator.configureScenario(scenario);
		ScenarioUtils.loadScenario(scenario);
		configurator.adjustScenario(scenario);

		Controler controller = new Controler(scenario);
		configurator.configureController(controller);
		controller.addOverridingModule(new AbstractEqasimExtension() {
			@Override
			protected void installEqasimExtension() {
				bind(ModeParameters.class);
				bindModeAvailability("DefaultModeAvailability")
						.toInstance(new DrtModeAvailabilityWrapper(config, new TestModeAvailability()));
			}
		});
		controller.run();

		return scenario;
	}

	@Test
	public void writesTheLogsumsAndChangesNothingElse() throws Exception {
		Scenario scenario = run(loadConfig(), ROOT + "/with", true, null);
		run(loadConfig(), ROOT + "/without", false, null);
		run(loadConfig(), ROOT + "/again", true, null);

		File with = new File(ROOT + "/with");
		checkOnlyTheLogsumsAreNew(with, new File(ROOT + "/without"));
		assertArrayEquals(read(new File(with, LOGSUMS)), read(new File(ROOT + "/again", LOGSUMS)));

		checkValues(scenario, with);
	}

	@Test
	public void countsTheRobotaxi() throws Exception {
		Scenario scenario = run(loadRobotaxiConfig(), ROOT + "/with", true, null);
		run(loadRobotaxiConfig(), ROOT + "/without", false, null);
		run(loadConfig(), ROOT + "/no_robotaxi", true, null);

		File with = new File(ROOT + "/with");
		checkOnlyTheLogsumsAreNew(with, new File(ROOT + "/without"));
		checkValues(scenario, with);

		// All utilities of this scenario are 0, so a logsum only counts alternatives: the robotaxi adds some
		Map<String, Double> values = readLogsums(with);
		Map<String, Double> valuesWithoutRobotaxi = readLogsums(new File(ROOT + "/no_robotaxi"));
		assertEquals(valuesWithoutRobotaxi.keySet(), values.keySet());

		int riders = 0;

		for (Person person : scenario.getPopulation().getPersons().values()) {
			double value = values.get(person.getId().toString());
			double withoutRobotaxi = valuesWithoutRobotaxi.get(person.getId().toString());
			assertTrue(person.getId() + " " + value + " " + withoutRobotaxi, value >= withoutRobotaxi - 1e-9);

			if (TripStructureUtils.getLegs(person.getSelectedPlan()).stream().anyMatch(leg -> leg.getMode().equals("drt"))) {
				assertTrue(person.getId() + " " + value + " " + withoutRobotaxi, value > withoutRobotaxi + 1e-9);
				riders++;
			}
		}

		assertTrue(riders > 0);
	}

	private static void checkOnlyTheLogsumsAreNew(File with, File without) throws IOException {
		assertFalse(new File(without, LOGSUMS).exists());

		Set<String> files = list(with);
		files.remove(LOGSUMS);
		assertEquals(list(without), files);

		List<String> different = new ArrayList<>();

		for (String file : files) {
			if (!IGNORED.contains(new File(file).getName()) && !sameContent(new File(with, file), new File(without, file))) {
				different.add(file);
			}
		}

		assertEquals(List.of(), different);
	}

	private static Map<String, Double> readLogsums(File output) throws IOException {
		Map<String, Double> values = new TreeMap<>();

		for (String line : Files.readAllLines(new File(output, LOGSUMS).toPath(), StandardCharsets.UTF_8).stream().skip(1)
				.toList()) {
			String[] parts = line.split(";");
			values.put(parts[0], Double.parseDouble(parts[1]));
		}

		return values;
	}

	private static void checkValues(Scenario scenario, File output) throws IOException {
		List<String> lines = Files.readAllLines(new File(output, LOGSUMS).toPath(), StandardCharsets.UTF_8);
		assertEquals("person_id;logsum", lines.get(0));
		assertEquals(scenario.getPopulation().getPersons().size(), lines.size() - 1);

		List<String> persons = new ArrayList<>();

		for (String line : lines.subList(1, lines.size())) {
			String[] parts = line.split(";");
			persons.add(parts[0]);
			// All persons of this scenario choose their modes
			assertTrue(line, Double.isFinite(Double.parseDouble(parts[1])));
		}

		List<String> utilitiesPersons = new ArrayList<>();

		for (String line : Files.readAllLines(new File(output, "dmc_utilities.csv").toPath(),
				StandardCharsets.UTF_8).stream().skip(1).toList()) {
			utilitiesPersons.add(line.split(";")[0]);
		}

		assertEquals(utilitiesPersons, persons);
	}

	@Test
	public void stopsForAnotherSelector() {
		Exception exception = assertThrows(Exception.class,
				() -> run(loadConfig(), ROOT + "/maximum", true, "Maximum"));

		assertTrue(exception.getMessage(), exception.getMessage()
				.contains("DiscreteModeChoice.selector is 'Maximum'"));
	}

	private static Set<String> list(File directory) {
		Set<String> files = new TreeSet<>();

		for (File file : FileUtils.listFiles(directory, null, true)) {
			files.add(directory.toPath().relativize(file.toPath()).toString().replace('\\', '/'));
		}

		return files;
	}

	private static boolean sameContent(File first, File second) throws IOException {
		if (UNORDERED.stream().anyMatch(first.getName()::endsWith)) {
			return sortedLines(first).equals(sortedLines(second));
		}

		return Arrays.equals(read(first), read(second));
	}

	private static List<String> sortedLines(File file) throws IOException {
		return new String(read(file), StandardCharsets.UTF_8).lines().sorted().toList();
	}

	private static byte[] read(File file) throws IOException {
		try (InputStream stream = file.getName().endsWith(".gz")
				? new GZIPInputStream(Files.newInputStream(file.toPath()))
				: Files.newInputStream(file.toPath())) {
			return stream.readAllBytes();
		}
	}
}
