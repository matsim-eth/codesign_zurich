# Incentives to people

The municipality can pay an incentive for a trip by public transport (PT). In the mode choice, the price of the
trip is then the fare minus the incentive paid. This page describes the code of the Swiss model
(`org.eqasim.switzerland.ch_cmdp`) and of `core` that does this.

## The price of a PT trip

- **Price.** For each PT trip, the mode choice uses `price = fare - incentive paid`.
- **Fare.** The fare is what the person pays without an incentive: the result of `SwissPtCostModel`, after the
  half-fare card and after the maximum price of a trip. The holder of a pass pays 0.
- **Incentive paid.** The amount offered for the trip, and at most the fare. So the incentive brings no price
  below 0, and a person who pays no fare gets nothing.
- **Amount offered.** One amount for every PT trip: the cost parameter `ptTripIncentive_CHF`, in CHF per trip. Its
  default is 0.
- **With the amount 0**, the price is the fare, to the last bit. A run then gives the same outputs as before.
- A negative amount, or one that is not a finite number, stops the run when the mode choice is set up.

Set the amount of a run on the command line of `RunSimulation`:

```text
--cost-parameter:ptTripIncentive_CHF 1.5
```

or in the YAML file that `eqasim.costParametersPath` names:

```yaml
ptTripIncentive_CHF: 1.5
```

Examples, with an amount of 2 CHF:

| Person and trip | Fare | Incentive paid | Price |
|---|---|---|---|
| fare 3.40 | 3.40 | 2.00 | 1.40 |
| fare 1.50 | 1.50 | 1.50 | 0.00 |
| general pass | 0.00 | 0.00 | 0.00 |
| long trip at the maximum price of 60 | 60.00 | 2.00 | 58.00 |

## Classes

| Class | Module | What it does |
|---|---|---|
| `IncentiveCostModel` | `core`, `simulation/mode_choice/cost` | A cost model around the cost model that gives the fare. `calculateFare_MU` gives the fare, `calculateIncentive_MU` the incentive paid, `calculateCost_MU` the price |
| `TripIncentive` | `core`, same package | The form of an incentive: the amount offered for one trip, from what the mode choice knows of it |
| `FlatTripIncentive` | `core`, same package | The form with one amount for every trip |
| `SwissPtIncentiveCostModel` | `switzerland`, `ch_cmdp/mode_choice/costs` | `IncentiveCostModel` around `SwissPtCostModel`, with the amount `ptTripIncentive_CHF` of `SwissCostParameters` |

`SwissModeChoiceModule` binds `SwissPtIncentiveCostModel` under the name `SwissPtCostModel`, the name that the
configs of the Swiss model give for PT (`eqasim`, parameter set `cost_model`). So no config changes. The class
`SwissPtCostModel` itself is unchanged.

A new form is a new class that implements `TripIncentive`. A mode with its own fare model gets an incentive in the
same way: bind an `IncentiveCostModel` around its fare model under the name of its cost model.

## Limits

- **No record yet.** No output gives the incentive paid for each trip. The sum paid in a run cannot be computed
  yet.
- **PT only.** The robotaxi has no fare (`ZeroCostModel`), so it has no incentive. The modes with the price 0
  (`pt_loop` and the others that use `ZeroCostModel`) get none either.
- **One form.** The amount does not depend on the place, the time or the person.
- **Fares computed outside the mode choice.** `RunComputeTransitPrices` and the multimodal router
  (`utils/routing/multimodalRouter`) compute the fare with their own code. They give the fare without the
  incentive.
- **Calibration.** The calibration export writes the price that the mode choice used (`cost_MU`). Calibrate
  with the amount 0.

## Tests

- `core`, `TestIncentiveCostModel`: the rule of the price, with invented fares.
- `core`, `TestIncentiveSimulation`: six runs of the Melun scenario with an invented PT fare. The amount 0 gives
  the outputs of the run without an incentive; half the fare as incentive gives the outputs of a run with half the
  fare; an amount above the fare gives the outputs of a run with free PT; a lower price gives more PT trips.
- `switzerland`, `TestSwissPtIncentiveCostModel`: the price around `SwissPtCostModel`, for a full fare, a
  half-fare card, a general pass and a regional pass; the tariff is invented.
- `switzerland`, `TestPtCostModelBinding`: the name `SwissPtCostModel` is bound to the class with the incentive, and
  the module binds what this class takes.
