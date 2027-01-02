package org.eqasim.core.simulation.mode_choice.cost;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

import org.junit.Test;

public class TestIncentiveCostModel {
	private static final double[] FARES = { 0.0, 2.8, 0.1 + 0.2, 3.4, 35.0, 60.0, 1e-300, 1e300 };

	private static IncentiveCostModel model(double fare_MU, double amount_MU) {
		return new IncentiveCostModel((person, trip, elements) -> fare_MU, new FlatTripIncentive(amount_MU));
	}

	private static double price(double fare_MU, double amount_MU) {
		return model(fare_MU, amount_MU).calculateCost_MU(null, null, List.of());
	}

	private static double paid(double fare_MU, double amount_MU) {
		return model(fare_MU, amount_MU).calculateIncentive_MU(null, null, List.of());
	}

	@Test
	public void withTheAmountZeroThePriceIsTheFareToTheLastBit() {
		for (double fare : new double[] { 0.0, -0.0, 2.8, 0.1 + 0.2, 3.4, 35.0, 60.0, 1e-300, 1e300, -1.5,
				Double.MIN_VALUE, Double.NaN, Double.POSITIVE_INFINITY }) {
			assertEquals(Double.doubleToRawLongBits(fare), Double.doubleToRawLongBits(price(fare, 0.0)));
			assertEquals(0.0, paid(Double.isNaN(fare) ? 1.0 : fare, 0.0), 0.0);
		}
	}

	@Test
	public void anAmountBelowTheFareIsPaidInFull() {
		assertEquals(3.4 - 2.0, price(3.4, 2.0), 0.0);
		assertEquals(2.0, paid(3.4, 2.0), 0.0);
		assertEquals(0.0, price(2.0, 2.0), 0.0);
		assertEquals(2.0, paid(2.0, 2.0), 0.0);
	}

	@Test
	public void theIncentivePaidIsAtMostTheFare() {
		assertEquals(0.0, price(1.5, 2.0), 0.0);
		assertEquals(1.5, paid(1.5, 2.0), 0.0);
		assertEquals(0.0, price(60.0, 1e6), 0.0);
		assertEquals(60.0, paid(60.0, 1e6), 0.0);
	}

	@Test
	public void aTripWithoutAFareGetsNothing() {
		assertEquals(0.0, price(0.0, 2.0), 0.0);
		assertEquals(0.0, paid(0.0, 2.0), 0.0);
	}

	@Test
	public void aFareBelowZeroGetsNothingAndStaysAsItIs() {
		assertEquals(-1.5, price(-1.5, 2.0), 0.0);
		assertEquals(0.0, paid(-1.5, 2.0), 0.0);
	}

	@Test
	public void thePriceIsTheFareMinusTheIncentivePaidAndNeverNegative() {
		for (double fare : FARES) {
			for (double amount : new double[] { 0.0, 0.5, 2.0, 2.8, 3.4, 40.0, 1e6 }) {
				IncentiveCostModel model = model(fare, amount);
				double price = model.calculateCost_MU(null, null, List.of());
				double paid = model.calculateIncentive_MU(null, null, List.of());

				assertEquals(fare, model.calculateFare_MU(null, null, List.of()), 0.0);
				assertEquals(fare - paid, price, 0.0);
				assertEquals(Math.min(amount, fare), paid, 0.0);
				assertTrue(price >= 0.0);
				assertTrue(price <= fare);
			}
		}
	}

	@Test
	public void aFormMayDependOnTheTrip() {
		TripIncentive byElements = (person, trip, elements) -> elements.size();
		IncentiveCostModel model = new IncentiveCostModel((person, trip, elements) -> 5.0, byElements);

		assertEquals(5.0, model.calculateCost_MU(null, null, List.of()), 0.0);
		assertEquals(3.0, model.calculateCost_MU(null, null, List.of(new FakeElement(), new FakeElement())), 0.0);
	}

	@Test
	public void theFareModelIsAskedOncePerPrice() {
		AtomicInteger calls = new AtomicInteger();
		IncentiveCostModel model = new IncentiveCostModel((person, trip, elements) -> {
			calls.incrementAndGet();
			return 3.4;
		}, new FlatTripIncentive(2.0));

		model.calculateCost_MU(null, null, List.of());
		assertEquals(1, calls.get());
	}

	@Test
	public void anAmountThatIsNegativeOrNotFiniteIsRefused() {
		for (double amount : new double[] { -0.01, -2.0, Double.NaN, Double.POSITIVE_INFINITY,
				Double.NEGATIVE_INFINITY }) {
			assertThrows(IllegalArgumentException.class, () -> new FlatTripIncentive(amount));

			IncentiveCostModel model = new IncentiveCostModel((person, trip, elements) -> 3.4,
					(person, trip, elements) -> amount);
			assertThrows(IllegalStateException.class, () -> model.calculateCost_MU(null, null, List.of()));
			assertThrows(IllegalStateException.class, () -> model.calculateIncentive_MU(null, null, List.of()));
		}
	}

	private static class FakeElement implements org.matsim.api.core.v01.population.PlanElement {
		@Override
		public org.matsim.utils.objectattributes.attributable.Attributes getAttributes() {
			return null;
		}
	}
}
