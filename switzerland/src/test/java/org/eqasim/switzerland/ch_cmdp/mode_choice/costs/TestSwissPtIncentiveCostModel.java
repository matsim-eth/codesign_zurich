package org.eqasim.switzerland.ch_cmdp.mode_choice.costs;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import java.util.List;
import java.util.Map;

import org.eqasim.core.simulation.mode_choice.ParameterDefinition;
import org.eqasim.core.simulation.mode_choice.utilities.variables.PersonVariables;
import org.eqasim.switzerland.ch_cmdp.mode_choice.costs.pt.PtStageCostCalculator;
import org.eqasim.switzerland.ch_cmdp.mode_choice.costs.pt.SwissPtStageCostCalculator;
import org.eqasim.switzerland.ch_cmdp.mode_choice.parameters.SwissCostParameters;
import org.eqasim.switzerland.ch_cmdp.mode_choice.utilities.predictors.SwissPersonPredictor;
import org.eqasim.switzerland.ch_cmdp.mode_choice.utilities.predictors.SwissPtRoutePredictor;
import org.eqasim.switzerland.ch_cmdp.mode_choice.utilities.variables.SwissPersonVariables;
import org.eqasim.switzerland.ch_cmdp.mode_choice.utilities.variables.SwissPtLegVariables;
import org.eqasim.switzerland.ch_cmdp.mode_choice.utilities.variables.SwissPtVariables;
import org.junit.Test;
import org.matsim.api.core.v01.Coord;
import org.matsim.api.core.v01.Id;
import org.matsim.api.core.v01.population.Person;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;
import org.matsim.core.population.PopulationUtils;
import org.matsim.utils.objectattributes.attributable.AttributesImpl;

/** The values of the fares are invented. */
public class TestSwissPtIncentiveCostModel {
	private static final Person PERSON = PopulationUtils.getFactory().createPerson(Id.createPersonId("p"));

	private enum Traveller {
		FULL_FARE, HALF_FARE, GENERAL_PASS, REGIONAL_PASS_NEAR_HOME
	}

	private static DiscreteModeChoiceTrip trip() {
		var factory = PopulationUtils.getFactory();
		var origin = factory.createActivityFromCoord("home", new Coord(0, 0));
		var destination = factory.createActivityFromCoord("work", new Coord(3000, 0));
		var trip = new DiscreteModeChoiceTrip(origin, destination, "pt", List.of(), 0, 1, 0, new AttributesImpl());
		trip.setDepartureTime(8 * 3600.0);
		return trip;
	}

	/** The fare model of the Swiss model, with a tariff that gives {@code tariff_CHF} for every trip. */
	private static SwissPtCostModel fareModel(SwissCostParameters parameters, Traveller traveller, double tariff_CHF,
			DiscreteModeChoiceTrip trip) {
		var person = new SwissPersonVariables(new PersonVariables(40), new Coord(0, 0),
				traveller == Traveller.GENERAL_PASS, traveller == Traveller.HALF_FARE,
				traveller == Traveller.REGIONAL_PASS_NEAR_HOME, false, false, 1, 1, 1.0, 1, 1, 1.0, "A", true);
		var personPredictor = mock(SwissPersonPredictor.class);
		when(personPredictor.predictVariables(PERSON, trip, List.of())).thenReturn(person);

		var route = mock(SwissPtVariables.class);
		when(route.getPricingStrategy()).thenReturn(Map.of("Invented", List.<SwissPtLegVariables>of()));
		var routePredictor = mock(SwissPtRoutePredictor.class);
		when(routePredictor.predictVariables(PERSON, trip, List.of())).thenReturn(route);

		PtStageCostCalculator tariff = mock(PtStageCostCalculator.class);
		when(tariff.calculatePrice(any(), any(), any(Boolean.class), any())).thenReturn(tariff_CHF);

		return new SwissPtCostModel(parameters, personPredictor, routePredictor,
				new SwissPtStageCostCalculator(Map.of("None", tariff)));
	}

	private static double[] fareIncentivePrice(double amount_CHF, Traveller traveller, double tariff_CHF) {
		SwissCostParameters parameters = SwissCostParameters.buildDefault();
		parameters.ptTripIncentive_CHF = amount_CHF;

		DiscreteModeChoiceTrip trip = trip();
		SwissPtCostModel fareModel = fareModel(parameters, traveller, tariff_CHF, trip);
		SwissPtIncentiveCostModel model = new SwissPtIncentiveCostModel(fareModel, parameters);

		assertEquals(fareModel.calculateCost_MU(PERSON, trip, List.of()),
				model.calculateFare_MU(PERSON, trip, List.of()), 0.0);

		return new double[] { model.calculateFare_MU(PERSON, trip, List.of()),
				model.calculateIncentive_MU(PERSON, trip, List.of()), model.calculateCost_MU(PERSON, trip, List.of()) };
	}

	@Test
	public void theDefaultAmountIsZeroAndThePriceIsTheFare() {
		assertEquals(0.0, SwissCostParameters.buildDefault().ptTripIncentive_CHF, 0.0);
		assertEquals(0.0, new SwissCostParameters().ptTripIncentive_CHF, 0.0);

		for (Traveller traveller : Traveller.values()) {
			for (double tariff : new double[] { 0.1 + 0.2, 3.4, 12.75, 48.0, 90.0 }) {
				double[] values = fareIncentivePrice(0.0, traveller, tariff);
				assertEquals(Double.doubleToRawLongBits(values[0]), Double.doubleToRawLongBits(values[2]));
				assertEquals(0.0, values[1], 0.0);
			}
		}
	}

	@Test
	public void theAmountIsSubtractedFromTheFareThatThePersonPays() {
		assertEquals(3.4, fareIncentivePrice(2.0, Traveller.FULL_FARE, 3.4)[0], 0.0);
		assertEquals(2.0, fareIncentivePrice(2.0, Traveller.FULL_FARE, 3.4)[1], 0.0);
		assertEquals(3.4 - 2.0, fareIncentivePrice(2.0, Traveller.FULL_FARE, 3.4)[2], 0.0);

		// the tariff of the test gives the same amount with a half-fare card; the incentive does not depend on the card
		assertEquals(3.4 - 2.0, fareIncentivePrice(2.0, Traveller.HALF_FARE, 3.4)[2], 0.0);
	}

	@Test
	public void theAmountIsSubtractedAfterTheMaximumPrice() {
		assertEquals(60.0, fareIncentivePrice(2.0, Traveller.FULL_FARE, 90.0)[0], 0.0);
		assertEquals(58.0, fareIncentivePrice(2.0, Traveller.FULL_FARE, 90.0)[2], 0.0);
		assertEquals(35.0, fareIncentivePrice(2.0, Traveller.HALF_FARE, 90.0)[0], 0.0);
		assertEquals(33.0, fareIncentivePrice(2.0, Traveller.HALF_FARE, 90.0)[2], 0.0);
	}

	@Test
	public void theIncentivePaidIsAtMostTheFare() {
		double[] values = fareIncentivePrice(5.0, Traveller.FULL_FARE, 3.4);
		assertEquals(3.4, values[1], 0.0);
		assertEquals(0.0, values[2], 0.0);
	}

	@Test
	public void aPersonWhoTravelsFreeGetsNothing() {
		for (Traveller traveller : new Traveller[] { Traveller.GENERAL_PASS, Traveller.REGIONAL_PASS_NEAR_HOME }) {
			double[] values = fareIncentivePrice(2.0, traveller, 3.4);
			assertEquals(0.0, values[0], 0.0);
			assertEquals(0.0, values[1], 0.0);
			assertEquals(0.0, values[2], 0.0);
		}
	}

	@Test
	public void theAmountIsACostParameterOfARun() {
		SwissCostParameters parameters = SwissCostParameters.buildDefault();
		ParameterDefinition.applyMap(parameters, Map.of("ptTripIncentive_CHF", "1.25"));
		assertEquals(1.25, parameters.ptTripIncentive_CHF, 0.0);

		DiscreteModeChoiceTrip trip = trip();
		SwissPtIncentiveCostModel model = new SwissPtIncentiveCostModel(
				fareModel(parameters, Traveller.FULL_FARE, 3.4, trip), parameters);
		assertEquals(3.4 - 1.25, model.calculateCost_MU(PERSON, trip, List.of()), 0.0);
	}

	@Test
	public void aNegativeAmountIsRefused() {
		SwissCostParameters parameters = SwissCostParameters.buildDefault();
		parameters.ptTripIncentive_CHF = -1.0;
		DiscreteModeChoiceTrip trip = trip();
		SwissPtCostModel fareModel = fareModel(parameters, Traveller.FULL_FARE, 3.4, trip);

		assertThrows(IllegalArgumentException.class, () -> new SwissPtIncentiveCostModel(fareModel, parameters));
	}
}
