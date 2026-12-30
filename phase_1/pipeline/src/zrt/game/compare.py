"""The acceptance measures of the test game: a search result against the true answer (spec.tex, Test game).

The measures are those of the acceptance criteria. The true values of an estimated policy are computed exactly at its
knob values; the operator's side is the grid that the truth was computed on, so a true best profit is the best on
that grid. Objectives are in minimised form, as in the search result. The truth is the one of the game at the sample
size of the search: a result and a truth with another epsilon, delta, sample size, or other names of the objectives
and constraints are refused. So are another game file or other metrics in `inputs/` beside the search result.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from zrt.data import Experiment, KnobDomains, MetricDefinitions, SearchResult, load_yaml

from .truth import (Game, Mapping, Truth, analyse_policy, evaluate, operator_grid_from_truth, operators_from_knobs,
                    policy_from_knobs, reference_values)

DELTA_PI_SHARE = 0.01


def hypervolume(points: Any, ref: Any) -> float:
    """Hypervolume of the region that the points dominate up to `ref`; all objectives minimised.

    Points that do not lie strictly below `ref` in every coordinate add nothing.
    """
    import torch
    from botorch.utils.multi_objective.hypervolume import Hypervolume
    from botorch.utils.multi_objective.pareto import is_non_dominated

    p = np.asarray(points, dtype=float).reshape(-1, len(ref))
    r = np.asarray(ref, dtype=float)
    p = p[(p < r[None, :]).all(axis=1)]
    if len(p) == 0:
        return 0.0
    y = -torch.tensor(p, dtype=torch.double)             # BoTorch maximises
    y = y[is_non_dominated(y)]
    return float(Hypervolume(ref_point=-torch.tensor(r, dtype=torch.double)).compute(y))


def _union(sets: list[Any], k: int) -> np.ndarray:
    return np.concatenate([np.asarray(s, dtype=float).reshape(-1, k) for s in sets], axis=0) if sets \
        else np.zeros((0, k))


def _same(a: Any, b: Any) -> bool:
    """Equal numbers, or equal lists of numbers, up to rounding; None equals only None."""
    if a is None or b is None:
        return a is None and b is None
    a, b = np.atleast_1d(a), np.atleast_1d(b)
    return len(a) == len(b) and all(math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12) for x, y in zip(a, b))


def _check_same_game(result: SearchResult, truth: Truth, sample_size: float) -> None:
    """Refuse a search result and a truth that answer different questions."""
    inp = truth.inputs
    for key, what in (("sample_size", "sample size"), ("constraint_bound", "bound of the constraint")):
        if key not in inp:
            raise ValueError(f"the truth records no {what}: compute it again with python -m zrt.game.truth")
    for name, mine, true in (("epsilon", result.epsilon, inp["epsilon"]), ("delta", result.delta, inp["deltas"]),
                             ("sample size", sample_size, inp["sample_size"])):
        if not _same(mine, true):
            raise ValueError(f"the {name} of the search result is {mine}, that of the truth is {true}")
    defs = MetricDefinitions.model_validate(inp["metric_definitions"])
    for name, mine, true in (("objectives", result.objective_names, truth.objective_names),
                             ("constraints", result.constraint_names, [m.name for m in defs.constraints()])):
        if list(mine) != list(true):                          # the order counts: it is that of the values
            raise ValueError(f"the {name} of the search result are {mine}, those of the truth are {true}")


def _metrics_asked(defs: MetricDefinitions) -> dict[str, list[str]]:
    """What the metric definitions ask of the true answer, apart from the bound."""
    return {"objectives": [m.name for m in defs.objectives()],
            "objective providers": [m.provider for m in defs.objectives()],
            "objective senses": [m.sense for m in defs.objectives()],
            "constraints": [m.name for m in defs.constraints()]}


def _check_copies(folder: Path | None, truth: Truth) -> list[str]:
    """Refuse a truth of another game file or other metrics than the search; return the copies that are not there.

    `folder` is `inputs/` of the results folder, where the flow keeps the input files of the search.
    """
    inp, missing = truth.inputs, []
    game = folder / "game.yaml" if folder is not None else None
    if game is None or not game.is_file():
        missing.append("game.yaml")
    else:
        mine = yaml.safe_load(game.read_text(encoding="utf-8"))
        if mine != inp["game"]:
            keys = [k for k in {**mine, **inp["game"]} if mine.get(k) != inp["game"].get(k)]
            raise ValueError(f"the game file of the search, {game}, differs from that of the truth in: "
                             f"{', '.join(keys)}; compute the truth again from this file")
    path = folder / "metric_definitions.yaml" if folder is not None else None
    if path is None or not path.is_file():
        missing.append("metric_definitions.yaml")
    else:
        defs = load_yaml(path, MetricDefinitions)
        bound = Mapping.from_definitions(defs).constraint_bound    # also refuses an unknown provider
        true = _metrics_asked(MetricDefinitions.model_validate(inp["metric_definitions"]))
        pairs = [(k, v, true[k]) for k, v in _metrics_asked(defs).items()]
        for name, mine, theirs in [*pairs, ("bound of the constraint", bound, inp["constraint_bound"])]:
            if not (_same(mine, theirs) if name.startswith("bound") else mine == theirs):
                raise ValueError(f"the {name} in {path}: {mine}, in the truth: {theirs}; "
                                 f"compute the truth again from this file")
    return missing


def compare(result: SearchResult, truth: Truth, sample_size: float, inputs_dir: Path | None = None) -> dict:
    """The three acceptance measures and the data behind them.

    `sample_size` is the one of the runs of the search (`run_settings.sample_size`): the search result does not
    record it. `inputs_dir` is the folder `inputs/` beside the search result; without it the game file and the bound
    are not checked.
    """
    _check_same_game(result, truth, sample_size)
    unchecked = _check_copies(inputs_dir, truth)
    inp = truth.inputs
    game = Game.from_dict(inp["game"], inp["sample_size"])
    domains = KnobDomains.model_validate(inp["domains"])
    defs = MetricDefinitions.model_validate(inp["metric_definitions"])
    mapping = Mapping.from_definitions(defs)
    ref = reference_values(game)
    eps, k = float(result.epsilon), len(truth.objective_names)
    delta_pi = DELTA_PI_SHARE * truth.profit_range
    grid_ops, _ = operator_grid_from_truth(truth)

    # 1. the estimated eps-best responses
    ok_policies, details = 0, []
    for est in result.policies:
        pol = policy_from_knobs(est.policy.knobs, domains, game)
        best = float(evaluate(game, pol, grid_ops).profit.max())
        if est.best_responses:
            ops = operators_from_knobs([b.knobs for b in est.best_responses], domains, game)
            gaps = best - evaluate(game, pol, ops).profit
            worst_gap = float(gaps.max())
        else:
            worst_gap = float("inf")
        ok = worst_gap <= eps + delta_pi
        ok_policies += ok
        details.append({"policy": est.policy.knobs, "worst_profit_gap": worst_gap, "within": bool(ok)})
    share = ok_policies / len(result.policies) if result.policies else float("nan")

    # 2. the estimated front lies in the true Q_eps; 3. its true worst outcomes
    front_sets, in_q, front_info = [], [], []
    for i in result.front:
        est = result.policies[i]
        pol = policy_from_knobs(est.policy.knobs, domains, game)
        a = analyse_policy(game, mapping, ref, pol, grid_ops, eps)
        front_sets.append(a.outcomes)
        in_q.append(a.feasible)
        front_info.append({"policy": est.policy.knobs, "in_true_Q": a.feasible})
    q_sets = [np.array(p["outcomes"]) for p in truth.policies if p["feasible"]]
    p_sets = [np.array(p["outcomes"]) for p in truth.policies if p["in_P"]]
    pd_sets = [np.array(p["outcomes"]) for p in truth.policies if p["in_P_delta"]]
    nadir = _union(q_sets, k).max(axis=0) if q_sets else np.full(k, np.nan)
    # only the front policies that are in the true Q_eps count: an infeasible policy adds nothing
    hv_est = hypervolume(_union([s for s, ok in zip(front_sets, in_q) if ok], k), nadir) if q_sets else float("nan")
    hv_true = hypervolume(_union(p_sets, k), nadir) if q_sets else float("nan")
    hv_true_delta = hypervolume(_union(pd_sets, k), nadir) if q_sets else float("nan")
    ratio = hv_est / hv_true_delta if hv_true_delta > 0 else float("nan")
    return {
        "epsilon": eps, "delta": result.delta, "sample_size": sample_size, "delta_Pi": delta_pi,
        "profit_range": truth.profit_range, "unchecked_inputs": unchecked,
        "best_response_share": share, "best_response_pass": bool(share >= 0.9),
        "n_policies": len(result.policies), "n_policies_within": int(ok_policies),
        "front_size": len(result.front),
        "front_in_true_Q": bool(in_q) and all(in_q),
        "hypervolume_reference_point": [float(x) for x in nadir],
        "hypervolume_estimated_front": hv_est, "hypervolume_true_P": hv_true,
        "hypervolume_true_P_delta": hv_true_delta, "hypervolume_ratio": ratio,
        "hypervolume_pass": bool(ratio >= 0.9),
        "true_sizes": {"Q": len(q_sets), "P": len(p_sets), "P_delta": len(pd_sets)},
        "policies": details, "front": front_info,
        "_sets": {"Q": q_sets, "P": p_sets, "est": front_sets},   # for the figure; dropped before writing
    }


def plot_fronts(report: dict, truth: Truth, path: str | Path) -> bool:
    """Figure of the true and the estimated front in the plane of the first two objectives; False without matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    k = len(truth.objective_names)
    if k < 2:
        return False
    names = [n + (" (negated)" if s < 0 else "") for n, s in zip(truth.objective_names, truth.objective_sign)]
    fig, ax = plt.subplots(figsize=(6.5, 5))
    for label, key, style in (("worst outcomes of all feasible policies", "Q", dict(c="0.75", s=14)),
                              ("true $P_\\varepsilon$", "P", dict(c="tab:blue", s=26)),
                              ("estimated front (true worst outcomes)", "est",
                               dict(c="tab:red", s=40, marker="x"))):
        pts = _union(report["_sets"][key], k)
        if len(pts):
            ax.scatter(pts[:, 0], pts[:, 1], label=label, **style)
    ax.set_xlabel(names[0] + " (minimised)")
    ax.set_ylabel(names[1] + " (minimised)")
    ax.legend(fontsize=8)
    ax.set_title(f"Fronts of the test game, hypervolume ratio {report['hypervolume_ratio']:.3f}")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m zrt.game.compare",
                                 description="Acceptance measures of a search result against the true answer.")
    ap.add_argument("search_result")
    ap.add_argument("truth_file")
    ap.add_argument("out_folder")
    ap.add_argument("--experiment", help="the experiment file of the search, for its sample size "
                                         "(default: inputs/experiment.yaml beside the search result)")
    a = ap.parse_args(argv)
    result = load_yaml(a.search_result, SearchResult)
    truth = Truth.load(a.truth_file)
    inputs_dir = Path(a.search_result).parent / "inputs"
    experiment = Path(a.experiment) if a.experiment else inputs_dir / "experiment.yaml"
    if not experiment.is_file():
        raise ValueError(f"the sample size of the search is unknown: {experiment} does not exist; "
                         "give the experiment file with --experiment")
    report = compare(result, truth, load_yaml(experiment, Experiment).run_settings.sample_size, inputs_dir)
    out = Path(a.out_folder)
    out.mkdir(parents=True, exist_ok=True)
    drawn = plot_fronts(report, truth, out / "fronts.png")
    report.pop("_sets")
    report["figure"] = "fronts.png" if drawn else "not written: matplotlib is not installed"
    with (out / "report.yaml").open("w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(report, f, sort_keys=False)
    if report["unchecked_inputs"]:
        print(f"not checked against the truth, no copy in {inputs_dir}: {', '.join(report['unchecked_inputs'])}")
    print(f"best-response share {report['best_response_share']:.3f}, front in Q: {report['front_in_true_Q']}, "
          f"hypervolume ratio {report['hypervolume_ratio']:.3f}; written to {out / 'report.yaml'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
