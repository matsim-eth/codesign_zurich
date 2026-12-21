# zrt: the pipeline of the Zurich robotaxi study (phase 1)

`zrt` is a Python package. It takes an experiment from its files to its result. It builds the run folders of the
simulation, submits the runs to Euler (the ETH cluster) with Slurm (its job scheduler), reads the outputs, computes
the metrics, and searches for good policies. It also gives a command line, `zrt`. The package never contains a
metric or a model value. The metric owners write small objects, and the package calls them.

Illustrative values in the examples are not decisions of the study. Run every command in this file from the folder
`phase_1/pipeline` of the repository, unless it says otherwise.

## The parts of the package

| Box | Module | What it does | Spec component (`phase_1/spec.tex`) |
|---|---|---|---|
| data | `zrt.data` | the YAML file formats as pydantic models: run file, knob domains, metric definitions, records, search result, experiment | Data objects |
| hosts | `zrt.hosts` | runs a command and moves files, on this computer (`LocalHost`) or on Euler over SSH (`SshHost`) | Using Euler |
| builder | `zrt.builder` | turns a run file into a run folder; the appliers turn knob values into inputs | Run builder |
| executor | `zrt.executor` | writes the Slurm job script, submits it, follows it, writes the run record; runs many jobs at once | Run executor |
| metrics | `zrt.metrics` | calls the providers of the metric owners and applies the scheme of `scoping.tex` | Metric extraction |
| search | `zrt.search` | the nested Bayesian search with BoTorch | Search driver |
| flow | `zrt.flow`, `zrt.report` | drives one experiment: reference run, runs, metrics, search; calls the report builder | Experiment register, Report builder (the hook only) |
| command line | `zrt.cli` | the command `zrt` | none (a tool of the pipeline) |

## 1. Set up

### On a work computer (Git Bash)

Needs Python 3.10 or newer. Run in Git Bash, in the folder `phase_1/pipeline`:

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -e ".[search,dev]"
```

On macOS or Linux, use `source .venv/bin/activate` as the second line.
Check: `zrt --help` prints the list of commands.

The search needs PyTorch and BoTorch (the extra `search`). Without them, everything else works; only the search
experiments need them.

Next, make your personal settings, once, from the repository folder (`city_of_zurich`). Then fill in the keys
(`phase_1/requirements.md`, sections 2 to 4):

```bash
cp phase_1/settings.template.yaml phase_1/settings.local.yaml
```

Check, from `phase_1/pipeline`: `zrt settings` lists every key as `set` or `not set`. It never prints the values of
your user name, your paths or your SSH socket.

### On Euler

Run in your own SSH session on Euler. The two `module load` commands are separate lines on purpose: a pipe or a
combined line can lose the loaded modules (`phase_1/requirements.md`, *If a step fails*).

```bash
module load stack/2024-06 gcc/12.2.0
module load python/3.11.6
cd $HOME/codesign_zurich/phase_1/pipeline
python -m venv $HOME/zrt-venv
source $HOME/zrt-venv/bin/activate
pip install -e ".[search,dev]"
```

Check: `zrt --help` prints the list of commands. In every later login, run the two `module load` lines and the
`source` line again.

## 2. Run the tests

The tests use a fake host and fake outputs. They need no Euler and no network. Run, in `phase_1/pipeline`:

```bash
python -m pytest -q
```

Check: the last line says `passed`, with no failure. One file only: `python -m pytest -q tests/test_flow.py`.
The search tests need PyTorch and BoTorch; without them, they are skipped.

## 3. The commands

Every command reads your personal settings. Give another file with `--settings FILE` before the command name.
The option `--host` is `euler` (default) or `local`. Add `-v` before the command name to see progress messages.
A command that fails prints `error: ...` and exits with code 1.

| Command | What it does | Example |
|---|---|---|
| `zrt settings` | shows which personal settings are set | `zrt settings` |
| `zrt validate KIND FILE` | checks a file; KIND is `run`, `domains`, `metrics` or `experiment` | `zrt validate experiment examples/experiment.yaml` |
| `zrt build RUN_FILE` | builds the run folder on the host; `--domains FILE` checks the knob values; `--overwrite` replaces an old folder | `zrt build examples/run_file_robotaxi.yaml --domains examples/knob_domains.yaml` |
| `zrt submit RUN_FOLDER` | submits the job of a built folder; `--wait` waits and writes the run record | `zrt submit --wait '$HOME/zrt_runs/example-pilot/example-r0001'` |
| `zrt run RUN_FILE` | builds, submits and waits | `zrt run examples/run_file_robotaxi.yaml` |
| `zrt experiment EXPERIMENT_FILE` | runs the reference run, then the profiles (a pilot) or the search; writes the results next to the experiment file | `zrt experiment examples/experiment.yaml` |

Check for `zrt validate`: it prints `OK: <file> is a valid <kind> file`. For `build`: it prints `built <folder>`.
For `run` and `submit --wait`: it prints `run <id>: completed`. The results of an experiment are in
`results/<experiment_id>/`: `run_records/`, `metric_records/` and, for a search, `search_result.yaml`.

`zrt build`, `zrt run` and `zrt experiment` also take `--applier PACKAGE.MODULE:NAME`, once for each knob applier
(section 4). `zrt experiment` takes `--report-builder PACKAGE.MODULE:NAME` and `--report-file FILE`.

A pilot runs the profiles listed in its file. A search experiment has a `search:` block (epsilon, budget of runs)
and no profiles. The reference run is run once; its record in `results/<experiment_id>/run_records/` is reused in
the next call.

## 4. Add your part without editing the core

You add a file of your own. You never edit `flow.py`, `builder/` or `metrics/`. The core finds your object by its
import path, written `package.module:Name`. A class is created without arguments. Your module must be importable:
put it in the package folder `src/zrt/...` of your own branch, or anywhere on `PYTHONPATH`.

### A knob applier (builder)

It turns one knob value into config overrides and extra files of the run folder. Its `name` is the knob it applies.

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

A check across knobs (for example, the operator stays inside the service area) is a function
`check(run) -> list[str]`, added with `registry.add_check(check)`. Each message names the knob.

### A quantity provider (metrics)

It gives the elements of one quantity: a table with a column `element` (unique) and a column `value`, and
optional columns `time` and attributes. Write its import path in the `provider` field of the metric in
`metric_definitions.yaml`. `quantity_params` of the metric arrive as `params`.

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
# in metric_definitions.yaml
metrics:
  - name: car_share
    provider: "my_metrics:CarShare"
    inner_aggregator: {name: sum}
    outer_aggregator: {name: sum}
    sense: minimise
    role: objective
```

The outputs a run keeps are the patterns in `outputs_to_keep` of the run settings: list your files there.

### A money-flow provider (metrics)

It gives the amount of one money flow (`tax`, `subsidy`, `incentives`, `revenue`, `operating_cost`) in the
simulated run, before the division by the sample size. Revenue is the fares charged, with VAT.

```python
# my_money.py
import pandas as pd

class FareRevenue:
    needed_outputs = ["money.csv"]

    def amount(self, outputs, run, form, params):
        return float(pd.read_csv(outputs.path("money.csv"), sep=";")["revenue"].iloc[0])
```

```yaml
# in metric_definitions.yaml
money_flows:
  vat_rate: 0.081          # illustrative
  revenue: {provider: "my_money:FareRevenue"}
```

### A report builder (report)

It reads the results folder of an experiment and writes the report. The flow only calls it.

```python
# my_report.py
from pathlib import Path

class MyReport:
    def build(self, report_file: Path, results_dir: Path) -> Path:
        out = results_dir / "report.txt"
        out.write_text("report built from " + str(report_file))
        return out
```

Use it: `zrt experiment EXPERIMENT_FILE --report-builder my_report:MyReport --report-file report.yaml`.

## 5. Notes

- Tests and examples hold only made-up values. No value of the confidential model goes into this folder.
- On a host other than this computer, the flow copies the outputs of each run into
  `results/<experiment_id>/outputs_cache/<run id>/` with `scp` before it extracts the metrics.
- A run whose metrics are missing counts as failed for the search. The metric record lists what was missing.
- A rerun of an experiment builds its run folders again with `overwrite`, under the same run identifiers.
