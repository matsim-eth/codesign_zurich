# zrt: the pipeline of the Zurich robotaxi study (phase 1)

`zrt` is a Python package. It takes an experiment from its files to its result. It builds the run folders of the
simulation. It sends the runs to Euler (the ETH cluster) with Slurm (the job scheduler of Euler). It reads the
outputs, computes the metrics, and searches for good policies. It also gives a command line, `zrt`. The core of the
package never contains a metric or a model value. The owners write small objects for them, and the core calls them
(section 4).

The values in the examples are made up. They are not decisions of the study. Run every command in this file from
the folder `phase_1/pipeline` of the repository, unless the text says another place.

## The parts of the package

| Box | Module | What it does | Spec component (`phase_1/spec.tex`) |
|---|---|---|---|
| data | `zrt.data` | the YAML file formats as pydantic models: run file, knob domains, metric definitions, records, search result, experiment | Data objects |
| hosts | `zrt.hosts` | runs a command and moves files, on this computer (`LocalHost`) or on Euler over SSH (`SshHost`) | Using Euler |
| builder | `zrt.builder` | turns a run file into a run folder; the appliers turn knob values into inputs | Run builder |
| executor | `zrt.executor` | writes the Slurm job script, submits it, follows it, writes the run record; runs many jobs at once | Run executor |
| metrics | `zrt.metrics` | calls the providers of the metric owners and applies the scheme of `scoping.tex` | Metric extraction |
| search | `zrt.search` | the nested Bayesian search with BoTorch | Search driver |
| municipality | `zrt.municipality` | the tax and the subsidy of the municipality, each with a check of its form against the knob domains | Interfaces of the code changes, Money flows |
| flow | `zrt.flow`, `zrt.report` | drives one experiment: checks, reference run, runs, metrics, search; calls the report builder | Experiment flow, Report builder (the hook only) |
| container | `zrt.container` | runs an experiment in a container image, so that every computer gives the same result | Search driver, *Container* |
| test game | `zrt.game` | replaces the simulation by a synthetic game with a known answer, to test the search and the flow (section 3.5) | Test game |
| command line | `zrt.cli` | the command `zrt` | none (a tool of the pipeline) |
| reproducibility | `zrt.reproducibility` | fixes the numerical settings of the libraries; records the platform and the versions | Search driver (*Same arithmetic*), Experiment flow (*Platform of a search*) |

## 1. Set up

Every step below has three parts: the command, the place where you run it, and a check.

### 1.1 On a work computer (Git Bash)

- Needs Python 3.10, 3.11, 3.12 or 3.13: the fixed versions of numpy and SciPy (`constraints.txt`) have no ready
  package for a later Python. Check: `python --version` prints one of the four.
- Place: Git Bash, in the folder `phase_1/pipeline`.

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -c constraints.txt -e ".[search,dev]"
```

On macOS or Linux, the first two lines are `python3 -m venv .venv` and `source .venv/bin/activate`. If
`python3 --version` prints another version than these four, use the command of one of them, for example `python3.13`.
Git ignores the folder `.venv`.

On a Mac with an Intel processor, the third line fails: the fixed version of PyTorch has no ready package for it
(checked on 1 Jan 2027). Install without the search there: `pip install -c constraints.txt -e ".[dev]"`. Then run a
search in the container, with the option `--container` (section 3.6).

Check: `zrt --help` prints the list of commands.

The search needs PyTorch and BoTorch (the extra `search`). Without them, everything else works. Only the search
experiments need them.

**Versions.** The file `constraints.txt` lists the versions of the main libraries that we test with. The option
`-c constraints.txt` makes pip install these versions. `pyproject.toml` pins no version. Check:
`python -m pip freeze` shows the versions of `constraints.txt` (torch may end in `+cpu`).

**The same result again.** A search gives the same result, to the last digit, with the same inputs, the same code, the
same library versions and the same operating system. The number of threads and the processor also change the last
digits. So `zrt` fixes what depends on them: one thread, the oldest instruction set of the libraries on x86-64
processors, and numpy and SciPy for 15 functions of PyTorch whose last digit differs between processors of Intel and of
AMD. It overrides the settings of your shell. The settings hold for the whole program that imports `zrt` and for the
programs that it starts: their numerical libraries use one thread too. In your own script, import `zrt`
before numpy, SciPy and PyTorch. The search result records everything that decides the arithmetic, in its fields
`versions` and `platform`. Check: `platform` has `numerical_settings: one thread, baseline instruction set`.
A computer with another operating system gives other last digits. The container of section 3.6 gives every computer the
same system and the same libraries.

### 1.2 Your personal settings

- Place: Git Bash, in the repository folder (`codesign_zurich`), once.
- Then open `phase_1/settings.local.yaml` and fill in the keys. The file is never committed.
  See `phase_1/requirements.md`, sections 2 to 4.

```bash
cp phase_1/settings.template.yaml phase_1/settings.local.yaml
```

- On the computer that runs the experiment, set these keys:
  - `euler_user`, `ssh_auth_sock`, `euler_share`: your access to Euler.
  - `runs_root` and `scenario_dir`: folders **on Euler**, written as Euler sees them.
  - `results_store_dir`: your clone of the private results store, **on the computer that runs the experiment**.
    The results of an experiment go to `<results_store_dir>/experiments/<experiment_id>/`.
  - `local_cache_dir` (optional): a folder on this computer for the copies of the needed outputs of the runs, for the
    files of the test game (section 3.5) and, on Euler, for the container image (section 3.6). The default is
    `~/.cache/zrt`. The folder must be outside every git repository: the raw outputs come from the confidential model
    and must never be committed. With `--host euler`, `zrt experiment` refuses a folder inside a repository.
  - These two folders may hold `~` or a variable, for example `$HOME`. A variable that is not set stops the command with
    its name.
  - `jar_path` (optional): the jar of the model, as a path on Euler. The clone of the repository on Euler may have
    another name than `codesign_zurich`. Then set `jar_path` to match.
- Check, from `phase_1/pipeline`: `zrt settings` lists each key as `set`, `not set` or `default`; for
  `euler_share` it prints the share itself. It never prints your user name, your paths or your SSH socket.

### 1.3 Check the connection to Euler

- Place: Git Bash on your work computer. Your SSH agent must run and hold your key
  (`phase_1/requirements.md`, section 4).
- Step 1: `zrt settings`. Check: `euler_user` and `ssh_auth_sock` are `set`.
- Step 2: run `hostname` on Euler through your SSH agent. Replace the two words in angle brackets with the values of
  your settings file:

```bash
SSH_AUTH_SOCK=<your ssh_auth_sock> ssh -o BatchMode=yes <your euler_user>@euler.ethz.ch hostname
```

- Check: the command prints the name of an Euler login node and asks for no password. If it asks for a password or
  prints an error, stop and fix the agent first (`phase_1/requirements.md`, *If a step fails*).

### 1.4 On Euler

Do this only when the flow itself runs on Euler (section 3.3). Place: your own SSH session on Euler.

The package gets a clone of its own. The clone that built the jar must stay at the code version of the runs,
because the run executor checks it before every job; the package may be newer. The commands below make a small
clone that holds only the files directly in `phase_1`, the package and the zones of the service area (about 6 MB). They
work with the git of Euler (2.34); keep the `init` line, because this version accepts `--cone` only there.

```bash
git clone --depth 1 --branch cmdp_codesign --filter=blob:none --sparse https://github.com/matsim-eth/codesign_zurich.git $HOME/zrt_code
git -C $HOME/zrt_code sparse-checkout init --cone
git -C $HOME/zrt_code sparse-checkout set phase_1/pipeline phase_1/geodata
```

Check: `ls $HOME/zrt_code/phase_1` lists `geodata`, `pipeline` and `settings.template.yaml`. If a clone lacks
`geodata`, add it: `git -C $HOME/zrt_code sparse-checkout add phase_1/geodata`. Do not take a folder out of the sparse
checkout later: git then removes its ignored files, your settings file included.

Then the Python environment. The two `module load` commands are separate lines on purpose. A pipe or a combined
line can lose the loaded modules (`phase_1/requirements.md`, *If a step fails*). The first `pip` line installs the
build of torch without GPU support; without it, pip installs the GPU build, several GB larger.

```bash
module load stack/2024-06 gcc/12.2.0
module load python/3.11.6
python -m venv $HOME/zrt-venv
source $HOME/zrt-venv/bin/activate
pip install torch -c $HOME/zrt_code/phase_1/pipeline/constraints.txt --index-url https://download.pytorch.org/whl/cpu
pip install -c $HOME/zrt_code/phase_1/pipeline/constraints.txt -e "$HOME/zrt_code/phase_1/pipeline[search,dev]"
```

Check: `zrt --help` prints the list of commands. The environment takes about 1.5 GB and 35,000 files of your home
quota (`quota -s` shows both). In every later login, run the two `module load` lines and the `source` line again.
To update the package later: `git -C $HOME/zrt_code pull`.

The flow reads your personal settings on Euler too, so make them there once, in the new clone:

```bash
cp $HOME/zrt_code/phase_1/settings.template.yaml $HOME/zrt_code/phase_1/settings.local.yaml
```

Fill in the keys. On Euler the paths are local paths: `runs_root`, `scenario_dir`, `jar_path` (only if your jar is
not at the default place), `results_store_dir` and `local_cache_dir`. `results_store_dir` is a folder outside every
repository, for example `$HOME/zrt_results`, not a clone of the results store: the README of the results store says
how a folder from Euler enters it. `euler_user` and `ssh_auth_sock` are not needed, because you use `--host local`
there. Check, from `$HOME/zrt_code/phase_1/pipeline`: `zrt settings` lists the keys as `set`.

## 2. Run the tests

The tests use a fake host and fake outputs. They need no Euler and no network. The whole suite takes about 15
minutes on a laptop, most of them for the tests of the search. Place: `phase_1/pipeline`.

```bash
python -m pytest -q
```

Check: the last line says `passed`, with no failure. One file only: `python -m pytest -q tests/test_flow.py`.
The search tests, and the tests of the test game that compute a hypervolume, need PyTorch and BoTorch.
Without them, they are skipped.

## 3. The commands

Give another settings file with `--settings FILE` before the command name. `zrt validate`, `zrt container build` and
`zrt report --experiments-root` use no personal setting and work without the file.
The option `--host` says where the runs are. `euler` (default): on Euler, which your computer reaches over SSH. `local`:
on the computer where you type the command. Use `local` on Euler itself (section 3.3); a work computer has no Slurm to
start a run. `zrt experiment` and `zrt extract` also take `game`, for the test game (section 3.5).
Write the option after the command name. Add `-v` before the command name to see progress messages. A command that fails
prints `error: ...` and exits with code 1. An error in the command line itself, such as an unknown option, exits with
code 2.

| Command | What it does | Example |
|---|---|---|
| `zrt settings` | shows which personal settings are set | `zrt settings` |
| `zrt validate KIND FILE` | checks the format of a file; KIND is `run`, `domains`, `metrics` or `experiment`. For `experiment`, it also checks the knob values of the profiles and calls the checks of the providers (section 4.3). It starts no run | `zrt validate experiment examples/experiment.yaml` |
| `zrt build RUN_FILE` | builds the run folder on the host; `--domains FILE` also checks the knob values against the domains; `--overwrite` moves an old folder to `<run id>.prev-<UTC time>` beside it and builds a new one | `zrt build examples/run_file_robotaxi.yaml` |
| `zrt submit RUN_FOLDER` | submits the job of a built folder, or uses the job of this folder that already waits or runs; `--wait` waits and writes the run record | `zrt submit --wait '$HOME/zrt_runs/example-pilot/example-r0001'` |
| `zrt run RUN_FILE` | builds, submits and waits; takes `--domains` and `--overwrite` as `zrt build` does | `zrt run examples/run_file_robotaxi.yaml` |
| `zrt experiment EXPERIMENT_FILE` | checks the experiment, runs the reference run, then the profiles (a pilot) or the search; writes the results to the results folder | `zrt experiment examples/experiment.yaml` |
| `zrt extract EXPERIMENT_FILE` | computes the metrics of the completed runs of an experiment again, with changed metric definitions (section 3.7) | `zrt extract examples/experiment.yaml` |
| `zrt container build` | builds the container image on this computer (section 3.6); `--wheels FOLDER` takes the packages from a folder; `--sif FOLDER` also writes the image as one file for Euler | `zrt container build` |
| `zrt container check` | repeats a small search in the container and compares it with the stored result; `--store` replaces the stored result | `zrt container check` |
| `zrt report REPORT_FILE` | builds the report of experiments that are done; `--report-builder PACKAGE.MODULE:NAME` (needed); `--experiments-root FOLDER` (default: `<results_store_dir>/experiments`) | `zrt report report.yaml --report-builder my_report:MyReport` |

- `zrt submit` needs a folder that `zrt build` made. Run `zrt build examples/run_file_robotaxi.yaml` first. The
  folder must be `<runs_root>/<experiment>/<run id>`. Use your own `runs_root` in the example; `$HOME/zrt_runs` is
  only an example. A folder at another place is refused.
- Before you build a run, set `code_version` in its run file to the commit of your jar. This command prints it, in your
  SSH session on Euler: `git -C $HOME/codesign_zurich rev-parse --short=9 HEAD`. The run executor compares the two, and
  stops when they differ. It reads the copy of the run file in the run folder: after a change of `code_version`, build
  the folder again, with `--overwrite`. The example files hold the commit of an older jar.
- Checks. `zrt validate` prints `OK: <file> is a valid <kind> file`. `zrt build` prints `built <folder>`. `zrt run`
  and `zrt submit --wait` print `run <id>: completed`. `zrt report` prints `report built: <path>`.
- `zrt build`, `zrt run` and `zrt experiment` also take `--applier PACKAGE.MODULE:NAME`, once for each knob applier
  (section 4). `zrt experiment` also takes `--report-builder PACKAGE.MODULE:NAME`, `--report-file FILE` and
  `--results-dir FOLDER` (default: `<results_store_dir>/experiments/<experiment_id>`). Without a results folder, it
  stops with a message. When you run the same experiment again with an input file that changed, it stops with
  the message "the inputs changed since the experiment started"; `--overwrite` replaces the stored copies. The
  evaluations already stored are kept, and they were computed with the old inputs. The reference run runs again
  when its scenario or its settings changed (of the resources, only `cpus` counts), or when its outputs are missing
  (section 3.2). To compute the metrics of finished runs again with new definitions, use `zrt extract` (section 3.7).
  The inputs are
  checked once, at the start of the command. With `--host game`, the game file `game.yaml` is an input too. When a
  search goes on after a stop, on another platform or with other versions, it also stops; `--accept-platform` lets it
  go on (section 3.2). `--container` runs the experiment in the container (section 3.6).
- The run file: `settings.sample_size` must equal the parameter `eqasim.sampleSize` of the config of the scenario.
  `zrt build` stops otherwise. The supplied population is a sample of 10 %, so its runs have `sample_size: 0.1`.
  A config without this parameter, such as that of the test game, is not checked.
- An experiment file has `profiles` (a pilot) or `search`, not both. A file with neither is refused. Check:
  `zrt validate experiment FILE` prints `OK`.
- A run whose submission fails also leaves a run record with the status `failed`, with `zrt run` and
  `zrt submit --wait`; the record of an earlier job in the folder stays as it is. `zrt experiment` tries the submission
  again. When no job can be submitted, it stops and keeps the runs that wait (section 3.2).
- A run folder never has two jobs at a time. So after a stop of `zrt run` or `zrt submit --wait`, for example a closed
  laptop, `zrt submit --wait RUN_FOLDER` goes on waiting for the job that waits or runs. If the job has ended already,
  the command submits a new one, and the run is simulated again. When you build a folder again while its old job waits
  or runs, the next submission cancels the old job.
- The iterations: `iterations` of the run settings is the number of iterations of a run. Without it, a run has 41
  iterations, 0 to 40, like the supplier's stored run.
- The seed: `seed` of the run settings of an experiment is the base seed. Each run of the experiment, the reference
  run included, has a seed of its own, made from the base seed and the number of the run. So the random numbers of two
  runs are unrelated. The run file of a run gives its seed (`settings.seed`). A profile of a pilot can set the seed of
  its run: write `seed: <number>` beside `municipality` and `operator`. `zrt build` and `zrt run` use the seed of the
  run file as it is.
- `--domains` needs a run file that sets every knob of the domains, the fixed knobs included. The example run files
  set no knobs, so build them without `--domains`.
- Rules of the knob domains. A knob without `fixed_value` is free.
  - The bounds of an integer knob are integers.
  - `tax_rates`, `subsidy_rates`, `incentives` and `fleet_size` are 0 or more: no `lower` below 0.
  - A placement knob with `choices` takes only a `rule` of its choices.
  - A free knob has at least two values. A knob with equal bounds, or a categorical knob with one choice, is a fixed
    knob: give it `fixed_value`.
  - Each component of a free integer knob has two values or more.
  - The knob `service_area` has two forms: `zones` (the default), a set of zones, and `streets`, a list of links of the
    road network. The program does not implement `streets` yet: `zrt experiment` stops with a message.
  - Check: `zrt validate domains examples/knob_domains.yaml` prints `OK`. A file that breaks a rule gives an error
    that names the knob.
- The zones: the choices of `service_area` are names of zones. The key `zones` of the experiment file gives the file of
  their shapes (GeoJSON). The 12 districts of the city are in `phase_1/geodata/city_districts/`:

  ```yaml
  zones:
    file: ../../geodata/city_districts/Stadtkreise.geojson   # relative to the folder of the experiment file
    name_property: bezeichnung                               # the property that holds the name of a zone: "Kreis 1"
  ```

  Each zone needs its own name and a polygon. The flow copies the file into the results folder, for the maps of the
  report. An experiment without shapes leaves the key out, as the test game does.

### 3.1 What `zrt experiment` does

1. **Pre-flight check**, before any run. It stops with one message that lists every problem:
   - a knob that reaches a run has no applier: a knob of a pilot profile, or any knob of the domains of the
     municipality or of the operator, fixed knobs included (a pilot profile that leaves out a fixed knob receives
     its fixed value). `tax_rates` and `subsidy_rates` need none (section 4.1). Or the run setting
     `robotaxi_predictions`, `predicted_wait_limit_s`, `service_type` or `rebalancing` is set and no applier of that
     name is given. The message names the knob or the setting;
   - the `people_knobs` of the scenario do not agree with the knob domains: a value that the domain does not allow,
     or a fixed knob that the scenario leaves out;
   - `scenario` and `reference_scenario` of the experiment differ: a reference run has the scenario of the runs
     of its experiment. The message names the fields that differ;
   - an output that a metric provider needs is not matched by `outputs_to_keep` (bash globs relative to the output
     folder, as the job uses them: `*` does not cross `/`, so `*.csv` does not match `ITERS/it.1/x.csv`);
   - a provider cannot be loaded, or its check (section 4.3) finds a wrong form or a wrong parameter in the metric
     definitions. The message names the metric or the money flow, and the provider;
   - the zones file is missing or broken, or a choice of `service_area` is not the name of one of its zones; or the
     form of `service_area` is `streets`;
   - the service area of a search can be empty (a `service_area` without a `fixed_value` always can), and the domain of
     `fleet_size` does not contain 0: with an empty service area there is no robotaxi service, so the only fleet is 0.
     The search then makes one run for this policy;
   - a profile of a pilot makes no valid run file, for example an empty service area with a positive fleet, or has a
     knob outside its domain. The message names the number of the profile;
   - the check of an applier (section 4.1) refuses a value, for example a wrong name in `service_type`. For a pilot,
     the flow calls the checks on each profile; for a search, on the run settings and the fixed knobs;
   - a search has no objective metric, or no `money_flows` in the metric definitions (the profit would be
     undefined);
   - the `money_flows` of a search lack the entry of one of the five money flows (section 4.3);
   - the `delta` of a search does not have one number for each objective;
   - the `reserve` of a search is not smaller than its `budget_runs`, or a knob of the type `placement` has no
     `fixed_value`: a search cannot choose a placement rule;
   - a search needs PyTorch and BoTorch, and one of them cannot be imported;
   - with `--host euler`, the cache folder is inside a git repository;
   - the flow runs as a Slurm job on Euler, on the public share, and a run asks for more than 47 cores.
2. **The reference run**, once. It has no robotaxi and no knob of the municipality or of the operator. Its record
   is reused later only if its status is `completed`, its output folder still holds files or there is a local copy of
   them, and its run file holds the present scenario and settings (of the resources, only `cpus` counts).
   When the run folder is gone and the local copy is there, the command cannot compare the settings: it warns and uses
   the copy. This holds for the runs of a pilot too.
   Its job is recorded in `reference_job.yaml` when it is submitted: after a stop, the next call waits for that
   job instead of submitting a second one.
3. **A pilot** runs the profiles of the file. **A search** runs the batches of its driver.
4. After each batch, it writes `evaluations.yaml` and the records of the runs. A constraint is stored as
   `value - bound`: a value of 0 or less means that the constraint holds.
5. At the start, it writes `experiment_entry.yaml` with the status `running`. At the end, it sets `done`.
6. With `--report-builder` and `--report-file`, it then builds the report, if every experiment of the report file
   is done. The results folders must lie side by side, each with the name of its experiment. If another experiment
   is not done, the command names it and says to use `zrt report` later; the exit code does not change. If the
   report builder fails, the exit code is 1, the experiment stays `done` and `zrt report` can build the report
   later. Before the runs, the pre-flight check reads the report file: it needs the key `experiments`, and if the
   file lists the experiment, the results folder must have the name of the experiment.

**The search settings.** The key `search` of the experiment file holds these keys. `epsilon` and `budget_runs` are
required.

| Key of `search` | Default | Meaning |
|---|---|---|
| `epsilon` | required | the tolerance of the ε-best responses of the operator, in the unit of the profit; 0 or more |
| `budget_runs` | required | the number of runs of the search, without the reference run; 1 or more |
| `initial_policies` | 6 | the number of policies of the first design; 1 or more. The design has fewer when the budget without the reserve is too small for it |
| `initial_responses` | 3 | the number of operator responses for each policy of the first design; 1 or more |
| `batch_policies` | 2 | the number of new policies in each later batch; 1 or more |
| `batch_responses` | 2 | the number of operator responses for each policy of a later batch; 1 or more |
| `seed` | 0 | the seed of the random numbers of the search |
| `delta` | none | the tolerances on the objectives, one positive number each; without them, the front is P_ε, for tests only |
| `feasibility_level` | 0.95 | the probability for the constraints (see below); more than 0 and less than 1 |
| `reserve` | 0 | the last runs of the budget, with new seeds at the estimated worst responses of the front; 0 or more, and less than `budget_runs` |
| `hv_approx_min_objectives` | 4 | from this number of objectives, qLogNEHVI is approximate; 1 or more |
| `hv_alpha` | none | the level of this approximation, 0 or more; without it, BoTorch's value, at least 1e-3 |

**The verdict on the constraints.** The search setting `feasibility_level` (in the key `search` of the experiment
file; between 0 and 1, default 0.95) is the probability with which a policy must respect all the constraints together,
at every ε-best response of the operator, under the search's models. A higher level gives safer and fewer feasible
policies. In `search_result.yaml`, each policy also has `feasible_probability`, the estimate of this probability
(empty without constraints).

The results folder holds:

| File | Content |
|---|---|
| `experiment_entry.yaml` | id, purpose, settings, epsilon, status, the runs so far, the paths of the input copies |
| `inputs/experiment.yaml`, `inputs/knob_domains.yaml`, `inputs/metric_definitions.yaml` | byte-for-byte copies of the experiment file, the knob domains and the metric definitions, made before the first run |
| `evaluations.yaml` | every evaluation so far |
| `pending.yaml` | the batch being run: its runs, profiles and job identifiers, and the evaluations of the runs that have ended |
| `inputs/zones.geojson` | the copy of the zones file, if the experiment file names one |
| `inputs/game.yaml` | with `--host game` only: the copy of the game file |
| `flow.lock` | exists only while the command runs: its process id and start time (UTC) |
| `reference_job.yaml` | the last job submitted for the reference run, and whether its record is in the results folder |
| `platforms.yaml` | of a search: the platform and the versions that chose its runs, and from which evaluation on |
| `search_result.yaml` | the result of a search |
| `runs/<run id>/run_record.yaml` | the record of a run |
| `runs/<run id>/metric_record.yaml` | the metrics of a completed run |
| `runs/<run id>/diagnostics/<metric>.csv` | the parts of a metric with `keep_parts: true` (section 4.2) |
| `inputs/metric_definitions.<version>.yaml` | the changed definitions of a call of `zrt extract` (section 3.7) |
| `runs/<run id>/metric_record.<version>.yaml` | the metrics of a completed run with these definitions |

The flow copies from Euler only the outputs that the providers need: the `needed_outputs` of every metric and
money-flow provider. They go into `<local_cache_dir>/outputs/<experiment_id>/<run id>/`. The other kept outputs
stay on Euler. The copies are never inside the repository. Beside each copy, `<run id>.source.yaml` names the job
that produced it. A copy that comes from another job is moved aside (to `<run id>.old1`, ...) and copied again. A run that is built or
submitted again always gets a new copy.

### 3.2 Stop and resume

If the command stops (a crash, a closed laptop), run **the same command again**. The flow reads
`evaluations.yaml`. A pilot skips the profiles that already completed. A search counts the earlier evaluations in
its budget and uses them in its models. New runs get new identifiers: the numbers continue after the highest one
in the results folder, and an identifier is never used twice. In a pilot, a profile whose simulation failed is run
again under a new identifier. In a search, a failed run stays failed and counts in the budget. A run that cannot be
built, for example because an applier refuses its knob value, gives a failed run, not a crash.

**A short interruption of the connection.** When a call to Euler fails while the flow checks or builds a run folder,
submits a run or copies its outputs, the flow tries it again once a minute, 10 times in all. When a copy still fails, the
flow goes on with the other runs of the batch, and tries the copy again in the same way after them. So an interruption
of some minutes makes no run fail and does not stop the flow. The first failure prints a warning with the reason. When
the connection goes silent in the middle of a call, the call ends after about 2 minutes, and counts as failed. Only the
first calls of a command, before it checks or builds a run folder, have no second try: run the command again.

**No job can be submitted.** When Euler does not answer for a longer time, or refuses every job that still waits, the
flow stops with the reason and keeps the batch. No run counts as failed for this, and a search loses nothing of its
budget. Remove the cause, or wait until Euler answers, and run the same command again: it submits the runs that wait,
under the same identifiers. If the flow runs as a job on Euler (section 3.3), send its job script again.

- As long as another job of the batch waits or runs, the flow goes on trying, without a limit. Without such a job, it
  stops after 10 tries in a row, about 10 minutes.
- The runs of the batch that have ended keep their results. The next call does not simulate them again.
- An error of the scenario copy, for example another model tag or a missing config, is in every run of the experiment. So
  no run fails for it: the flow stops at once and keeps the batch. Correct the copy, and run the same command again.
- An error that belongs to one run, such as a value that the job script refuses or an error of an applier, always makes
  this run fail, at the first try. It does not stop the flow.
- When the cause is a run setting of the experiment file, for example a wrong `code_version` or a wrong `share` in
  `resources`, do not wait for the 10 tries: stop the command with Ctrl-C, correct the setting, and add `--overwrite` to
  the command. The kept runs are then built again with the new settings, under the same identifiers. Do not wait either
  when the first warning names a variable of `scenario_dir` or `jar_path` that is not set on Euler: correct it, and run
  the same command again, without `--overwrite`.
- When the answer of `sbatch` is lost, the job may run although the flow counts the run as not submitted. So the flow
  asks Slurm for a job of the same run folder that waits or runs, at the next polls and before each submission, and it
  uses this job. If the folder has been built again since, the flow cancels the job and submits a new one.
- When Euler does not answer while the flow checks the run folders of an interrupted batch, the flow also stops after
  the 10 tries. It leaves the batch as it is, and the jobs go on. Once the flow waits for these jobs, the limit of 24
  hours holds (*A lost connection while jobs run*, below).

**A metric that failed, in a pilot.** A run also counts as failed when its simulation completed but an objective, a
constraint or a money flow is missing, for example after an error in the code of a provider. Correct the code and run
the same command again. The flow then evaluates this run again from the outputs that it kept, under the same
identifier. It submits no job, and it replaces the `metric_record.yaml` and the evaluation of this run. Check: the last
line names no failed run.

- The completed runs stay as they are. If your correction changes their values too, or if only a diagnostic metric was
  missing, compute the metrics of every run again with `zrt extract` (section 3.7).
- The flow simulates the profile again, under a new identifier, when its outputs are gone (the output folder does not
  exist or holds no file, and there is no local copy), or when the scenario or the settings of the run have changed (of
  the resources, only `cpus` counts).
- To simulate the profile again although its outputs are there, give it a `seed` in the experiment file and add
  `--overwrite` to the command.

**Outputs that cannot be read.** When the outputs of a completed run still cannot be copied or read after all these
tries, the flow stops with a message that names the run. Run the same command again: it goes on without a new run. When
the output folder of a run does not exist or holds no file, and there is no local copy, the run counts as failed.

**A new version of `zrt`.** Finish an experiment with the version of the package that started it: do not update your
branch (`git pull`) before its last run has ended. A new version can give the runs other seeds or other run files, and
the flow then submits the reference run and the open runs again. A search stops by itself in this case (see *Another
platform* below); a pilot does not.

**A lost connection while jobs run.** A command that waits for a job asks Slurm for its state once a minute. A poll that
fails is repeated. After 24 hours of failures in a row, the job is cancelled and recorded as failed. An error that does
not come from the host, such as a run file that is not valid, ends the run after 10 failures in a row.

**The lock.** Only one command runs on a results folder at a time. At its start, `zrt experiment` creates the file
`flow.lock` in the results folder. It removes the file at its end, also after an error or Ctrl-C. If the file exists,
the command stops with an error that names it. A killed process leaves the file: for example after a closed terminal,
a crash of the computer or the time limit of a Slurm job. Then check that no flow runs on this experiment
(`squeue -u $USER` on Euler, the task manager on your computer) and remove the file:

```bash
rm <results folder>/flow.lock
```

Then run the command again.

**Another platform.** A search goes on only on the platform that started it: the same operating system, the same type of
processor (`x86-64` or ARM; the model of the processor does not count), and the same library versions and code of `zrt`.
If one of them has changed, the command stops before it submits a run and names
the changes, because the later runs may differ from those of an uninterrupted search. The results stay as they are.
You have three ways to go on:

- Go back to the platform and the versions of `platforms.yaml` (its `commit` names the code).
- Start a new search: give the experiment file a new experiment id.
- Accept the change: add `--accept-platform` to the command. `platforms.yaml` then records from which evaluation on the
  new platform chose the runs.

The flow writes `pending.yaml` before it runs a batch: the run identifiers and profiles of the batch, the job
identifier of each run once it is submitted, and the evaluation of each run once it has ended. A run that ended
is never run again. There is one exception: a job whose identifier the flow does not know, because the command stopped
just after the submission, or because the answer of `sbatch` was lost. The flow then looks for the job. It uses the job
if it still waits or runs; if the job has ended, it submits the run again. After such a stop, the reference run is
always built and submitted again. When the command stops inside a batch,
the next call finishes that batch first: it evaluates the runs that ended, waits for the jobs that still run, submits
the runs that were not submitted, and appends the whole batch to `evaluations.yaml` in the order of its profiles. Then
the search goes on.

In this resume, a run counts as built only when its folder has `build_info.yaml`, which the builder writes last,
and its `run_file.yaml` has the knobs and the seed of the run. For a run without a job, the whole `run_file.yaml` must
be the present one. Any other folder is moved to `<run id>.prev-<UTC time>` beside it, and the run is built again. If
such a run already had a job, the job is cancelled and the run is submitted again. A run record counts only if it
belongs to the job of the batch. So an old folder with the same run identifier never gives its metrics to a new
profile.

The search draws its random numbers from its seed and the number of evaluations so far, so a stopped and
resumed search gives the result of an uninterrupted one with the same seed. Every checkpoint file is written to a
temporary file and renamed, so a stop during a write leaves the old file or the new one.

A pilot exits with code 1 when any of its runs failed. The last lines say how many.

### 3.3 Run a long experiment

A search takes many hours or days, and the command must run all that time. Two ways exist. Try a small experiment
first.

- **As a Slurm job on Euler** (tested on 21 Dec 2026 with a pilot of two runs). The flow runs as a job of one
  core, and it submits the runs itself. Place: your SSH session on Euler, after section 1.4. Write a job script
  such as the one below next to your experiment file. Its time covers the whole experiment, with the waits of the
  runs in the queue.

```bash
#!/bin/bash
#SBATCH --job-name=zrt-flow
#SBATCH --account=public
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=4000
#SBATCH --time=24:00:00
#SBATCH --output=flow-%j.log
module load stack/2024-06 gcc/12.2.0
module load python/3.11.6
source $HOME/zrt-venv/bin/activate
cd $HOME/zrt_code/phase_1/pipeline
python -m zrt -v experiment $HOME/<your folder>/my_experiment.yaml --host local
```

  Send it from the folder of the script with `sbatch <script name>`. Check: `squeue -u $USER` shows the flow job,
  then each run as `zrt-<run id>`; `flow-<job id>.log` names each run when it is built and submitted; the results
  folder grows. The flow job of the test took 23 minutes for two runs of 2 iterations.
  - **The public share allows 48 cores per user, for all your running jobs together**, and the flow job takes
    one of them. So, on the public share, each run asks for at most 47 cores (`cpus` in the run settings). With
    48, the first run waits forever: `squeue -u $USER -o "%i %j %T %r"` shows the reason
    `QOSMaxCpuPerUserLimit`. Runs of 47 cores run one at a time; n runs at a time need at most 47/n cores each,
    rounded down.
- **On Euler, inside `tmux`, on a login node** (tested on 1 Jan 2027 with the test game). Only for a small experiment:
  the login nodes are for light tasks, and a search is heavy for them. Place: your SSH session on Euler, after
  section 1.4. Euler has 50 login nodes, and each new login can reach another one. A `tmux` session stays on the node
  where you start it. So note the name of the node first:

```bash
hostname                                    # the name of the node, for example eu-login-09
tmux new -s zrt
```

  Then, inside the session:

```bash
module load stack/2024-06 gcc/12.2.0
module load python/3.11.6
source $HOME/zrt-venv/bin/activate
cd $HOME/zrt_code/phase_1/pipeline
zrt -v experiment $HOME/<your folder>/my_experiment.yaml --host local
```

  Leave with `Ctrl-b` then `d`. To come back, log in from your work computer to the same node, then attach:

```bash
ssh -o HostKeyAlias=euler.ethz.ch <your euler_user>@<name of the node>.euler.ethz.ch
tmux attach -t zrt
```

  All login nodes have the key of `euler.ethz.ch`; the option makes SSH compare the node with this key. Check: after
  you attach again, the command still runs, and the results folder grows. At the end, `exit` closes the session.

The results of an experiment on Euler stay in `results_store_dir` on Euler. The README of the results store says
how they enter the store.

### 3.4 The example experiment

`examples/experiment.yaml` passes `zrt validate experiment`. The pre-flight check of `zrt experiment` stops it with
`no applier for knob ...` until the owners write the appliers of its knobs (section 4). Nothing else in it fails the
check. This is expected. Its runs ask for 48 cores: in a flow that runs as a job on the public share, the check also
stops and asks for at most 47 (section 3.3).

### 3.5 Test game

The test game replaces the MATSim run by a small synthetic mode-choice model with a closed-form expected outcome
(`phase_1/spec.tex`, *Test game*). It tests the experiment flow and the search driver without Euler. All numbers are
invented. The real flow, builder, executor, metric core and search driver run. Only three parts are replaced: the
cluster by `zrt.game.host.GameHost`, the owners' appliers by `zrt.game.appliers` and the owners' providers by
`zrt.game.providers`.

- Place: `phase_1/pipeline`. Command:

```bash
zrt experiment examples/game/experiment.yaml --host game
```

- It runs the reference run and 24 runs of the search, in about a minute. The game file `game.yaml` must lie beside
  the experiment file; it is copied into a stand-in of the model folder. It is also copied to `inputs/game.yaml` of
  the results folder. If you change it and run the same experiment again, the command stops, as for the other inputs
  (section 3); `--overwrite` replaces the copy.
- Where the files go: everything under `<local_cache_dir>/game` (default `~/.cache/zrt/game`), outside every git
  repository: `runs/` (the run folders and their outputs), `model/scenario/` (the stand-in of the model clone),
  `jobs/<experiment_id>/` (the job table of the game host, one folder per experiment, so that experiments that run
  at the same time do not share job numbers), `results/experiments/game-quick/` (the results, as in section 3.1).
  The command stops if this folder is inside a git repository. It ignores `runs_root`, `scenario_dir` and
  `results_store_dir` of your settings, so it never writes into the results store. `--results-dir` still sets
  another results folder. A run again of the same command resumes (section 3.2); use another `experiment_id` for a
  new game.
- Check: the command prints `experiment game-quick done; results in ...` and a line `policies: N, in the front: M`.
  `search_result.yaml` is in the results folder, and `runs/` holds 25 run records.
- The closed form: `zrt.game.expected(load_game(path), GameRun(...))` gives the expected outcome of one run over the
  seed, for the tests.
- The true answer. To measure a search against it, run the search, compute the truth at the sample size of the
  experiment, then compare. Place: `phase_1/pipeline`. Commands, for the full search at s = 0.1, with 150 runs (about 40
  minutes) and its results in the default folder:

  ```bash
  zrt experiment examples/game/experiment_full_s01.yaml --host game
  python -m zrt.game.truth examples/game/game.yaml examples/game/knob_domains.yaml examples/game/metric_definitions.yaml --eps 25 --delta 20,0.01 --points 9 --int-step 5 --sample-size 0.1 --out ~/.cache/zrt/game/truth_s01.yaml
  python -m zrt.game.compare ~/.cache/zrt/game/results/experiments/game-full-s01/search_result.yaml ~/.cache/zrt/game/truth_s01.yaml ~/.cache/zrt/game/compare_s01
  ```

  The truth of a run at sample size s keeps ceil(s n_c) persons of each class c and divides by s, as a run does. The
  comparison reads the sample size of the search from `inputs/experiment.yaml` beside the search result; elsewhere,
  give `--experiment <file>`. It stops with an error if the epsilon, the delta, the sample size, or the names or the
  order of the objectives and constraints of the search and of the truth differ. It also stops when
  `inputs/game.yaml` or `inputs/metric_definitions.yaml` of the results folder differ from those of the true answer.
  In the metric definitions, it compares the names, providers and senses of the objectives, the names of the
  constraints and the bound. It names a copy that is not there, and does not check it. A true answer without the
  bound of the constraint must be computed again. The hypervolume ratio takes one point for each policy, the largest
  value of each objective over its true worst outcomes. Only the front policies in the true Q_ε count, and the
  denominator is the hypervolume of the points of the true P_{ε,δ}. `worst case found` is the share of the evaluated
  policies whose estimated ε-best responses show the true worst case. `missed break of the bound` counts the policies
  outside Q_ε where no estimated response shows a broken bound. The grid of these commands takes about 10 minutes.
  Check: `zrt.game.truth` prints the numbers of policies in Q, P and P_delta; `zrt.game.compare` prints the
  best-response share, `front in Q`, the hypervolume ratio, `worst case found` and `missed break of the bound`, and
  writes `report.yaml` into its output folder.
- The figure of `python -m zrt.game.compare` needs the extra `game` (it installs matplotlib). Place: Git Bash, in the
  folder `phase_1/pipeline`, with the virtual environment active. Command:
  `pip install -c constraints.txt -e ".[search,game,dev]"`.
  Check: `python -c "import matplotlib"` prints nothing.
- Two options of the command exist for the robustness tests. They work only with `--host game`; with another host
  the command stops with an error. A search that is done submits no job, so give each test a results folder of its own
  with `--results-dir`.
  - `--fail-fraction F` makes each job fail with probability F (the reference run never fails). Which runs fail is
    fixed by the search seed and the run identifier, so a resumed experiment fails the same runs. Example:
    `zrt experiment examples/game/experiment.yaml --host game --fail-fraction 0.1 --results-dir ~/.cache/zrt/game/fail10`.
    Check: `grep -l "status: failed" ~/.cache/zrt/game/fail10/runs/*/run_record.yaml` names the failed runs, and the
    search still ends.
  - `--stop-after N` makes the host raise `KeyboardInterrupt` (as Ctrl-C does) at the submission that comes after N
    jobs; the reference run counts as job 1. Example, to stop inside the first design:
    `zrt experiment examples/game/experiment.yaml --host game --stop-after 5 --results-dir ~/.cache/zrt/game/stop5`. Then
    run the command again without `--stop-after`: the experiment finishes the interrupted batch first (section 3.2) and
    ends with the search result of an experiment that was not stopped. Check:
    `evaluations.yaml` holds 24 evaluations and no run identifier appears twice.

### 3.6 The container

A container is a small Linux system with fixed programs. It runs in the same way on every computer. With the option
`--container`, `zrt experiment` runs the whole program in such a container: the flow, the metrics and the search. A
search then gives the same result, to the last digit, on every computer. **The experiments of the report run in the
container from start to end** (`phase_1/spec.tex`, *Search driver*, *Container*). Pilots, tests and trials may run
without it.

**Once: Docker and the image.** Install Docker (`phase_1/requirements.md`, section 2) and start it. Place:
`phase_1/pipeline`.

```bash
zrt container build
zrt container check
```

- The first command downloads about 340 MB of fixed packages and needs 5 to 10 minutes. The image takes 1.9 GB on the
  disk. Check: it prints `built zrt:<id>`. The identity `<id>` comes from the two files that define the image,
  `container/Dockerfile` and `container/requirements.lock`. When one of them changes, build the image again.
- The second command repeats a small search of the test game (section 3.5) and compares it with
  `container/check_result.yaml`. It needs about 3 minutes. Check: it prints that the container gives the stored result.
  If it names a difference instead, send its message to Lorenzo before you start an experiment. The message names your
  processor, the first line that differs and the runs that differ.
- A computer with an Apple processor runs the image too, by translation. It is slower there (not tested).

**Run an experiment.** Add `--container` to the command:

```bash
zrt experiment examples/game/experiment.yaml --host game --container
```

- The options, the results folder and the resume stay the same. In `search_result.yaml`, the field `platform` has the
  entry `container` with the identity of the image.
- The program in the container gets no key and needs no network; Docker switches its network off. The program outside
  makes the calls to Euler for it, with your SSH agent, as without a container.
- These folders of your computer are visible in the container: the code of `zrt`, the folders of `PYTHONPATH`,
  and the folders of the experiment file, of the knob domains, of the metric definitions and of the zones file, all
  read-only; with
  `--host local`, the root folder of the runs, read-only; the cache folder and the results folder, to write. A provider
  or an applier that reads a file of its own must find it in one of them.
- The container is there for the equal result. It is no protection against wrong or harmful code: through the program
  outside, the code inside can still run commands on the host and read files there, as without a container.
- The packages in the container are those of `container/requirements.lock`. Your providers and appliers can import
  only these. The report builder runs outside the container, with the packages of your own environment.
- The messages show the paths as the container sees them. On Windows, `/c/Users/...` is `C:\Users\...`.
- To stop, press Ctrl-C once and wait: the program in the container ends first and removes its lock.
- When the window was closed by force, the container can stay. `docker ps` lists it as `zrt-<experiment id>-<number>`;
  `docker stop <name>` ends it. Then remove the lock (section 3.2).
- A search that began outside the container does not go on inside it, and the other way round: this is another platform
  (section 3.2).

**On Euler.** Euler has no Docker. It has Apptainer, which runs the same image from one file.

1. Once, in your SSH session on Euler: ask for access with `get-access apptainer`, and answer its question with `y`.
   Euler says that the access can take up to 90 minutes; in our test it took 10. Check, in a new SSH session:
   `id | grep ID-HPC-SINGULARITY` prints a line.
2. On your work computer, with Docker started, in `phase_1/pipeline`: `zrt container build --sif <folder>`. It needs 5
   to 10 minutes and downloads the program Apptainer (158 MB) at the first use. Check: the folder has the file
   `zrt-<id>.sif`, of about 400 MB.
3. Copy the file into the folder `container` of your `local_cache_dir` on Euler (by default `~/.cache/zrt`):

   ```bash
   ssh <your euler_user>@euler.ethz.ch 'mkdir -p ~/.cache/zrt/container'
   scp <folder>/zrt-<id>.sif <your euler_user>@euler.ethz.ch:.cache/zrt/container/
   sha256sum <folder>/zrt-<id>.sif
   ssh <your euler_user>@euler.ethz.ch 'sha256sum .cache/zrt/container/zrt-<id>.sif'
   ```

   Check: the last two commands give the same number. With a file that is not complete, the container stops with
   "Something went wrong trying to read the squashfs image".
4. Once, on Euler: repeat the small search of the check in a job. Place: `phase_1/pipeline`, with your environment
   active (section 1.4).

   ```bash
   sbatch --account=public --cpus-per-task=1 --mem-per-cpu=4000 --time=00:30:00 --output=check-%j.log --wrap "zrt container check"
   ```

   It takes less than a minute after the start of the job. Check: the last line of `check-<job id>.log` says that the
   container gives the stored result.
5. For an experiment, add `--container` to the command of the job script (section 3.3). The flow job then needs
   no other change (tested on 1 Jan 2027 with a pilot of two runs). Check, for a search: `search_result.yaml` has the
   entry `container`.

**When the download of the packages fails.** On some computers, a security program replaces the certificates of the web
sites, and the build stops with `CERTIFICATE_VERIFY_FAILED`. Then download the packages with the pip of your computer, on one
line, and give the folder to the build:

```bash
python -m pip download --dest <folder> --no-deps --require-hashes --only-binary=:all: --implementation cp --python-version 3.12 --abi cp312 --abi abi3 --abi none --platform manylinux_2_28_x86_64 --platform manylinux_2_17_x86_64 --platform manylinux2014_x86_64 --platform any --extra-index-url https://download.pytorch.org/whl/cpu -r container/requirements.lock
zrt container build --wheels <folder>
```

For the file of Euler, give both options: `zrt container build --wheels <folder> --sif <folder of the file>`.

**New versions of the packages.** The first lines of `container/lock.py` give the steps. New versions make a new image,
and they can change the digits: `zrt container check --store` then replaces the stored result.

### 3.7 Compute the metrics again

After an experiment you may change a metric, for example its groups or its aggregator, or add one. `zrt extract` computes
the metrics and the money flows of every completed run again, from the outputs that the runs kept. It submits no job.

1. In the file of the metric definitions, make the change and give the key `version` a new value, for example `v2`.
2. Place: the computer that has the results folder of the experiment, in `phase_1/pipeline`. Give the same file and the same
   options `--host`, `--results-dir` and `--container` as for `zrt experiment`:

   ```bash
   zrt extract examples/experiment.yaml
   ```

   Check: it prints `experiment <id>: <N> metric records of version v2 written in <results folder>/runs`.

- The new records are `runs/<run id>/metric_record.<version>.yaml`, beside `metric_record.yaml`. The definitions are kept
  as `inputs/metric_definitions.<version>.yaml`, and the tables of the parts go into
  `runs/<run id>/diagnostics.<version>/`. Nothing else changes: `evaluations.yaml` and `search_result.yaml` keep the
  values that the search used.
- The command replaces no record. When you correct the code of a provider, give the definitions a new version too.
- Only the metric definitions may change. The command stops if another input file of the experiment differs from its copy
  in `inputs/`, or if the experiment already used the version with other definitions.
- After a stop, run the same command again: it keeps the records that it has written and computes the others.
- The command prints one line for each run that it leaves out, for example a run without outputs, and for each missing
  metric, with the reason. It then exits with code 1. A metric is missing, for example, if its provider needs a file that
  the runs did not keep (`outputs_to_keep`).
- A record with a missing metric stays as it is. When the missing file is there again, give the definitions a new version.
- With `--host euler`, the command copies the files that the new providers need from Euler, as `zrt experiment` does. It
  also tries a copy that fails again, 10 times in all (section 3.2).

## 4. Add your part without editing the core

You add a file of your own. You never edit `flow.py`, `builder/` or `metrics/`. The core finds your object by its
import path, written `package.module:Name`. A class is created without arguments. Your module must be importable:
put it in the package folder `src/zrt/...` of your own branch, or in a folder on `PYTHONPATH`. The command `zrt` does not
look in the current folder by itself: for a module there, write `PYTHONPATH=.` before the command.
**The code of the experiments of the report is in the package**, merged into `cmdp_codesign`
(`phase_1/collaboration_protocol.md`, section 6). A trial can use a folder on `PYTHONPATH`.
A file that names an import path is code: the core imports and runs it. Use only paths that you trust.

### 4.1 A knob applier (builder)

It turns one knob value into config overrides and extra files of the run folder. Its `name` is the knob it applies.
The key `robotaxi.fleetSize` below is made up: use the real key of the model.

```python
# my_appliers.py
class FleetSize:
    name = "fleet_size"

    def apply(self, value, draft, context):
        draft.set("robotaxi.fleetSize", value, source="fleet_size")   # --config:robotaxi.fleetSize <value>
        draft.add_file("fleet.txt", f"{value}\n")                      # written under <run folder>/files/
```

Use it on the command line: `zrt build RUN_FILE --applier my_appliers:FleetSize`. Or in Python:

```python
from zrt.builder import RunBuilder, default_registry
registry = default_registry()
registry.register(FleetSize())
builder = RunBuilder(settings, host, registry)
```

An applier can also pass an option to the Java runner: `draft.add_option(name, value, source)`. The name is
`drt-vehicles`, `mode-parameter:<p>` or `cost-parameter:<p>`, with `<p>` of `A-Z a-z 0-9 _ .`; a later call with the
same name replaces the earlier one. `draft.file_path(relative_path)` gives the path on the host of a file added with
`add_file`. The options are written to `<run folder>/runner_options.yaml`, and the job script adds one line
`--<name> <value>` for each. A reference run has no robotaxi: it takes no knob of the municipality or of the
operator, and the builder does not call the appliers of the settings `robotaxi_predictions`,
`predicted_wait_limit_s`, `service_type` and `rebalancing` for it. The applier of a setting has the name of the
setting and receives its value as plain data (a dictionary for `service_type` and `rebalancing`). The package checks
only the form of the settings: the meaning of their names and parameters is the applier's.

For example, the robotaxi of a run comes from its fleet file (made-up content):

```python
class FleetSize:
    name = "fleet_size"

    def apply(self, value, draft, context):
        draft.add_file("fleet.xml", f"<!-- {value} vehicles -->\n")     # your fleet file
        draft.add_option("drt-vehicles", draft.file_path("fleet.xml"), source="fleet_size")
```

The knobs `tax_rates` and `subsidy_rates` act on the money flows only: they need no applier.

An error in your applier makes its run fail, and the run record holds the message. The other runs of the batch go on.
One error is different: when a call of `context.host` loses the connection (`zrt.hosts.ConnectionLost`, or a time-out),
the flow builds the run again after a minute (section 3.2). So do not catch this error in your applier.

An applier can have a method `check(run) -> list[str]`, for a rule across knobs (for example, start points of the
robotaxi outside the service area). The builder calls it for every run that has the knob or sets the setting of the
applier's name (a setting: not in a reference run), with or without `--domains`. Each message names the knob or
setting. The builder stops and prints the messages. In Python,
`registry.add_check(check)` also adds such a function.

The pre-flight check of `zrt experiment` calls these checks too, before the first run. For a pilot, it calls them on
each profile. For a search, it calls them on a run that has only the run settings and the fixed knobs, because the
search has not chosen the other knobs yet. So a rule on a knob that the run does not have must give no message. If a
check raises an error there, the program only warns, because the check may need a knob of the search. If the error is a
fault of the check, every run of the search fails when it is built, after the reference run. Example, in the applier of
`service_type`, with a table of your own that gives the zone of each station:

```python
    def check(self, run):
        area = run.municipality.knobs.get("service_area")       # None: this run does not have the knob
        return [f"service_type: the station '{s}' lies outside the service area"
                for s in run.settings.service_type.stations if area is not None and ZONE_OF_STATION[s] not in area]
```

Check: build a run that has the knob, then read its overrides. This starts no run. Place: `phase_1/pipeline`, with the
first example above in `my_appliers.py`. Copy `examples/run_file_robotaxi.yaml` to `my_run.yaml`, and add these lines at
its end:

```yaml
operator:
  knobs:
    fleet_size: 100
```

Then:

```bash
PYTHONPATH=. zrt build my_run.yaml --applier my_appliers:FleetSize
ssh <your euler_user>@euler.ethz.ch 'cat <folder>/overrides.yaml'
```

The first command prints `built <folder>`. The second lists the key `robotaxi.fleetSize` with the value `'100'` and the
source `fleet_size`. Without `--applier`, the first command stops with `no applier for knob 'fleet_size'`.

### 4.2 A quantity provider (metrics)

It gives the elements of one quantity: a table with a column `element` (unique) and a column `value`, and optional
columns: `time` and attributes. `time` is in seconds after midnight; for a link or a stop in a time bin, it is the start
of the bin. Write the import path of the provider in the `provider` field of the metric in `metric_definitions.yaml`.
The `quantity_params` of the metric arrive as `params`.

Rules of the core for the elements:

- The provider returns the values of the simulated run, not divided by the sample size. For an extensive metric
  (`phase_1/scoping.tex`, *Scheme*) set `extensive: true`: for example a count per link and hour, or a sum of masses
  over the vehicle passages. A mean over persons, rides or vehicle passages is not extensive. The default is `false`,
  unlike for a money flow.
- An element with the value `NaN` makes the metric missing. Return no element for it, for example for a person for whom
  the run gives no value.
- `element_difference` refuses an element id that appears twice in one run. It uses only the elements that both runs
  have. So a quantity of counts lists every element, also those with the value 0.
- The order of the elements does not matter. Two equal runs write the same lines, but some files hold them in another
  order: `output_events.xml.zst`, `eqasim_drt_vehicle_movements.csv`, `eqasim_drt_vehicle_activities.csv`,
  `output_detailed_link_statistics.csv.gz` and `pt_link_volumes.csv.gz`. A sum of decimal numbers in another order can
  change its last digit, and a search would then choose other runs. If your provider adds decimal numbers of several
  lines, for example the distances of one vehicle, sort the lines first, or add the numbers with `math.fsum`.
- The `sum` of no element is 0; every other aggregator of no element gives no value.
- The definition fixes the parts of a metric, so they are the same in every run and in the reference run. A part
  without an element has the value 0 for `sum`; for another inner aggregator it is left out.
  - With `partition_key: time_bin`, the core makes the parts: every time bin of `filter.time_window`. Example: a window
    from 6:00 to 9:00 with bins of one hour has three parts, also when no vehicle drives between 6:00 and 7:00.
  - With another partition key, the core knows only the parts that hold an element. With the inner aggregator `sum` and
    without `outer_weights`, your provider returns an element with the value 0 for each empty part, and the filter must
    keep it. Example: the number of robotaxi trips by district needs an element for each district, also for a district
    without a trip. In every other case, return no element for an empty part: with `mean`, an element with the value 0
    would change the metric.
  - The provider receives `quantity_params` only, so it does not see the aggregators. If it serves metrics of both
    kinds, tell it through a key of `quantity_params`. Its method `check` (section 4.3) receives the whole definition
    of the metric, and can compare this key with the aggregator.
- With a partition key, the elements without a value of the key form one more part, with a warning. A filter on
  that column can exclude them.
- `time_bins` needs `partition_key: time_bin` and a `filter.time_window` that ends with a time bin: its length is the
  width of a bin plus a whole number of steps. The first bin starts at `start_s` of the window, not at midnight.
  The core does not know the width of the bins of the outputs: the link files, for example, are hourly. Give your
  provider a method `check` (section 4.3) that refuses a start, a width or a step that is not a multiple of it.
- A part whose weights are all 0 is left out, together with its outer weight. This holds for the inner
  aggregators that divide by the total weight: `mean`, `share_above`, `quantile`, `power_mean` and
  `kolm_pollak`. If every part is left out, the metric has no value.
- `sum`, `max` and `min` take no weights: a definition with `weights` or `outer_weights` for them is refused.
- Four aggregators need a parameter: `quantile` needs `zeta` (between 0 and 1), `share_above` needs `theta`,
  `power_mean` needs `rho`, and `kolm_pollak` needs `alpha` (not 0). Example:
  `{name: share_above, params: {theta: 1.5}}`. In `time_bins`, a definition without `step_s` has disjoint bins: the
  step is the width.
- The comparison `ratio` needs a positive value in the reference run. If it is 0 or negative, the metric has
  no value.
- If the provider or the scheme raises, or the value is not finite, the metric record lists the metric under
  `missing`, with the reason, and the other metrics are still computed.

```python
# my_metrics.py
import pandas as pd

class CarShare:
    needed_outputs = ["modestats.csv"]          # files of the run's outputs that it reads

    def elements(self, outputs, params):
        table = pd.read_csv(outputs.path("modestats.csv"), sep=";")
        return pd.DataFrame({"element": ["car"], "value": [float(table["car"].iloc[-1])]})
```

```yaml
# metric_definitions.yaml
experiment: example-pilot
version: example-1
metrics:
  - name: car_share
    provider: "my_metrics:CarShare"
    inner_aggregator: {name: sum}
    outer_aggregator: {name: sum}
    sense: minimise
    role: objective
```

The outputs a run keeps are the patterns in `outputs_to_keep` of the run settings. List your files there. The
pre-flight check stops the experiment if a needed output is not listed. A pattern is a bash glob, relative to the
output folder of the run: `*` does not cross `/`, so `*.csv` keeps `modestats.csv` but not `ITERS/it.1/x.csv`
(write `ITERS/it.*/x.csv`). A pattern that starts with `/` or holds `..` is refused. A failed copy fails the job.
A pattern that matches a folder keeps the whole folder, but the pre-flight check matches each needed file part by
part: list the needed files themselves.

A provider can also check its parameters in the metric definitions before the first run (section 4.3).

Check: `python -c "from zrt.metrics.providers import load_object; print(load_object('my_metrics:CarShare').needed_outputs)"`
prints `['modestats.csv']`. Then `zrt validate metrics metric_definitions.yaml` prints `OK`.

A diagnostic can keep its parts, one value per part: set `keep_parts: true` and a `partition_key`, and leave out
`outer_aggregator` and `outer_weights`. The table is `runs/<run id>/diagnostics/<metric>.csv`; the metric record names
it under `diagnostics`, not under `values`. It has one row per part: the key of the part (for a time bin, `start_s` and
`end_s`), its `value`, and `elements`, the number of its elements in the run. With `element_difference`, `elements`
counts the elements that both runs have. A key that is a whole number is written without decimals in every run (`1`,
not `1.0`). Example, the delay per link:

```yaml
  - {name: delay_per_link, provider: "my_metrics:Delay", partition_key: link, keep_parts: true,
     inner_aggregator: {name: sum}, sense: minimise, role: diagnostic, extensive: true, unit: vehicle-h}
```

A metric can also be a money flow of the run, without a provider: `money_flow: Pi` (the operator's profit) or
`money_flow: B` (the municipality's net budget), with `money_flows` in the same file and none of the keys of the
scheme. The bound applies after the sense. "B is at least -5 million CHF per day" is -B <= 5000000:

```yaml
  - {name: budget, money_flow: B, sense: maximise, role: constraint, bound: 5000000, unit: CHF}
```

State a constraint in the unit that suits the report, for example a share or per cent, and give its bound in the same
unit. The search does not need a special unit.

### 4.3 A money-flow provider (metrics)

It gives the amount of one money flow (`tax`, `subsidy`, `incentives`, `revenue`, `operating_cost`) in the
simulated run, before any division by the sample size. Revenue is the fares charged, with VAT.

The field `extensive` of a money flow says if the core divides the amount by the sample size. The default is
`true`. Set `extensive: false` for a lump sum, such as a fixed fee per day: it keeps its amount. The core divides
the revenue by 1 + `vat_rate` in both cases. In a flow that has a lump sum and other terms, keep `extensive: true`
and multiply the lump sum by the sample size in the provider.

The order of the lines of a file must not change the amount (section 4.2): sort the lines, or add with `math.fsum`.

In a run without a robotaxi (the reference run, or `fleet_size: 0`), the core sets the tax, the subsidy, the revenue
and the operating cost to 0, and does not call their providers. Such a run still pays the incentives for public
transport, except the reference run, whose flows are all 0.

A search needs an entry for each of the five money flows. A flow that is always 0 has the entry `null`. The
pre-flight check stops the search otherwise. A pilot counts a flow without an entry as 0, and the pre-flight check warns.

```python
# my_money.py
import pandas as pd

class FareRevenue:
    needed_outputs = ["money.csv"]

    def amount(self, outputs, run, form, params):
        return float(pd.read_csv(outputs.path("money.csv"), sep=";")["revenue"].iloc[0])
```

```yaml
# in metric_definitions.yaml, beside the keys experiment, version and metrics
money_flows:
  vat_rate: 0.081          # illustrative
  tax: null                # null: this flow is always 0 in the example
  subsidy: null
  incentives: null
  revenue: {provider: "my_money:FareRevenue", form: base_plus_distance}
  operating_cost: null
```

An amount that is not finite, or an exception of a provider, gives no money flows: the metric record gives the
reason under `missing`, with the key `money_flows`.

Check: `python -c "from zrt.metrics.providers import load_object; print(load_object('my_money:FareRevenue').needed_outputs)"`
prints `['money.csv']`. Then `zrt validate metrics metric_definitions.yaml` prints `OK`.

**A check before the runs.** A provider can have a method `check(name, definition, domains) -> list[str]`. It finds
a wrong form or a wrong parameter in the metric definitions before a run uses cluster time. A quantity provider
(section 4.2) and a money-flow provider can both have it. The arguments are:

- `name`: the name of the metric, or of the money flow (for example `revenue`);
- `definition`: the entry of the metric definitions that names the provider. A money-flow entry holds `provider`,
  `form`, `params` and `extensive`. A metric entry holds the keys of the metric, for example `quantity_params`;
- `domains`: the knob domains of the experiment. `domains.get("fare")` gives the domain of a knob, or `None`.

It returns one message for each problem, and an empty list when nothing is wrong. The program calls it once for each
entry that names the provider. `zrt experiment` calls it in its pre-flight check and stops with the messages before
the first run. `zrt validate experiment EXPERIMENT_FILE` calls it too, and starts no run. The method is optional: a
provider without it is valid. An error that the check raises is a problem too, and so is a provider that cannot be
loaded. The check gets copies, so it cannot change the experiment.

For example, `FareRevenue` accepts only the form `base_plus_distance` and needs a knob `fare` of dimension 2, as in
`examples/knob_domains.yaml`. Add this method to the class:

```python
    def check(self, name, definition, domains):
        problems = []
        if definition.form != "base_plus_distance":
            problems.append(f"the form is '{definition.form}', and only 'base_plus_distance' is known")
        fare = domains.get("fare")
        if fare is None or fare.dimension != 2:
            problems.append("the provider needs a knob 'fare' of dimension 2")
        return problems
```

Check: copy the folder `examples`, put `my_money.py` into the copy, and add the key `money_flows` above to its
`metric_definitions.yaml`. In the copy, run `PYTHONPATH=. zrt validate experiment experiment.yaml`. With
`form: base_plus_distance`, it prints
`OK: experiment.yaml is a valid experiment file`. With `form: flat`, it prints
`error: money flow 'revenue' (provider 'my_money:FareRevenue'): the form is 'flat', and only 'base_plus_distance' is known`.

### 4.4 A report builder (report)

It reads the results of the experiments of a report and writes the report. `zrt report` calls it, and so does
`zrt experiment` at its end. The report file is a YAML file. The package reads only its key `experiments`, the list
of the experiment identifiers; the other keys are yours. `results_dir` is the folder of the results folders: the
results of an experiment are in `results_dir/<experiment_id>/`. The builder is called only when every experiment of
the list has the status `done`.

```yaml
# report.yaml
experiments: [example-pilot]
```

```python
# my_report.py
from pathlib import Path

import yaml

class MyReport:
    def build(self, report_file: Path, results_dir: Path) -> Path:
        experiments = yaml.safe_load(report_file.read_text(encoding="utf-8"))["experiments"]
        out = results_dir / "report.txt"
        out.write_text("report of " + ", ".join(experiments), encoding="utf-8")
        return out
```

Use it after the experiments: `PYTHONPATH=. zrt report report.yaml --report-builder my_report:MyReport`. Or at the end of
an experiment: `PYTHONPATH=. zrt experiment EXPERIMENT_FILE --report-builder my_report:MyReport --report-file report.yaml`.
With `-v` before the command (`zrt -v report ...`), an error of the report builder comes with its traceback.

Check: `python -c "from zrt.report import load_report_builder; load_report_builder('my_report:MyReport'); print('OK')"`
prints `OK`. After `zrt report`, the file `report.txt` is in `<results_store_dir>/experiments`.

### 4.5 The tax and the subsidy of the municipality

`zrt.municipality` holds the providers of the tax `T` and of the subsidy `S` (Ilia; `phase_1/spec.tex`,
*Interfaces of the code changes*, *Money flows*). The rates are the knobs `tax_rates` and `subsidy_rates` of the
run file, which need no applier (section 4.1). The form and its parameters are in the metric definitions. All
values below are illustrative.

```yaml
# in metric_definitions.yaml
money_flows:
  vat_rate: 0.081
  tax:
    provider: "zrt.municipality.money_flows:Tax"
    form: linear
    params:
      components: [fixed, per_vehicle, per_waiting_hour, per_stop]   # one rate of tax_rates each, in this order
      private_links: ["12345"]       # links off public ground, for example a depot: waiting and stops are free
  subsidy:
    provider: "zrt.municipality.money_flows:Subsidy"
    form: per_ride
    params:
      classes:                        # one rate of subsidy_rates each, in this order
        - name: night
          time_window: {start_s: 79200, end_s: 86400}
  incentives: null                    # a search needs an entry for each of the five flows (section 4.3)
  revenue: null
  operating_cost: null
```

The tax is the sum of rate times quantity over its components:

| Component | Rate | Quantity of the run | Charges |
|---|---|---|---|
| `fixed` | CHF per day | 1 | the use of public ground |
| `per_vehicle` | CHF per vehicle and day | the knob `fleet_size`, the real fleet | the use of public ground |
| `per_waiting_hour` | CHF per vehicle-hour | the hours that vehicles wait on public ground | the use of public ground |
| `per_stop` | CHF per stop | the stops for passengers on public ground | the use of public ground |
| `per_vehicle_km` | CHF per vehicle-km | the vehicle-km, empty ones included | driving |
| `per_empty_vehicle_km` | CHF per vehicle-km | the vehicle-km without a passenger, on top of `per_vehicle_km` | driving |

- **Outputs read:** `eqasim_drt_vehicle_movements.csv` and `eqasim_drt_vehicle_activities.csv` for the tax,
  `eqasim_drt_passenger_rides.csv` for the subsidy. The model writes them when `eqasim.analysisInterval` > 0. List
  them in `outputs_to_keep`. Every robotaxi service of the run counts.
- **Sample size:** both providers return the amount of the simulated run, so both flows keep `extensive: true`,
  the default. The fixed fee and the fee per vehicle are lump sums: the provider multiplies them by the sample
  size, and the record holds them whole, as section 4.3 asks of a flow with a lump sum and other terms. Do not
  set `extensive: false` for this tax, even when it holds only the fixed fee.
- **No robotaxi:** for a run with a fleet of 0 or an empty service area, the core calls neither provider: the
  tax and the subsidy are 0, the fixed fee included.
- **Waiting and stops:** waiting is an activity of type `DrtStay` and a stop one of type `DrtBusStop`
  (`waiting_types`, `stop_types`). All waiting counts, also before the first ride of a vehicle and after its last
  one. A stop is one stop of a vehicle, which may serve several passengers. With a rate on waiting or on stops,
  an activity of a type in neither list is an error, unless `other_types` names it.
- **The day of the waiting:** a run can last longer than a day (the supplied fleet is in service for 30 hours),
  and a vehicle uses the ground for at most 24 hours of a day. So the waiting counts only between `day_start_s`
  and `day_end_s`, by default 0 and 86400. A waiting activity without a start or an end reaches to that bound.
  Stops, rides and vehicle-km count at any time of the run: they belong to the day of the persons.
- **Vehicle-km:** those of the whole run, added with `math.fsum`, as the waiting hours are: the order of the
  lines does not change an amount. A movement gives one distance, so the two rates per vehicle-km have no area. A movement that the run does not finish has no count of passengers: it pays the rate per vehicle-km, not
  the rate per empty vehicle-km.
- **Subsidy:** a class of rides may have a `time_window` on the departure (`start_s` <= departure < `end_s`; the
  departure is the time at which the person starts to wait), an `origin_polygon` and a `destination_polygon`
  (points `[x, y]` in the coordinates of the scenario; a point on an edge may fall on either side). Without
  `classes`, one rate holds for every ride. A ride in several classes gets the rate of each. Only rides that a
  vehicle picked up count. A ride that the run does not finish has no destination: it is in no class with a
  `destination_polygon`.
- **Errors:** a negative rate, a wrong number of rates, an unknown parameter, or a missing value in a column that
  the model always writes is an error of the provider. The run then has no money flows, and the metric record
  gives the reason (section 4.3).

Check before the runs: both providers have the method `check` of section 4.2. The pre-flight check of an
experiment and `zrt validate experiment` call it for the entries `tax` and `subsidy`: the form and its parameters,
`extensive`, the number of rates against the dimension of the knob, the knob `fleet_size` for the fee per
vehicle, and each provider under its own flow. A provider sees the rates only after a run, so a wrong number of
rates would otherwise cost a batch of runs.

## 5. Notes

- Tests and examples hold only made-up values. No value of the confidential model goes into this folder.
- Results and raw outputs are written outside the repository: the results to the results store clone, the raw
  outputs to `local_cache_dir`. The folders `.venv/`, `results/` and `outputs_cache/` of this folder are ignored by
  git in any case.
- A run counts as failed for the search when an objective or a constraint is missing or not finite, or when the
  metric definitions have money flows and the run has none. The metric record lists what was missing, and why.
  The models of the search use only evaluations whose values are all finite.
- With one objective, the search proposes the policies by qLogNEI (noisy expected improvement) instead of
  qLogNEHVI, which needs at least two objectives. The search result names the acquisition used.
- A rerun of an experiment does not overwrite earlier runs. It reuses the evaluations in the results folder (section
  3.2) and the completed reference run, if its scenario and settings are unchanged (section 3.1).
- A scenario variant replaces only the files that a parameter placed directly in a module names. If a variant
  holds a file that a parameter inside a parameter set names (for example the fleet file in `drt`), the build
  stops with an error: an override cannot reach a parameter inside a parameter set.
- The files of a variant have the names that the config uses. The builder stops when no file of a variant replaces a
  parameter of the config.
