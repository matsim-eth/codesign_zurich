package org.eqasim.core.simulation.mode_choice.cost;

import java.util.List;

import org.matsim.api.core.v01.population.Person;
import org.matsim.api.core.v01.population.PlanElement;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;

/**
 * The price of a trip for which an incentive is paid: the fare of another cost model minus the incentive paid.
 *
 * <ul>
 * <li>The incentive paid is the amount that the form offers for the trip, and at most the fare. So the incentive
 * brings no price below 0, and a trip with the fare 0 (for example of the holder of a pass) gets nothing. A fare
 * below 0 gets nothing either, and stays as it is.</li>
 * <li>With the amount 0, the price is the fare, to the last bit.</li>
 * </ul>
 *
 * Bind it under the name of the cost model of a mode, around the cost model that gives the fare of that mode.
 */
public class IncentiveCostModel implements CostModel {
	private final CostModel fareModel;
	private final TripIncentive incentive;

	public IncentiveCostModel(CostModel fareModel, TripIncentive incentive) {
		this.fareModel = fareModel;
		this.incentive = incentive;
	}

	/** The fare of the trip, before the incentive. */
	public double calculateFare_MU(Person person, DiscreteModeChoiceTrip trip, List<? extends PlanElement> elements) {
		return fareModel.calculateCost_MU(person, trip, elements);
	}

	/** The incentive paid for the trip: the amount offered, and at most the fare. */
	public double calculateIncentive_MU(Person person, DiscreteModeChoiceTrip trip,
			List<? extends PlanElement> elements) {
		double fare_MU = calculateFare_MU(person, trip, elements);
		return boundByFare(incentive.calculateAmount_MU(person, trip, elements), fare_MU);
	}

	/** The price that the mode choice uses: the fare minus the incentive paid. */
	@Override
	public double calculateCost_MU(Person person, DiscreteModeChoiceTrip trip, List<? extends PlanElement> elements) {
		double fare_MU = calculateFare_MU(person, trip, elements);
		return fare_MU - boundByFare(incentive.calculateAmount_MU(person, trip, elements), fare_MU);
	}

	static double boundByFare(double amount_MU, double fare_MU) {
		if (!(amount_MU >= 0.0) || Double.isInfinite(amount_MU)) {
			throw new IllegalStateException(
					"The incentive of a trip must be a finite number, 0 or more, and it is " + amount_MU);
		}

		return Math.max(0.0, Math.min(amount_MU, fare_MU));
	}
}
