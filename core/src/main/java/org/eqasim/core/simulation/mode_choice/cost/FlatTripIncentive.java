package org.eqasim.core.simulation.mode_choice.cost;

import java.util.List;

import org.matsim.api.core.v01.population.Person;
import org.matsim.api.core.v01.population.PlanElement;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;

/** The same amount for every trip. */
public class FlatTripIncentive implements TripIncentive {
	private final double amount_MU;

	public FlatTripIncentive(double amount_MU) {
		if (!(amount_MU >= 0.0) || Double.isInfinite(amount_MU)) {
			throw new IllegalArgumentException(
					"The incentive per trip must be a finite number, 0 or more, and it is " + amount_MU);
		}

		this.amount_MU = amount_MU;
	}

	@Override
	public double calculateAmount_MU(Person person, DiscreteModeChoiceTrip trip, List<? extends PlanElement> elements) {
		return amount_MU;
	}
}
