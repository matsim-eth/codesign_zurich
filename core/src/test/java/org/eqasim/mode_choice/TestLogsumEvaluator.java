package org.eqasim.mode_choice;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Random;

import org.eqasim.core.simulation.mode_choice.logsum.LogsumEvaluator;
import org.eqasim.core.simulation.mode_choice.logsum.LogsumSelectorFactory;
import org.junit.Test;
import org.matsim.api.core.v01.Coord;
import org.matsim.api.core.v01.Id;
import org.matsim.api.core.v01.population.Activity;
import org.matsim.api.core.v01.population.Leg;
import org.matsim.api.core.v01.population.Person;
import org.matsim.api.core.v01.population.Plan;
import org.matsim.api.core.v01.population.Route;
import org.matsim.contribs.discrete_mode_choice.components.estimators.CumulativeTourEstimator;
import org.matsim.contribs.discrete_mode_choice.components.tour_finder.TourFinder;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceModel;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceModel.FallbackBehaviour;
import org.matsim.contribs.discrete_mode_choice.model.constraints.CompositeTourConstraintFactory;
import org.matsim.contribs.discrete_mode_choice.model.mode_availability.ModeAvailability;
import org.matsim.contribs.discrete_mode_choice.model.mode_chain.DefaultModeChainGenerator;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.EfficientTourBasedModel;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.TourBasedModel;
import org.matsim.contribs.discrete_mode_choice.model.tour_based.TourFilter;
import org.matsim.contribs.discrete_mode_choice.model.trip_based.TripEstimator;
import org.matsim.contribs.discrete_mode_choice.model.trip_based.candidates.DefaultTripCandidate;
import org.matsim.contribs.discrete_mode_choice.model.trip_based.candidates.TripCandidate;
import org.matsim.contribs.discrete_mode_choice.model.utilities.MultinomialLogitSelector;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilityCandidate;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilitySelector;
import org.matsim.contribs.discrete_mode_choice.model.utilities.UtilitySelectorFactory;
import org.matsim.contribs.discrete_mode_choice.replanning.TripListConverter;
import org.matsim.core.config.ConfigUtils;
import org.matsim.core.population.PopulationUtils;
import org.matsim.core.population.routes.RouteUtils;
import org.matsim.core.utils.timing.TimeInterpretation;

/** Three trips: the first tour has two of them, the second tour has one. */
public class TestLogsumEvaluator {
	private static final double TOLERANCE = 1e-12;
	private static final Map<String, Double> UTILITIES = Map.of("car", -0.5, "walk", -1.25);

	// Alternatives of the first tour: car-car -1.0, car-walk and walk-car -1.75, walk-walk -2.5
	private static final double FIRST_TOUR = Math
			.log(Math.exp(-1.0) + 2.0 * Math.exp(-1.75) + Math.exp(-2.5));
	private static final double SECOND_TOUR = Math.log(Math.exp(-0.5) + Math.exp(-1.25));

	private static final class Setup {
		Map<String, Double> utilities = UTILITIES;
		boolean efficient = false;
		TourFilter filter = (person, trips) -> true;
		double maximumUtility = 700.0;
		double minimumUtility = -700.0;
		boolean considerMinimumUtility = false;
		FallbackBehaviour fallbackBehaviour = FallbackBehaviour.EXCEPTION;
		boolean writeAttribute = false;

		UtilitySelectorFactory selector() {
			return new MultinomialLogitSelector.Factory(minimumUtility, maximumUtility, considerMinimumUtility);
		}

		LogsumSelectorFactory logsumFactory() {
			return new LogsumSelectorFactory(selector(), maximumUtility, minimumUtility, considerMinimumUtility);
		}

		DiscreteModeChoiceModel model(UtilitySelectorFactory selectors) {
			TripEstimator tripEstimator = (person, mode, trip, previous) -> {
				if (writeAttribute) {
					person.getAttributes().putAttribute("estimated", true);
				}

				return new DefaultTripCandidate(utilities.get(mode), mode, 60.0);
			};

			TimeInterpretation time = TimeInterpretation.create(ConfigUtils.createConfig());
			CumulativeTourEstimator estimator = new CumulativeTourEstimator(tripEstimator, time);
			ModeAvailability availability = (person, trips) -> List.of("car", "walk");
			CompositeTourConstraintFactory constraints = new CompositeTourConstraintFactory();
			// With IGNORE_AGENT, the model calls the finder again with the trips of one tour
			TourFinder finder = trips -> trips.size() < 3 ? List.of(trips)
					: List.of(trips.subList(0, 2), trips.subList(2, 3));
			DefaultModeChainGenerator.Factory chains = new DefaultModeChainGenerator.Factory();

			return efficient
					? new EfficientTourBasedModel(estimator, availability, constraints, finder, filter, selectors,
							chains, fallbackBehaviour, time)
					: new TourBasedModel(estimator, availability, constraints, finder, filter, selectors, chains,
							fallbackBehaviour, time);
		}

		double evaluate(Person person) {
			LogsumSelectorFactory factory = logsumFactory();
			return new LogsumEvaluator(model(factory), factory, 1234).evaluate(person);
		}
	}

	private static Person createPerson() {
		Person person = PopulationUtils.getFactory().createPerson(Id.createPersonId("person"));
		person.getAttributes().putAttribute("age", 30);
		Plan plan = PopulationUtils.createPlan(person);

		for (int i = 0; i < 4; i++) {
			Activity activity = PopulationUtils.createActivityFromCoord("other", new Coord(i * 100, 0));
			activity.setLinkId(Id.createLinkId("l" + i));
			activity.setEndTime(1000 + i * 100);
			plan.addActivity(activity);

			if (i < 3) {
				Leg leg = PopulationUtils.createLeg("walk");
				leg.setRoutingMode("walk");
				leg.setRoute(RouteUtils.createGenericRouteImpl(Id.createLinkId("l" + i), Id.createLinkId("l" + (i + 1))));
				plan.addLeg(leg);
			}
		}

		person.addPlan(plan);
		person.setSelectedPlan(plan);

		return person;
	}

	@Test
	public void sumsTheLogsumsOfTheTours() {
		for (boolean efficient : new boolean[] { false, true }) {
			Setup setup = new Setup();
			setup.efficient = efficient;

			assertEquals(FIRST_TOUR + SECOND_TOUR, setup.evaluate(createPerson()), TOLERANCE);
		}
	}

	@Test
	public void startsAgainForEachPerson() {
		Setup setup = new Setup();
		LogsumSelectorFactory factory = setup.logsumFactory();
		LogsumEvaluator evaluator = new LogsumEvaluator(setup.model(factory), factory, 1234);

		double first = evaluator.evaluate(createPerson());
		assertEquals(first, evaluator.evaluate(createPerson()), 0.0);
	}

	@Test
	public void countsTheModesOfThePlanForARefusedTour() {
		for (boolean efficient : new boolean[] { false, true }) {
			Setup setup = new Setup();
			setup.efficient = efficient;
			setup.filter = (person, trips) -> trips.size() == 2;

			// The plan walks
			assertEquals(FIRST_TOUR - 1.25, setup.evaluate(createPerson()), TOLERANCE);
		}
	}

	@Test
	public void staysFiniteForVeryLowUtilities() {
		for (boolean efficient : new boolean[] { false, true }) {
			Setup setup = new Setup();
			setup.efficient = efficient;
			setup.utilities = Map.of("car", -900.0, "walk", -901.0);

			// First tour: -1800, -1801 (twice), -1802; second tour: -900, -901
			double first = -1800.0 + Math.log(1.0 + 2.0 * Math.exp(-1.0) + Math.exp(-2.0));
			double second = -900.0 + Math.log(1.0 + Math.exp(-1.0));

			// The selector of the library cannot choose here, because all exponentials are zero
			LogsumSelectorFactory factory = new LogsumSelectorFactory((person, trips) -> new FirstCandidateSelector(),
					700.0, -700.0, false);
			double result = new LogsumEvaluator(setup.model(factory), factory, 1234).evaluate(createPerson());

			assertEquals(first + second, result, 1e-9);
		}
	}

	@Test
	public void capsAtTheMaximumUtility() {
		Setup setup = new Setup();
		setup.maximumUtility = -1.5;

		double first = Math.log(Math.exp(-1.5) + 2.0 * Math.exp(-1.75) + Math.exp(-2.5));
		// Both alternatives of the second tour are above the cap
		double second = Math.log(Math.exp(-1.5) + Math.exp(-1.5));

		assertEquals(first + second, setup.evaluate(createPerson()), TOLERANCE);
	}

	@Test
	public void leavesOutUtilitiesThatAreNotAboveTheMinimum() {
		Setup setup = new Setup();
		setup.considerMinimumUtility = true;
		setup.minimumUtility = -2.5;

		// walk-walk has -2.5, which is not above the minimum
		double first = Math.log(Math.exp(-1.0) + 2.0 * Math.exp(-1.75));

		assertEquals(first + SECOND_TOUR, setup.evaluate(createPerson()), TOLERANCE);
	}

	@Test
	public void givesNaNWithoutFeasibleAlternative() {
		for (boolean efficient : new boolean[] { false, true }) {
			for (FallbackBehaviour fallbackBehaviour : FallbackBehaviour.values()) {
				Setup setup = new Setup();
				setup.efficient = efficient;
				setup.fallbackBehaviour = fallbackBehaviour;
				setup.considerMinimumUtility = true;
				setup.minimumUtility = 0.0;

				assertTrue(Double.isNaN(setup.evaluate(createPerson())));
			}
		}
	}

	@Test
	public void doesNotChangeTheChoice() throws Exception {
		for (boolean efficient : new boolean[] { false, true }) {
			Setup setup = new Setup();
			setup.efficient = efficient;

			for (int seed = 0; seed < 50; seed++) {
				assertEquals(chooseModes(setup.model(setup.selector()), seed),
						chooseModes(setup.model(setup.logsumFactory()), seed));
			}
		}
	}

	@Test
	public void leavesThePersonAndThePlanUnchanged() {
		Setup setup = new Setup();
		setup.writeAttribute = true;

		Person person = createPerson();
		Plan plan = person.getSelectedPlan();
		List<Route> routes = PopulationUtils.getLegs(plan).stream().map(Leg::getRoute).toList();

		setup.evaluate(person);

		assertNull(person.getAttributes().getAttribute("estimated"));
		assertEquals(30, person.getAttributes().getAttribute("age"));
		assertEquals(1, person.getPlans().size());
		assertSame(plan, person.getSelectedPlan());
		assertEquals(7, plan.getPlanElements().size());

		for (int i = 0; i < 3; i++) {
			Leg leg = PopulationUtils.getLegs(plan).get(i);
			assertEquals("walk", leg.getMode());
			assertEquals("walk", leg.getRoutingMode());
			assertSame(routes.get(i), leg.getRoute());
		}
	}

	private static final class FirstCandidateSelector implements UtilitySelector {
		private final List<UtilityCandidate> candidates = new ArrayList<>();

		@Override
		public void addCandidate(UtilityCandidate candidate) {
			candidates.add(candidate);
		}

		@Override
		public Optional<UtilityCandidate> select(Random random) {
			return candidates.stream().findFirst();
		}
	}

	private static List<String> chooseModes(DiscreteModeChoiceModel model, int seed) throws Exception {
		Person person = createPerson();
		List<String> modes = new ArrayList<>();

		for (TripCandidate candidate : model.chooseModes(person,
				new TripListConverter().convert(person.getSelectedPlan()), new Random(seed))) {
			modes.add(candidate.getMode());
		}

		return modes;
	}
}
