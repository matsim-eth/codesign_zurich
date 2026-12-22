"""The search loop: a space-filling design, then nested Bayesian optimisation (spec.tex, Search driver)."""
from __future__ import annotations

import json
import logging
import math
from typing import Callable

import torch

from zrt.data import (Evaluation, KnobDomains, PolicyEstimate, Profile, SearchResult, SearchSettings, Strategy)

from .players import Municipality, Operator
from .setorder import front_indices, front_indices_delta
from .space import DTYPE, StrategySpace

log = logging.getLogger(__name__)

Simulator = Callable[[list[Profile]], list[Evaluation]]

_MIN_COMPLETED = 3        # evaluations needed before the models are used
_MIN_POLICIES = 3         # distinct policies needed before the policy optimisation is used
_SPARE = 2                # extra response candidates asked for, to replace repeated designs
_FILL_TRIES = 20          # draws of space-filling points to find unused designs
_SEED_BASE = 1_000_000    # the seeds of the repeated runs start here


class SearchDriver:
    """Chooses the profiles to simulate and estimates the Pareto front of policies under the eps-rule."""

    def __init__(self, domains: KnobDomains, settings: SearchSettings, simulator: Simulator,
                 objective_names: list[str], constraint_names: list[str], experiment: str, *,
                 num_restarts: int = 4, raw_samples: int = 128, n_candidates: int = 512,
                 n_draws: int = 256) -> None:
        self.domains, self.settings, self.simulator = domains, settings, simulator
        if settings.delta is not None and len(settings.delta) != len(objective_names):
            raise ValueError(f"delta has {len(settings.delta)} entries, there are {len(objective_names)} objectives")
        self.objective_names, self.constraint_names, self.experiment = objective_names, constraint_names, experiment
        self.space_m = StrategySpace(domains.for_owner("municipality"))
        self.space_o = StrategySpace(domains.for_owner("operator"))
        seed = settings.seed
        self.operator = Operator(self.space_m, self.space_o, settings.epsilon, n_candidates=n_candidates, seed=seed,
                                 num_restarts=num_restarts, raw_samples=raw_samples, n_draws=n_draws)
        self.municipality = Municipality(self.space_m, self.space_o, self.operator, len(objective_names),
                                         len(constraint_names), num_restarts=num_restarts,
                                         raw_samples=raw_samples, seed=seed,
                                         hv_approx_min_objectives=settings.hv_approx_min_objectives,
                                         hv_alpha=settings.hv_alpha)
        self.evaluations: list[Evaluation] = []
        self._ready = False
        self._round = 0
        self._note = ""
        self._keys: set[str] = set()
        self._fills = self._repeats = 0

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

    @staticmethod
    def _key(p: Profile) -> str:
        """The identity of a profile: its knob values (rounded), and its seed."""
        def canon(v):
            if isinstance(v, float):
                return round(v, 9)
            if isinstance(v, dict):
                return {k: canon(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [canon(x) for x in v]
            return v
        return json.dumps([canon(p.municipality.knobs), canon(p.operator.knobs), p.seed], sort_keys=True)

    def _take(self, candidates: list[Profile], n: int) -> list[Profile]:
        """The first `n` candidates that no evaluated profile and no earlier choice equals."""
        out: list[Profile] = []
        for p in candidates:
            if len(out) >= n:
                break
            k = self._key(p)
            if k not in self._keys:
                self._keys.add(k)
                out.append(p)
        return out

    def _fill(self, n: int, policy: torch.Tensor | None = None) -> list[Profile]:
        """Up to `n` unused space-filling profiles (at the policy `policy` if given)."""
        out: list[Profile] = []
        for _ in range(_FILL_TRIES):
            if len(out) >= n:
                break
            self._fills += 1
            m = 8 * (n - len(out)) + 8
            seed = self.settings.seed + 5000 + self._fills
            xo = self.space_o.sample(m, seed)
            xm = self.space_m.sample(m, seed + 1) if policy is None else policy.reshape(1, -1).expand(m, -1)
            out += self._take([self._profile(a, b) for a, b in zip(xm, xo)], n - len(out))
        if len(out) < n:
            log.warning("search: only %d of %d new designs found; the design space may be used up", len(out), n)
        return out

    def _profile(self, xm: torch.Tensor, xo: torch.Tensor, seed: int | None = None) -> Profile:
        return Profile(municipality=self.space_m.decode(xm), operator=self.space_o.decode(xo), seed=seed)

    def _initial_profiles(self, limit: int) -> list[Profile]:
        s = self.settings
        n_pol, n_resp = s.initial_policies, s.initial_responses
        if n_pol * n_resp > limit:
            n_pol = max(1, limit // n_resp)
        pols = self.space_m.sample(n_pol, s.seed)
        cands = [self._profile(pols[i], xo) for i in range(n_pol) for xo in self.space_o.sample(n_resp, s.seed + 1 + i)]
        out = self._take(cands, limit)
        return out + self._fill(min(limit, n_pol * n_resp) - len(out))

    def _next_profiles(self, remaining: int) -> list[Profile]:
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
        out: list[Profile] = []
        for i in range(n_pol):
            room = min(s.batch_responses, remaining - len(out))
            if room <= 0:
                break
            resp = None
            if self._ready:
                try:   # a few more than needed: the next best replace the repeated designs
                    resp = self.operator.propose(pols[i], s.batch_responses + _SPARE)
                except Exception as exc:
                    log.warning("response proposal failed (%s); using a space-filling design", exc)
            if resp is None:
                resp = self.space_o.sample(s.batch_responses + _SPARE, s.seed + 2000 + 100 * self._round + i)
            mine = self._take([self._profile(pols[i], xo) for xo in resp], room)
            mine += self._fill(room - len(mine), policy=pols[i])
            out += mine + self._fill(room - len(mine))       # the policy is used up: any other design
        return out

    def _reserve_profiles(self, n: int) -> list[Profile]:
        """`n` repeats, with new seeds, of the worst eps-best responses of the policies of the current front.

        The targets go round the policies of the front; without a front the runs are ordinary proposals.
        """
        if not self._ready:
            return self._next_profiles(n)
        res = self._result(uncertainty=False)
        lists = [[(res.policies[i].policy, r) for r in res.policies[i].worst_responses] for i in res.front]
        targets = [t for j in range(max((len(l) for l in lists), default=0)) for l in lists if j < len(l)
                   for t in [l[j]]]
        if not targets:
            return self._next_profiles(n)
        out = []
        for t in range(n):
            self._repeats += 1
            pol, resp = targets[t % len(targets)]
            out += self._take([Profile(municipality=pol, operator=resp,
                                       seed=_SEED_BASE + 1000 * self.settings.seed + self._repeats)], 1)
        return out

    # ----- main loop -----

    def run(self, prior: list[Evaluation] | None = None) -> SearchResult:
        """Run the search. `prior` holds the evaluations of an earlier call (a resume).

        They count in the budget, the completed ones feed the models and all of them are in the result. The
        initial design is skipped when the prior evaluations hold at least as many completed runs as it has points.
        The last `reserve` runs of the budget repeat, with new seeds, the worst responses of the front.
        """
        s = self.settings
        torch.manual_seed(s.seed)
        self.evaluations = list(prior or [])
        self._keys = {self._key(e.profile) for e in self.evaluations}
        self._fills = self._repeats = 0
        used = len(self.evaluations)
        main = max(0, s.budget_runs - s.reserve)           # runs of the search itself
        n_initial = min(s.initial_policies, max(1, main // s.initial_responses)) * s.initial_responses
        if self.evaluations:
            self._refit()
            log.info("search: resumed with %d evaluations (%d completed)", used, len(self._completed()))
        while used < s.budget_runs:
            if used >= main:
                profiles = self._reserve_profiles(s.budget_runs - used)
            elif not self.evaluations or len(self._completed()) < min(n_initial, main):
                profiles = self._initial_profiles(main - used)
            else:
                profiles = self._next_profiles(main - used)
            if not profiles:
                log.warning("search: no new design to evaluate; stopping at %d of %d runs", used, s.budget_runs)
                break
            self.evaluations.extend(self.simulator(profiles))
            used += len(profiles)
            log.info("search: %d of %d runs used", used, s.budget_runs)
            self._refit()
        return self._result()

    def _result(self, uncertainty: bool = True) -> SearchResult:
        s = self.settings
        policies: list[PolicyEstimate] = []
        outcome_sets: list[torch.Tensor] = []
        feasible: list[bool] = []
        if self._ready:
            seen: dict[str, Strategy] = {}
            for e in self._completed():
                seen.setdefault(json.dumps(e.profile.municipality.knobs, sort_keys=True), e.profile.municipality)
            for strategy in seen.values():
                a = self.municipality.analyse(self.space_m.encode(strategy), uncertainty=uncertainty)
                policies.append(PolicyEstimate(
                    policy=strategy,
                    best_responses=[self.space_o.decode(x) for x in a.best],
                    worst_responses=[self.space_o.decode(a.best[i]) for i in a.worst],
                    worst_outcomes=a.outcomes.tolist(),
                    outcome_std=a.std.tolist(),
                    feasible=a.feasible,
                    best_response_probability=[] if a.br_prob is None else a.br_prob.tolist(),
                ))
                outcome_sets.append(a.outcomes)
                feasible.append(a.feasible)
        ok = [i for i, f in enumerate(feasible) if f]
        ok_sets = [outcome_sets[i] for i in ok]
        front = [ok[j] for j in (front_indices(ok_sets) if s.delta is None else front_indices_delta(ok_sets, s.delta))]
        method = {"name": "nested BO, shared profit GP", "acquisition_policies": "qLogNEHVI",
                  "acquisition_responses": "qLogNEI", "epsilon": s.epsilon, "budget_runs": s.budget_runs,
                  "reserve_runs": s.reserve, "policy_rule": self.municipality.rule or "hypervolume",
                  "hypervolume_alpha": self.municipality.alpha()}
        if not policies:
            method["note"] = self._note or "no policy estimate: no model could be fitted"
        return SearchResult(
            experiment=self.experiment, epsilon=s.epsilon, delta=s.delta,
            objective_names=list(self.objective_names), constraint_names=list(self.constraint_names),
            evaluations=list(self.evaluations), policies=policies, front=front, method=method,
        )
