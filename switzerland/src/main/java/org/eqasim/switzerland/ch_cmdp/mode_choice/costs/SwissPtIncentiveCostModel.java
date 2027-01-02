package org.eqasim.switzerland.ch_cmdp.mode_choice.costs;

import org.eqasim.core.simulation.mode_choice.cost.FlatTripIncentive;
import org.eqasim.core.simulation.mode_choice.cost.IncentiveCostModel;
import org.eqasim.switzerland.ch_cmdp.mode_choice.parameters.SwissCostParameters;

import com.google.inject.Inject;

/**
 * The price of a PT trip in the mode choice: the fare of {@link SwissPtCostModel} minus the incentive that the
 * municipality pays. The incentive is the same amount for every PT trip, the cost parameter
 * {@code ptTripIncentive_CHF}, and at most the fare. With the amount 0, the price is the fare.
 */
public class SwissPtIncentiveCostModel extends IncentiveCostModel {
	@Inject
	public SwissPtIncentiveCostModel(SwissPtCostModel fareModel, SwissCostParameters parameters) {
		super(fareModel, new FlatTripIncentive(parameters.ptTripIncentive_CHF));
	}
}
