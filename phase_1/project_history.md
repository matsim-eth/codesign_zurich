# Project history and details

This file keeps the details that the overview `CLAUDE.md` points to. The overview is short. The section
*Old instructions file (verbatim)* below is the whole `CLAUDE.md` as it was on 12 Dec 2026, before the
overview was shortened. Its sections *Data (git-ignored, under `data/`)*, *Architecture* and *Conventions*
are not repeated in the overview.

## Old instructions file (verbatim)

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

- This repository is a fork of [eqasim-java](https://github.com/eqasim-org/eqasim-java) (git remote
  `upstream`), kept at `matsim-eth/codesign_zurich` (remote `origin`). The working branch is `cmdp_codesign`.
- eqasim extends MATSim, an agent-based transport simulator, with a discrete mode choice model (DMC) and
  with scenario tools. The Swiss model of this branch (package `org.eqasim.switzerland.ch_cmdp`) is the
  digital twin of Zurich.
- The study on this branch is **phase 1**: a Bayesian search over the joint strategies of two
  decision-makers, the municipality (the city of Zurich) and a robotaxi operator. People react through
  the MATSim mode choice. One simulation run evaluates one joint strategy.
- Decisions (user):
  - the target is the Pareto front of policies under the pessimistic ε-rule (10 and 11 Dec 2026): the
    municipality chooses first; the operator may reply with any strategy within ε of its best profit; each
    policy is judged by its front of worst outcomes, and a policy is dominated when another one's worst
    outcomes are no worse. `phase_1/scoping.tex` states the target;
  - the search is a nested Bayesian optimisation with one shared profit model, in BoTorch, with fallbacks if it
    takes too long (11 Dec 2026; `phase_1/spec.tex`, *Search driver*);
  - the runs execute on the ETH Euler cluster (9 Dec 2026).
- People (user, 12 Dec 2026): Lorenzo (the pipeline, the structure of the inputs and outputs, the search, the
  results viewer; the last word on the pipeline at interfaces), Ilia (the report, the social metrics, the
  municipality's levers), Steph (realism, service type, robotaxi mode choice, congestion, emission and PT
  metrics), Kimia (the robotaxi company's service: vehicles, business model, depots, rebalancing), Saverio (no
  role for now). Two people may exchange duties by agreement, with a request and an acceptance.
  `phase_1/spec.tex`, *Roles*, and `phase_1/architecture.puml` give the details.
- Paths in this file: `ch_cmdp/` stands for `switzerland/src/main/java/org/eqasim/switzerland/ch_cmdp/`,
  and `core/...` for `core/src/main/java/org/eqasim/core/...`.

## How the repository is organised

| Path | Content | Edit it when |
|---|---|---|
| `phase_1/scoping.tex` and its PDF | The framework: the templates of the target, the knobs and the metrics | a template is agreed |
| `phase_1/spec.tex` and its PDF | The vision, the components and the interfaces of the study; how to use Euler; the code base and the data available for the metrics; the implementation choices; the changelog; the experiment register | an interface or a component changes; an implementation choice is made; the code changes; an experiment is planned or run |
| `phase_1/architecture.puml` and its SVG | The UML component diagram: the parts of the study, the data objects between them and their owners | a component, an interface or an owner changes |
| `phase_1/literature/` | Reading records for the study's decisions: one file per topic; each work with its evidence basis and the locations of its facts | a work is read for a decision |
| Jira project `ZRT` (see *Workflow*) | The tasks: one epic per part of the study, with its tasks | a task starts, ends or changes |
| `phase_1/Features needed from digital twin.pdf` | The first overview of the metrics and the knobs | never: it is the source of `scoping.tex` |
| `CLAUDE.md` | This guide | the organisation, the workflow or the commands change |
| `docs/` | One page per component of the model | the component changes |
| `core/`, `switzerland/` | The Java code of eqasim and of the Swiss model | the code changes (see below) |
| `data/` | Scenario inputs, supplied jars, run outputs; git-ignored | never committed |

## Working rules

- **Re-use libraries.** For complex algorithms (optimisation, Bayesian search, statistics, geometry,
  routing), use an existing library instead of implementing one; write simple scripts directly
  (user, 10 Dec 2026).
- **`phase_1/scoping.tex` is dry**: statements, formulas and tables on the target, the knobs and the
  metrics; no background, motivation or literature (user, 10 Dec 2026).
- **Framework, not implementation.** `phase_1/scoping.tex` gives the templates and interfaces only, with no
  parameter value and no implementation choice. The person in charge of a task decides its implementation
  and records it in `phase_1/spec.tex`. Parameter values are chosen when an experiment is designed
  (user, 10 Dec 2026).
- **Setup stage: vision and interfaces only** (user, 10 Dec 2026). While the study is being set up,
  `phase_1/spec.tex` defines the vision, the components and the interfaces (the data the components
  exchange) on which everyone will work. No code is written and no implementation is chosen at this stage.
- **One run file per run** (user, 10 Dec 2026). All parameters of a run (strategy, scenario, settings) are
  read from one YAML file; nothing is set by hand or written into the code (`phase_1/spec.tex`, *Data
  objects*, *Run file*).
- **No personal or sensitive data in git** (user, 10 Dec 2026). Each collaborator uses their own Euler
  account. Personal settings (user name, share, paths) live in files ending in `.local.yaml`, which git
  ignores; credentials, keys, run folders, outputs and scenario data are never committed; records store
  locations relative to the root folder of the personal settings (`phase_1/spec.tex`, *Using Euler*).
- **Metric definitions are inputs.** Every metric is computed by the scheme of `phase_1/scoping.tex`,
  *Metrics*, with its parameters read from an input file. Never hard-code a definition (user, 10 Dec 2026).
- **`phase_1/spec.tex` is updated while working**: it integrates the existing documentation with what we
  add, and records what we changed and the experiments (user, 10 Dec 2026).
- **LaTeX with its PDF** (user, 10 Dec 2026). After editing `scoping.tex` or `spec.tex`, rebuild in
  `phase_1/` with `latexmk -pdf <name>.tex`. Accept the build only with zero errors, zero undefined
  references and zero overfull boxes in the log, and commit the `.tex` and the `.pdf` together. The build
  files are git-ignored.
- **PlantUML with its SVG** (user, 12 Dec 2026). After editing a `.puml` file, render it with
  `java -jar plantuml.jar -tsvg <name>.puml` and commit the `.puml` and the `.svg` together. With
  `!pragma layout smetana` in the file, PlantUML needs no Graphviz.
- **What to edit when you work:**

| When you | Edit |
|---|---|
| change code | its tests; the `docs/` page of the component; a row of *Changes* in `phase_1/spec.tex` |
| make an implementation choice | the component's section in `phase_1/spec.tex` |
| agree a template of the target, a knob or a metric | `phase_1/scoping.tex` |
| design, run or finish an experiment | a row of *Experiments* in `phase_1/spec.tex`: its parameter values before the run; its output folder and result after |
| start, finish or change a task | the task in Jira |

## Workflow

Decided by the user on 10 Dec 2026.

- **Tasks** live in Jira: project `ZRT` ("Zurich robotaxi") on the Atlassian Cloud site
  https://ethz-team-osn2vcp9.atlassian.net, which the user administers; the user invites the collaborators.
  The project has one epic per part of the study (scoping file, coordination, spec file, code changes,
  Euler pipeline, search method, pilot experiments, search campaign), each with its tasks.
- **Labels** say who decides a task: `user` (the user), `owner` (an implementation choice of the person in
  charge, recorded in `phase_1/spec.tex`), `experiment` (chosen when an experiment is designed, in its row
  of the experiment register).
- **One branch per task**, created from `cmdp_codesign` and named with the Jira issue key (for example
  `ZRT-21-fare-model`). Commit messages and pull-request titles carry the key as well.
- **Pull requests** merge a task branch into `cmdp_codesign`; another collaborator reviews each one.
- CI tests run only on pushes and pull requests to `develop` (`.github/workflows/maven.yml`): a pull
  request into `cmdp_codesign` runs no tests, so run them locally before asking for a review.

## Data (git-ignored, under `data/`)

- `data/archives/`: the two zip files as received on 9 Dec 2026.
- `data/zurich_scenario/`: the scenario inputs. Config `zurich_config.xml`; a 10 % population sample of
  234,274 agents (149,845 residents of the canton of Zurich, 31,246 freight agents; counted 9 Dec 2026);
  network, transit schedule and vehicles; calibrated mode-choice coefficients
  (`calibrated_dmc_parameters.yml`); cost parameters; public-transport fares (`pricingDescription.xml`,
  `gtfs_zones.csv`); network-calibration targets; the runnable `switzerland_run.jar`.
- `data/zurich_scenario/simulation_output/`: a baseline run of 2 Dec 2026, iterations 0 to 40, about
  1 h 40 min with 48 threads on a cluster. Its `output_config.xml` differs from `zurich_config.xml`: the
  run calibrated agent and subpopulation parameters (`calibrate=agent,subpopulations`) and stopped at
  `lastIteration` 40; the supplied config calibrates nothing and sets `lastIteration` 200. The reference of
  the study is the supplied config, with calibration off (user, 11 Dec 2026; `phase_1/spec.tex`,
  *Reference configuration*).
- `data/zurich_scenario/Zurich_drt_example/`: the robotaxi example. `zurich_drt_config.xml` adds a
  demand-responsive transport (DRT) service of 100 four-seat vehicles (`drt_vehicles_100.xml`).
  `drt_mode_parameters.yml` ends with four illustrative, uncalibrated DRT coefficients. `README.txt` and
  `drt_service_user_guide.pdf` explain the settings, labelled `DRT 1` to `DRT 5` in the config.
  `switzerland-drt.jar` is `switzerland_run.jar` plus the DRT setup of `3817caa85`. The config reads the
  scenario inputs from `..`, so this folder must stay inside `zurich_scenario/`.
- **Code base**: both supplied configs use the trip constraint `AirportConstraint`. This branch lacks it;
  the supplied jars contain it. Both jars match upstream commit `6e20d2348`, and the study merges that commit
  (user, 11 Dec 2026; `phase_1/spec.tex`, *Code base*).

## Build, test, run

JDK 25 and Maven are required (CI uses Zulu 25); MATSim is version 2026.0.

```text
mvn test -B -Dmatsim.preferLocalDtds=true                                  # all tests, as in CI
mvn -pl switzerland -am test -Dtest=TestSwissDrtSetup -Dsurefire.failIfNoSpecifiedTests=false -Dmatsim.preferLocalDtds=true
mvn -Pstandalone -pl switzerland -am package -DskipTests                   # jar: switzerland/target/switzerland.jar
```

- The `standalone` profile also builds the native Rust router for public transport (PT) from
  `matsim-eth/RustRouter`. This needs Git, Cargo and a linker. To avoid it, pass
  compiled libraries with `-Drust.router.nativeDirectory=<dir>` (`ch_cmdp/rustRouting/README.md`) or set
  the POM property `-Drust.router.bundle.skip=true`. A run uses the router only with `--useRustRouter true`.
- Run: `java -Djava.awt.headless=true -Xmx16g -jar switzerland.jar --config-path <config.xml>
  --config:controller.outputDirectory <new folder>`.
  - `--config:GROUP.PARAM VALUE` overrides any config parameter. `--mode-parameter:NAME VALUE` and
    `--cost-parameter:NAME VALUE` override mode-choice and cost coefficients.
  - Paths inside the config are relative to the config file. The output folder and `run_config.xml` are
    relative to the working directory: give each run its own working directory and a new output folder.
  - The Javadoc of `ch_cmdp/RunSimulation.java` lists every option (DSim, PT route cache, Rust router,
    bike teleportation, DRT fleet).
  - `eqasim:termination` can stop a run before `lastIteration`, when the mode shares converge.

## Architecture

- Maven modules: `core` (the eqasim framework) and `switzerland` (the Swiss model) matter here.
  `ile_de_france`, `sao_paulo`, `san_francisco`, `los_angeles`, `examples` and `server` come from upstream.
- `ch_cmdp.RunSimulation` is the main class of the jar. It loads the config; `SwitzerlandConfigurator`
  adds and adapts the config groups; `SwissDrtSetup.applyCommand` adds DRT on request; command-line
  overrides apply; the scenario is loaded and adjusted; `SimulationRuntime.preprocess` makes temporary
  scenario changes, undone before the final output; a MATSim `Controler` runs with the runner's modules.
- Mode choice (eqasim DMC): for each mode, a utility estimator combines the trip variables of a predictor
  with the coefficients of the mode-parameter YAML (`eqasim.modeParametersPath`). A cost model gives the
  monetary cost. The Swiss classes are in `ch_cmdp/mode_choice`: `SwissModeChoiceModule` binds them, and
  `SwissDetailedModeAvailability` gives the modes available to each person. The older packages `ch` and
  `zurich` hold earlier Swiss models; the runner uses only a few classes of `ch`.
- Traffic simulation: QSim by default; DSim with `--use-dsim true` (`docs/dsim.md`). DRT needs QSim.
- DRT (the robotaxi): the MATSim DRT contrib; eqasim's `core/simulation/modes/drt` (utility estimator,
  `DefaultDrtPredictor`, `DrtServiceAreaConstraint`, `DrtAnalysisModule`, the tools `CreateDrtVehicles`
  and `AdaptConfigForDrt`; `docs/on_demand_mobility.md`); and `ch_cmdp/drt/SwissDrtSetup`, which adds DRT
  with `--drt-vehicles <fleet.xml>` to a config without DRT. Gaps stated in its Javadoc:
  - the DRT coefficients are not calibrated;
  - rides are free (`ZeroCostModel`): a priced service needs a fare cost model;
  - the predictor uses the configured worst-case waiting and travel times, not the experienced ones.
- Policies: `core/simulation/policies` has a city tax, a discount and a limited traffic zone. The
  configurator always installs `PolicyModule`, but a policy acts only when the config has the group
  `eqasim:policies`, which neither supplied config has. The runner always installs the road tolls of
  `ch_cmdp/tolls`: car and truck routing count the link attribute `toll` (absent from the supplied network)
  and a penalty on border-crossing links.
- `phase_1/spec.tex`, *Existing components used by the study*, describes the components the study uses;
  *Interfaces of the code changes* gives what each planned change reads, changes and writes.
- `docs/` has one page per component (calibration, routing, QSim engine, link statistics, walking).
  Read the page before changing the component.
- `phase_1/spec.tex`, *Data available for the metrics*, lists the outputs that hold the raw data of the
  phase-1 metrics.

## Conventions

- Pull-request titles follow Conventional Commits (CI workflow `conventional-commits.yml`).
- release-please sets the version strings (lines marked `x-release-please-version`); do not edit them by hand.
- CI runs the tests on pushes and pull requests to `develop`.

## Rules that ended

Removed from `CLAUDE.md` when the setup stage ended (Lorenzo, 14 Dec 2026), with their text as it was:

- Current state: the setup stage. `phase_1/spec.tex` defines the vision, the components and the interfaces.
  No study code is written yet.
- **Setup stage: vision and interfaces only** (Lorenzo, 10 Dec 2026; reworded 13 Dec 2026). No study code is
  written at this stage. Lorenzo may fix an implementation choice when an interface needs it, and records it in
  `phase_1/spec.tex`; the owner of that part may revise it later.
- **When the branch rule starts** (Lorenzo, 13 Dec 2026): from the end of the setup stage, when the collaborators
  start, every change goes through a branch and a pull request, Lorenzo's own edits included. Until then, Lorenzo
  commits directly on `cmdp_codesign`.

## Instructions file before the polish of 21 Dec 2026 (verbatim)

The text below is the whole `CLAUDE.md` as it was before the polish of 21 Dec 2026, which shortened it to an overview.
It sits in a fenced block, unchanged.

````markdown

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

- This repository is a fork of [eqasim-java](https://github.com/eqasim-org/eqasim-java) (git remote
  `upstream`), kept at `matsim-eth/codesign_zurich` (remote `origin`). The working branch is `cmdp_codesign`.
- The study on this branch is **phase 1**: a Bayesian search over the joint strategies of two
  decision-makers, the municipality (the city of Zurich) and a robotaxi operator. People react through
  the MATSim mode choice. One simulation run evaluates one joint strategy.
- Decisions (Lorenzo):
  - the target is the Pareto front of policies under the pessimistic ε-rule (10 and 11 Dec 2026):
    `phase_1/scoping.tex` states the target;
  - the search is a nested Bayesian optimisation with one shared profit model, in BoTorch, with fallbacks if it
    takes too long (11 Dec 2026; `phase_1/spec.tex`, *Search driver*);
  - the runs execute on the ETH Euler cluster (9 Dec 2026).
- People (Lorenzo, 12 Dec 2026): Lorenzo (the pipeline, the structure of the inputs and outputs, the search, the
  results viewer; the last word on the pipeline at interfaces), Ilia (the report, the social metrics, the
  municipality's levers), Stef (realism, service type, robotaxi mode choice, congestion, emission and PT
  metrics), Kimia (the robotaxi company's service: vehicles, business model, depots, rebalancing), Saverio (no
  role for now). Two people may exchange duties by agreement, with a request and an acceptance.
  `phase_1/spec.tex`, *Roles*, and `phase_1/architecture.puml` give the details.
- Paths in this file: `ch_cmdp/` stands for `switzerland/src/main/java/org/eqasim/switzerland/ch_cmdp/`,
  and `core/...` for `core/src/main/java/org/eqasim/core/...`.
- Current state (Lorenzo, 14 Dec 2026): the setup stage is over, and the owners work on their tasks, each on a
  task branch. `phase_1/spec.tex` defines the vision, the components and the interfaces.
- Code base: `cmdp_codesign` holds the upstream commit `6e20d2348`, merged on 12 Dec 2026 (merge commit
  `07a29dec0`). The main class `ch_cmdp/RunSimulation` only calls `ch_cmdp/runtime/SimulationRunner`, which sets
  up and starts a run, robotaxi included (`phase_1/spec.tex`, *Code base*). The architecture notes in
  `phase_1/project_history.md` describe the code before this merge.
- Details (the eqasim and MATSim background, the full text of the decision on the target, the data, the
  architecture of the code, the conventions): `phase_1/project_history.md`, section *Old instructions file (verbatim)*.

## How the repository is organised

| Path | Content | Edit it when |
|---|---|---|
| `phase_1/scoping.tex` and its PDF | The framework: the templates of the target, the knobs and the metrics | a template is agreed |
| `phase_1/spec.tex` and its PDF | The vision, the components and the interfaces of the study; how to use Euler; the code base and the data available for the metrics; the implementation choices; the changelog; the experiment register | an interface or a component changes; an implementation choice is made; the code changes; an experiment is planned or run |
| `phase_1/architecture.puml` and its four SVG views | The UML component diagram: the parts of the study as abstract boxes, their interfaces, the data objects between them and their owners | a component, an interface or an owner changes |
| `phase_1/classes_pipeline.puml`, `phase_1/classes_search_metrics.puml` and their five SVG views | The UML class diagrams of the package `zrt`: its classes and the functions they expose | a public class or function of the package changes |
| `phase_1/uml_style.iuml` | The shared style of the diagrams: Graphviz layout with right-angled arrows, the owners' colours, the symbols of the legends | the style of all diagrams changes |
| `phase_1/collaboration_protocol.md` | How the team works together: the marks of a Jira task, branches and pull requests, fixing or changing an interface, the confidential model, Euler and the runs | the way of working changes; Lorenzo approves |
| `phase_1/requirements.md` | What each collaborator sets up and checks before the first task: accounts, software, the model, the two checks on Euler | a step, a command or a tool changes |
| `phase_1/settings.template.yaml` | The keys of the personal settings, without values; each person's copy, `phase_1/settings.local.yaml`, is git-ignored | a personal setting is added or removed |
| `phase_1/pipeline/` | The study's Python package `zrt`: the data objects, the run builder, the run executor, the metric extraction core, the search, the flow and the command line, with their tests; its README gives the set-up | the Python code changes |
| `phase_1/literature/` | Reading records for the study's decisions: one file per topic; each work with its evidence basis and the locations of its facts | a work is read for a decision |
| `phase_1/project_history.md` | The details moved out of this file: data, architecture of the code, conventions | the details change |
| Jira project `ZRT` (see *Workflow*) | The tasks: one epic per part of the study, with its tasks | a task starts, ends or changes |
| GitLab group `zurich-robotaxi` (private) | `model`: the confidential model (`phase_1/collaboration_protocol.md`, section 5); `results`: the results of the report's experiments, which the report builder reads | the model changes; an experiment of the report ends |
| `phase_1/Features needed from digital twin.pdf` | The first overview of the metrics and the knobs | never: it is the source of `scoping.tex` |
| `CLAUDE.md` | This guide | the organisation, the workflow or the commands change |
| `docs/` | One page per component of the model | the component changes |
| `core/`, `switzerland/` | The Java code of eqasim and of the Swiss model | the code changes |
| `data/` | Scenario inputs, supplied jars, run outputs; git-ignored | never committed |

## Working rules

- **Re-use libraries** for complex algorithms; write simple scripts directly (Lorenzo, 10 Dec 2026).
- **`phase_1/scoping.tex` is dry**: statements, formulas and tables only; no background, motivation or
  literature (Lorenzo, 10 Dec 2026).
- **Framework, not implementation.** `phase_1/scoping.tex` has no parameter value and no implementation
  choice; the person in charge of a task records its implementation in `phase_1/spec.tex` (Lorenzo, 10 Dec 2026).
- **One run file per run** (Lorenzo, 10 Dec 2026): all parameters of a run are read from one YAML file.
- **No personal or sensitive data in git** (Lorenzo, 10 Dec 2026). Personal settings live in
  `phase_1/settings.local.yaml`, a copy of `phase_1/settings.template.yaml` (Lorenzo, 14 Dec 2026); credentials,
  keys, run folders, outputs and scenario data are never committed.
- **Impartial and public** (Lorenzo, 13 Dec 2026). The repository is public and serves every collaborator. No
  file and no commit message holds a detail of one person's setup (their Euler group, their machine, their
  paths) or sensitive information; such details go to Jira or the private notes.
- **The calibrated model is confidential** (data agreement with CSFM, ETH Zurich). No value of it goes into
  git: the documents give the rules, the values stay in the private notes of the model store on GitLab (Lorenzo,
  12 and 13 Dec 2026; `phase_1/collaboration_protocol.md`, section 5).
  Totals and results computed from the model, such as counts of persons or gaps of mode shares from their
  targets, are not values of it (Lorenzo, 13 Dec 2026).
- **Metric definitions are inputs** (Lorenzo, 10 Dec 2026): never hard-code a definition.
- **`phase_1/spec.tex` is updated while working** (Lorenzo, 10 Dec 2026): it records the changes and the experiments.
- **LaTeX with its PDF** (Lorenzo, 10 Dec 2026). After editing `scoping.tex` or `spec.tex`, rebuild in
  `phase_1/` with `latexmk -pdf <name>.tex`. Accept the build only with zero errors, zero undefined
  references and zero overfull boxes in the log (`grep -E "^! |undefined|Overfull|Float too large" <name>.log`
  prints nothing), and commit the `.tex` and the `.pdf` together.
- **PlantUML with its SVG** (Lorenzo, 12 Dec 2026). After editing a `.puml` file, render it in `phase_1` with
  `java -jar plantuml.jar -tsvg <name>.puml` and commit the `.puml` and the `.svg` together. Every diagram
  includes the shared style `phase_1/uml_style.iuml`, which draws right-angled arrows with Graphviz: set the
  environment variable `GRAPHVIZ_DOT` to Graphviz's `dot` program (`phase_1/requirements.md`).
- **Look at every diagram before committing it** (Lorenzo, 21 Dec 2026). Render it, open the image, and check:
  no text on or under an arrow, every arrow in straight horizontal and vertical segments, no crossing arrows and
  no arrows along the same line, each signature on one row, and a legend that shows the symbols. Split a crowded
  view into smaller views.
- The full text of each rule: `phase_1/project_history.md`, section *Working rules*.

What to edit when you work:

| When you | Edit |
|---|---|
| change code | its tests; the `docs/` page of the component; a row of *Changes* in `phase_1/spec.tex` |
| make an implementation choice | the component's section in `phase_1/spec.tex` |
| agree a template of the target, a knob or a metric | `phase_1/scoping.tex` |
| design, run or finish an experiment | a row of *Experiments* in `phase_1/spec.tex`: its parameter values before the run; its result after; for an experiment of the report, its results in the results store (`phase_1/spec.tex`, rule *Results store*) |
| start, finish or change a task | the task in Jira |

## Workflow

Decided by Lorenzo on 10 Dec 2026. The to-do list is the Jira project `ZRT`. The team's full protocol is
`phase_1/collaboration_protocol.md` (adopted 13 Dec 2026).

- **Tasks** live in Jira: project `ZRT` ("Zurich robotaxi") on https://ethz-team-osn2vcp9.atlassian.net.
- **Labels** (Lorenzo, 13 Dec 2026): each task has one theme label and one decision label, which says who decides:
  `decide-lorenzo`, `decide-owner` or `decide-experiment`. The protocol lists the themes.
- **One branch per task**, created from `cmdp_codesign` and named with the Jira key (for example
  `ZRT-21-fare-model`). Commit messages and pull-request titles carry the key.
- **Branch rule for everyone** (Lorenzo, 13 and 14 Dec 2026): since 14 Dec 2026, the end of the setup stage, every
  change goes through a branch and a pull request, Lorenzo's own edits included.
- **Pull requests** merge a task branch into `cmdp_codesign`; another collaborator reviews each one, and Lorenzo
  merges it (Lorenzo, 14 Dec 2026).
- CI tests run only on pushes and pull requests to `develop`: run the tests locally before a review.
- Details: `phase_1/project_history.md`, section *Workflow*.

## Build, test, run

JDK 25 and Maven are required; MATSim is version 2026.0.

```text
mvn test -B -Dmatsim.preferLocalDtds=true                                  # all tests, as in CI
mvn -pl switzerland -am test -B -Dmaven.test.failure.ignore=true -Dmatsim.preferLocalDtds=true   # before a review
mvn -pl switzerland -am test -Dtest=TestSwissDrtSetup -Dsurefire.failIfNoSpecifiedTests=false -Dmatsim.preferLocalDtds=true
mvn -Pstandalone -pl switzerland -am package -DskipTests                   # jar: switzerland/target/switzerland.jar
```

- The study's Python package `phase_1/pipeline` (Python 3.10 or later): set-up in its README; run its tests in
  that folder with `python -m pytest -q`, in its environment.
- Run: `java -Djava.awt.headless=true -Xmx16g -jar switzerland.jar --config-path <config.xml>
  --config:controller.outputDirectory <new folder>`.
- The jar for the runs is built on Euler (Lorenzo, 13 Dec 2026), with the Java and Maven modules of
  `phase_1/spec.tex`, *Euler facts*.
- Euler from Claude Code: only through the person's SSH agent, as
  `SSH_AUTH_SOCK=<socket> ssh -o BatchMode=yes <ETH user name>@euler.ethz.ch '<command>'`, with
  `bash -l -c "<command>"` for commands that need `module load`. The socket and the user name are in the person's
  `phase_1/settings.local.yaml` (keys `ssh_auth_sock` and `euler_user`). The person types every password,
  passphrase and token (`phase_1/requirements.md`, section 4, *Access for a coding agent*).
- Known test failures: at `6e20d2348`, 9 tests of `core` and 1 of `switzerland` fail in upstream code (Jira task
  *Upstream test failures at 6e20d2348*). Compare a test run with that list before blaming your change.
- Details (the Rust router, the overrides, the working directory): `phase_1/project_history.md`, section
  *Build, test, run*.
````
