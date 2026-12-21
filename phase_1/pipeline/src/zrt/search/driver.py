"""The search loop: a space-filling design, then nested Bayesian optimisation (spec.tex, Search driver)."""
from __future__ import annotations

import json
import logging
import math
from typing import Callable

import torch

from zrt.data import (Evaluation, KnobDomains, PolicyEstimate, Profile, SearchResult, SearchSettings, Strategy)

from .players import Municipality, Operator
from .setorder import front_indices
from .space import DTYPE, StrategySpace

log = logging.getLogger(__name__)

Simulator = Callable[[list[Profile]], list[Evaluation]]

_MIN_COMPLETED = 3        # evaluations needed before the models are used
_MIN_POLICIES = 3         # distinct policies needed before the policy optimisation is used


class SearchDriver:
    """Chooses the profiles to simulate and estimates the Pareto front of policies under the eps-rule."""

    def __init__(self, domains: KnobDomains, settings: SearchSettings, simulator: Simulator,
                 objective_names: list[str], constraint_names: list[str], experiment: str, *,
                 num_restarts: int = 4, raw_samples: int = 128, n_candidates: int = 512) -> None:
        self.domains, self.settings, self.simulator = domains, settings, simulator
        self.objective_names, self.constraint_names, self.experiment = objective_names, constraint_names, experiment
        self.space_m = StrategySpace(domains.for_owner("municipality"))
        self.space_o = StrategySpace(domains.for_owner("operator"))
        seed = settings.seed
        self.operator = Operator(self.space_m, self.space_o, settings.epsilon, n_candidates=n_candidates, seed=seed,
                                 num_restarts=num_restarts, raw_samples=raw_samples)
        self.municipality = Municipality(self.space_m, self.space_o, self.operator, len(objective_names),
                                         len(constraint_names), num_restarts=num_restarts,
                                         raw_samples=raw_samples, seed=seed)
        self.evaluations: list[Evaluation] = []
        self._ready = False
        self._round = 0
        self._note = ""

    # ----- bookkeeping -----

    def _completed(self) -> list[Evaluation]:
        k, h = len(self.objective_names), len(self.constraint_names)
        return [e for e in self.evaluations if e.status == "completed" and len(e.objectives) == k
                and len(e.constraints) == h and e.profit is not None]

    def _refit(self) -> None:
        done = self._completed()
        self._ready = False
        self._note = ""
        if len(done) < _MIN_COMPLETED:
            self._note = (f"no model could be fitted: {len(done)} runs completed with a profit and the full "
                          f"objective and constraint vectors, and at least {_MIN_COMPLETED} are needed")
            return
        X_m = torch.stack([self.space_m.encode(e.profile.municipality) for e in done])
        X_o = torch.stack([self.space_o.encode(e.profile.operator) for e in done])
        profit = torch.tensor([e.profit for e in done], dtype=DTYPE)
        F = torch.tensor([e.objectives for e in done], dtype=DTYPE)
        G = torch.tensor([e.constraints for e in done], dtype=DTYPE) if self.constraint_names else None
        try:
            self.operator.update(X_m, X_o, profit)
            self.municipality.update(X_m, X_o, F, G)
            self._ready = True
        except Exception as exc:  # a failed fit must not stop the search
            self._note = f"no model could be fitted: the fit failed ({exc})"
            log.warning("model fit failed (%s); the next batch is space-filling", exc)

    def _seen_policies(self) -> torch.Tensor:
        seen: dict[str, torch.Tensor] = {}
        for e in self._completed():
            seen.setdefault(json.dumps(e.profile.municipality.knobs, sort_keys=True),
                            self.space_m.encode(e.profile.municipality))
        return torch.stack(list(seen.values())) if seen else torch.zeros((0, self.space_m.dim), dtype=DTYPE)

    # ----- proposals -----

    def _initial_pairs(self) -> list[tuple[torch.Tensor, torch.Tensor]]:
        s = self.settings
        n_pol, n_resp = s.initial_policies, s.initial_responses
        if n_pol * n_resp > s.budget_runs:
            n_pol = max(1, s.budget_runs // n_resp)
        pols = self.space_m.sample(n_pol, s.seed)
        pairs = []
        for i in range(n_pol):
            for xo in self.space_o.sample(n_resp, s.seed + 1 + i):
                pairs.append((pols[i], xo))
        return pairs[:s.budget_runs]

    def _next_pairs(self, remaining: int) -> list[tuple[torch.Tensor, torch.Tensor]]:
        s = self.settings
        self._round += 1
        n_pol = min(s.batch_policies, math.ceil(remaining / s.batch_responses))
        seen = self._seen_policies()
        pols = None
        if self._ready and len(seen) >= _MIN_POLICIES:
            try:
                pols = self.municipality.propose(n_pol, seen)
            except Exception as exc:
                log.warning("policy proposal failed (%s); using a space-filling design", exc)
        if pols is None:
            pols = self.space_m.sample(n_pol, s.seed + 1000 + self._round)
        pairs = []
        for i in range(n_pol):
            resp = None
            if self._ready:
                try:
                    resp = self.operator.propose(pols[i], s.batch_responses)
                except Exception as exc:
                    log.warning("response proposal failed (%s); using a space-filling design", exc)
            if resp is None:
                resp = self.space_o.sample(s.batch_responses, s.seed + 2000 + 100 * self._round + i)
            for xo in resp:
                pairs.append((pols[i], xo))
        return pairs[:remaining]

    # ----- main loop -----

    def run(self, prior: list[Evaluation] | None = None) -> SearchResult:
        """Run the search. `prior` holds the evaluations of an earlier call (a resume).

        They count in the budget, the completed ones feed the models and all of them are in the result. The
        initial design is skipped when the prior evaluations hold at least as many completed runs as it has points.
        """
        s = self.settings
        torch.manual_seed(s.seed)
        self.evaluations = list(prior or [])
        used = len(self.evaluations)
        initial = self._initial_pairs()
        if self.evaluations:
            self._refit()
            log.info("search: resumed with %d evaluations (%d completed)", used, len(self._completed()))
        remaining = s.budget_runs - used
        if remaining <= 0:
            pairs = []
        elif len(self._completed()) >= len(initial) and self.evaluations:
            pairs = self._next_pairs(remaining)
        else:
            pairs = initial[:remaining]
        while pairs:
            profiles = [Profile(municipality=self.space_m.decode(xm), operator=self.space_o.decode(xo))
                        for xm, xo in pairs]
            new = self.simulator(profiles)
            self.evaluations.extend(new)
            used += len(profiles)
            log.info("search: %d of %d runs used", used, s.budget_runs)
            self._refit()
            remaining = s.budget_runs - used
            pairs = self._next_pairs(remaining) if remaining > 0 else []
        return self._result()

    def _result(self) -> SearchResult:
        s = self.settings
        policies: list[PolicyEstimate] = []
        outcome_sets: list[torch.Tensor] = []
        feasible: list[bool] = []
        if self._ready:
            seen: dict[str, Strategy] = {}
            for e in self._completed():
                seen.setdefault(json.dumps(e.profile.municipality.knobs, sort_keys=True), e.profile.municipality)
            for strategy in seen.values():
                a = self.municipality.analyse(self.space_m.encode(strategy))
                policies.append(PolicyEstimate(
                    policy=strategy,
                    best_responses=[self.space_o.decode(x) for x in a.best],
                    worst_responses=[self.space_o.decode(a.best[i]) for i in a.worst],
                    worst_outcomes=a.outcomes.tolist(),
                    outcome_std=a.std.tolist(),
                    feasible=a.feasible,
                ))
                outcome_sets.append(a.outcomes)
                feasible.append(a.feasible)
        ok = [i for i, f in enumerate(feasible) if f]
        front = [ok[j] for j in front_indices([outcome_sets[i] for i in ok])]
        method = {"name": "nested BO, shared profit GP", "acquisition_policies": "qLogNEHVI",
                  "acquisition_responses": "qLogNEI", "epsilon": s.epsilon, "budget_runs": s.budget_runs}
        if not policies:
            method["note"] = self._note or "no policy estimate: no model could be fitted"
        return SearchResult(
            experiment=self.experiment, epsilon=s.epsilon,
            objective_names=list(self.objective_names), constraint_names=list(self.constraint_names),
            evaluations=list(self.evaluations), policies=policies, front=front, method=method,
        )
