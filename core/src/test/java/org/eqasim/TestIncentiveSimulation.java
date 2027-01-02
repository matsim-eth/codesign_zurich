package org.eqasim;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.net.URL;
import java.util.Arrays;
import java.util.List;

import org.apache.commons.io.FileUtils;
import org.eqasim.core.components.config.EqasimConfigGroup;
import org.eqasim.core.simulation.EqasimConfigurator;
import org.eqasim.core.simulation.mode_choice.AbstractEqasimExtension;
import org.eqasim.core.simulation.mode_choice.cost.CostModel;
import org.eqasim.core.simulation.mode_choice.cost.FlatTripIncentive;
import org.eqasim.core.simulation.mode_choice.cost.IncentiveCostModel;
import org.eqasim.core.simulation.mode_choice.parameters.ModeParameters;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.matsim.api.core.v01.Scenario;
import org.matsim.core.config.CommandLine.ConfigurationException;
import org.matsim.core.config.Config;
import org.matsim.core.config.ConfigUtils;
import org.matsim.core.controler.Controler;
import org.matsim.core.scenario.ScenarioUtils;
import org.matsim.core.utils.io.IOUtils;
import org.matsim.core.utils.misc.CRCChecksum;

/**
 * The incentive in runs of the Melun scenario. PT has an invented fare, the same for every trip, and the mode
 * choice weighs the price; everything else is the scenario of the other tests.
 */
public class TestIncentiveSimulation {
	private static final String FOLDER = "melun_incentive_test";
	private static final double FARE = 4.0;

	private static final String FARE_MODEL = "TestFare";
	private static final String HALF_FARE_MODEL = "TestHalfFare";
	private static final String FREE_MODEL = "TestFree";
	private static final String INCENTIVE_MODEL = "TestFareMinusIncentive";

	@Before
	public void setUp() throws IOException {
		URL fixtureUrl = getClass().getClassLoader().getResource("melun");
		FileUtils.copyDirectory(new File(fixtureUrl.getPath()), new File(FOLDER + "/input"));
	}

	@After
	public void tearDown() throws IOException {
		FileUtils.deleteDirectory(new File(FOLDER));
	}

	/** Runs the scenario with the given cost model of PT and returns the folder of the outputs. */
	private String run(String name, String ptCostModel, double incentive) throws ConfigurationException {
		String output = FOLDER + "/" + name;

		Config config = ConfigUtils.loadConfig(FOLDER + "/input/config.xml");
		EqasimConfigurator configurator = new TestConfigurator();
		configurator.updateConfig(config);
		config.controller().setOutputDirectory(output);
		config.controller().setLastIteration(2);
		config.controller().setCreateGraphsInterval(0);
		EqasimConfigGroup.get(config).setTravelTimeRecordingInterval(1000);
		EqasimConfigGroup.get(config).setCostModel("pt", ptCostModel);

		Scenario scenario = ScenarioUtils.createScenario(config);
		configurator.configureScenario(scenario);
		ScenarioUtils.loadScenario(scenario);
		configurator.adjustScenario(scenario);

		Controler controller = new Controler(scenario);
		configurator.configureController(controller);
		controller.addOverridingModule(new AbstractEqasimExtension() {
			@Override
			protected void installEqasimExtension() {
				ModeParameters parameters = new ModeParameters();
				parameters.betaCost_u_MU = -1.0;
				parameters.referenceEuclideanDistance_km = 1.0;
				bind(ModeParameters.class).toInstance(parameters);
				bindModeAvailability("DefaultModeAvailability").to(TestConfigurator.TestModeAvailability.class);

				CostModel fare = (person, trip, elements) -> FARE;
				bindCostModel(FARE_MODEL).toInstance(fare);
				bindCostModel(HALF_FARE_MODEL).toInstance((person, trip, elements) -> FARE / 2);
				bindCostModel(FREE_MODEL).toInstance((person, trip, elements) -> 0.0);
				bindCostModel(INCENTIVE_MODEL).toInstance(new IncentiveCostModel(fare, new FlatTripIncentive(incentive)));
			}
		});
		controller.run();

		return output;
	}

	private static long plans(String output) {
		return CRCChecksum.getCRCFromFile(output + "/output_plans.xml.gz");
	}

	private static int ptTrips(String output) throws IOException {
		try (BufferedReader reader = IOUtils.getBufferedReader(output + "/eqasim_trips.csv")) {
			List<String> header = Arrays.asList(reader.readLine().split(";"));
			int mode = header.indexOf("mode");
			assertTrue(mode >= 0);

			int count = 0;
			String line;

			while ((line = reader.readLine()) != null) {
				if (line.split(";")[mode].equals("pt")) {
					count++;
				}
			}

			return count;
		}
	}

	@Test
	public void theIncentiveChangesTheRunOnlyThroughThePrice() throws Exception {
		String fare = run("fare", FARE_MODEL, 0.0);
		String halfFare = run("half_fare", HALF_FARE_MODEL, 0.0);
		String free = run("free", FREE_MODEL, 0.0);

		// The amount 0: the same outputs as without the incentive
		String zero = run("zero", INCENTIVE_MODEL, 0.0);
		assertEquals(plans(fare), plans(zero));

		// Half the fare as incentive: the same outputs as with half the fare
		String half = run("half", INCENTIVE_MODEL, FARE / 2);
		assertEquals(plans(halfFare), plans(half));

		// More than the fare: the price is 0, so the same outputs as with free PT
		String more = run("more", INCENTIVE_MODEL, 2.5 * FARE);
		assertEquals(plans(free), plans(more));

		// The incentive acts: the three prices give different outputs, and a lower price gives more PT trips
		assertTrue(plans(fare) != plans(half));
		assertTrue(plans(half) != plans(more));
		assertTrue(ptTrips(fare) < ptTrips(half));
		assertTrue(ptTrips(half) < ptTrips(more));
	}
}
