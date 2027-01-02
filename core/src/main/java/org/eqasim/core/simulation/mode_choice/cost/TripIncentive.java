package org.eqasim.core.simulation.mode_choice.cost;

import java.util.List;

import org.matsim.api.core.v01.population.Person;
import org.matsim.api.core.v01.population.PlanElement;
import org.matsim.contribs.discrete_mode_choice.model.DiscreteModeChoiceTrip;

/**
 * The form of an incentive: the amount that is offered for one trip. It may use only what the mode choice knows
 * of the trip. The amount that is paid is bounded by the fare of the trip, see {@link IncentiveCostModel}.
 */
public interface TripIncentive {
	/** The amount offered for this trip, in monetary units: a finite number, 0 or more. */
	double calculateAmount_MU(Person person, DiscreteModeChoiceTrip trip, List<? extends PlanElement> elements);
}
