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
- Current state (Lorenzo, 14 Dec 2026): the setup stage is over, and the owners work on their tasks, each on a
  task branch.
- Details, in `phase_1/project_history.md`: the code base and the paths are in the section *Instructions file
  before the polish of 21 Dec 2026 (verbatim)*. The full decisions, the eqasim and MATSim background, the data,
  the architecture of the code and the conventions are in the section *Old instructions file (verbatim)*; its
  architecture notes describe the code before the merge of the upstream commit `6e20d2348` (12 Dec 2026).
  `phase_1/spec.tex` defines the vision, the components and the interfaces.

## How the repository is organised

| Path | Content | Edit it when |
|---|---|---|
| `phase_1/scoping.tex` and its PDF | The framework: the templates of the target, the knobs and the metrics | a template is agreed |
| `phase_1/spec.tex` and its PDF | The vision, the components and the interfaces of the study; how to use Euler; the code base and the data available for the metrics; the implementation choices; the changelog; the experiment register | an interface or a component changes; an implementation choice is made; the code changes; an experiment is planned or run |
| `phase_1/architecture.puml` and its four SVG views | The UML component diagram: the parts of the study as abstract boxes, their interfaces, the data objects between them and their owners | a component, an interface or an owner changes |
| `phase_1/classes_pipeline.puml`, `phase_1/classes_search_metrics.puml` and their ten SVG views | The UML class diagrams of the package `zrt`: its classes and the functions they expose; `phase_1/pipeline/tests/test_uml.py` fails when a public name is in no view | a public class or function of the package changes |
| `phase_1/uml_style.iuml` | The shared style of the diagrams: Graphviz layout with right-angled arrows, the owners' colours, the symbols of the legends | the style of all diagrams changes |
| `phase_1/collaboration_protocol.md` | How the team works together: the marks of a Jira task, branches and pull requests, fixing or changing an interface, the confidential model, Euler and the runs | the way of working changes; Lorenzo approves |
| `phase_1/requirements.md` | What each collaborator sets up and checks before the first task: accounts, software, the model, the two checks on Euler | a step, a command or a tool changes |
| `phase_1/settings.template.yaml` | The keys of the personal settings, without values; each person's copy, `phase_1/settings.local.yaml`, is git-ignored | a personal setting is added or removed |
| `phase_1/pipeline/` | The study's Python package `zrt`: the data objects, the run builder, the run executor, the metric extraction core, the search, the flow and the command line, with their tests; its README gives the set-up | the Python code changes |
| `phase_1/pipeline/container/` | The container image of the package: its definition, its fixed packages, and the stored result of the check `zrt container check` | a library version changes; a search changes on purpose |
| `.github/workflows/zrt-container.yml` | The check that GitHub makes for a pull request that changes the package | the check changes |
| `phase_1/geodata/` | The region of the digital twin, and the 12 districts of the city: the zones of the service area and of the maps; its README gives the sources | the region or the zones change |
| `phase_1/literature/` | Reading records for the study's decisions: one file per topic; each work with its evidence basis and the locations of its facts | a work is read for a decision |
| `phase_1/lean-audit/` | The proofs of statements of `scoping.tex`, checked with Lean (a program that checks proofs): one folder per check, with the statements (`paper.md`), the Lean file and the report | a statement that a check proves changes |
| `phase_1/project_history.md` | The details moved out of this file: data, architecture of the code, conventions, the old instructions file | the details change |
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
- **A wrapper around the digital twin** (Lorenzo, 30 Dec 2026). We build the program around the digital twin. We change
  the digital twin where the study needs it: to model the robotaxi, for a sensitivity analysis, or for another study.
  Do not spend effort on changes of its core that have a large effect and little evidence behind them.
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
- **Studies are fully reproducible** (Lorenzo, 29 Dec 2026): the same inputs give the same result to the last digit.
  Seed every random choice. Fix what else decides the arithmetic (the number of threads, the instruction set of the
  processor), and record what cannot be fixed (the library versions, the platform, the versions of the code and of
  the model). The experiments of the report run in the container, `zrt experiment --container` (Lorenzo,
  30 Dec 2026). Details: `phase_1/spec.tex`, *Search driver*, *Same arithmetic* and *Container*.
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
- The full text of each rule: `phase_1/project_history.md`, section *Instructions file before the polish of
  21 Dec 2026 (verbatim)*, subsection *Working rules*. The older section *Old instructions file (verbatim)* keeps
  the rules as they were on 12 Dec 2026.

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
- GitHub runs the Java tests only on `develop`: run the tests locally before a review. For a pull request that changes
  `phase_1/pipeline`, GitHub repeats a small search in the container and compares it with the stored result
  (`.github/workflows/zrt-container.yml`); it uses the public repository and invented numbers only.
- Details: `phase_1/collaboration_protocol.md`. The two sections *Workflow* in `phase_1/project_history.md` are older
  versions of this one.

## Build, test, run

JDK 25 and Maven are required; MATSim is version 2026.0. Tests before a review: in the repository root
`mvn -pl switzerland -am test -B -Dmaven.test.failure.ignore=true -Dmatsim.preferLocalDtds=true`; in
`phase_1/pipeline` (Python 3.10 to 3.13, set-up in its README) `python -m pytest -q`.

- Euler from Claude Code: only through the person's SSH agent, as
  `SSH_AUTH_SOCK=<socket> ssh -o BatchMode=yes <ETH user name>@euler.ethz.ch '<command>'`, with
  `bash -l -c "<command>"` for commands that need `module load`. The socket and the user name are in the person's
  `phase_1/settings.local.yaml` (keys `ssh_auth_sock` and `euler_user`). The person types every password,
  passphrase and token (`phase_1/requirements.md`, section 4, *Access for a coding agent*).
- Build the jar with `clean package` (`phase_1/requirements.md`, section 4). Without `clean`, a build over an older jar
  gave a jar with the old classes, and Maven reported no error (31 Dec 2026).
- Every test of `core` and `switzerland` passes or is skipped, on Windows and on Linux (30 Dec 2026). So a failing test
  points to your change. The Jira task *Upstream test failures at 6e20d2348* keeps the causes of the ten failures
  repaired on that day.
- Details (the other Maven commands, the run command, the Rust router, the overrides, the working directory):
  `phase_1/project_history.md`, the subsection *Build, test, run* in both sections, *Instructions file before the polish
  of 21 Dec 2026 (verbatim)* and *Old instructions file (verbatim)*. The command of the jar there is older: it has no
  `clean`.
