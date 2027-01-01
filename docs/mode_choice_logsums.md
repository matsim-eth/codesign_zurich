# Logsum of each person

With `eqasim.writeLogsums = true`, a simulation writes `dmc_logsums.csv` into its output folder after the last
iteration. The file has one line per person of the population: `person_id;logsum`. The parameter is `false` by default.

The logsum measures what the set of alternatives is worth to a person. The logsum of a tour rises when one of its
alternatives gets better, also when the person does not choose it.

## Definition

An alternative of a tour is one choice of the modes of its trips. Its utility U is the utility of the mode choice model:
the sum over its trips. The logsum of a person is

```text
sum over the tours of  ln( sum over the feasible alternatives of exp(U) )
```

The utilities follow the rules of the selector `MultinomialLogit`: a utility above `maximumUtility` counts as
`maximumUtility`. If `considerMinimumUtility` is true, a utility that is not above `minimumUtility` does not count.

| Case | Value |
|---|---|
| A tour that the tour filters keep out of the choice (for example a tour with a trip outside the area) | The tour keeps the modes of the plan. It has one alternative, so its logsum is the utility of these modes |
| A person whose subpopulation has no strategy `DiscreteModeChoice` with a positive weight (for example freight) | `NaN`: the model never chooses the modes of this person |
| Any other person without trips | 0 |
| Any other person with a tour without a feasible alternative | `NaN`, with a warning in the log |

A level of the logsum has no meaning, because a constant can be added to all utilities. Compare the logsums of the same
person in two runs, and read the differences over groups of persons. The difference of a single person carries noise:
the logsum of a later tour depends on the modes that are drawn for the earlier tours (see *Tours of one person* below).

## What the values refer to

- **Travel times**: those after the last iteration, as one more iteration would use them. The file `dmc_utilities.csv`
  is different: it holds the utility of the plan at the last choice of the person, with the travel times of that moment.
  So do not compare the two files person by person.
- **Tours of one person**: the model goes through the tours in their order. The modes of the earlier tours give the
  departure time and the available vehicles of the next one. For the earlier tours, the evaluation takes the modes that
  the model chooses in this evaluation. When the parameter `randomNumbers` of the selector is `fixed`, it uses the same
  random numbers as every other choice of the person.

## Conditions and effects

- The parameter needs the selector `MultinomialLogit`, the model type `Tour` or `EfficientTour`, and
  `eqasim.usePseudoRandomErrors = false`. Otherwise the simulation stops at its start with a message.
- The evaluation works on a copy of each person. It changes no plan and no result in another output file. Only the files
  of the settings name the parameter.
- An error in the evaluation does not stop the simulation: the log has the error, the file is missing, and all other
  outputs are written.
- The same seed and the same number of threads give the same file. With another number of threads, the noise of the
  bicycle router changes, and so do some values.
