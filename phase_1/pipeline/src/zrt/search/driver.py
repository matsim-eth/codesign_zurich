"""The search loop: a space-filling design, then nested Bayesian optimisation (spec.tex, Search driver)."""
from __future__ import annotations

import json
import logging
import math
import random
from typing import Callable

import numpy as np
import torch

from zrt.data import (Evaluation, KnobDomains, PolicyEstimate, Profile, SearchResult, SearchSettings, Strategy)
from zrt.reproducibility import library_versions, platform_record, run_seed

from .players import Municipality, Operator
from .setorder import front_indices, front_indices_delta
from .space import DTYPE, StrategySpace

log = logging.getLogger(__name__)

Simulator = Callable[[list[Profile]], list[Evaluation]]

_MIN_COMPLETED = 3        # evaluations needed before the models are used
_MIN_POLICIES = 3         # distinct policies needed before the policy optimisation is used
_SPARE = 2                # extra response candidates asked for, to replace repeated designs
_FILL_TRIES = 20          # draws of space-filling points to find unused designs
_FIT, _PROPOSE, _ANALYSE = 0, 1, 2      # the steps of a round that draw random numbers


class SearchDriver:
    """Chooses the profiles to simulate and estimates the Pareto front of policies under the eps-rule.

    A policy with an empty service area has one strategy of the operator, a fleet of 0 vehicles, so it needs one
    run. A policy is feasible if all constraints hold together with the probability `feasibility_level`.
    """

    def __init__(self, domains: KnobDomains, settings: SearchSettings, simulator: Simulator,
                 objective_names: list[str], constraint_names: list[str], experiment: str, *,
                 num_restarts: int = 4, raw_samples: int = 128, n_candidates: int = 512,
                 n_draws: int = 256) -> None:
        torch.set_num_threads(1)      # holds also when torch was loaded before zrt
        if platform_record()["numerical_settings"].startswith("not fixed"):
            log.warning("search: the numerical libraries were loaded before zrt, so their settings are not fixed: "
                        "another computer or shell may give another search; import zrt first")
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
                                         hv_alpha=settings.hv_alpha,
                                         feasibility_level=settings.feasibility_level)
        self.evaluations: list[Evaluation] = []
        self._ready = False
        self._note = ""
        self._keys: set[str] = set()
        self._fills = 0       # space-filling draws made in the current round
        self._not_finite: set[str] = set()     # runs already reported for a value that is not finite

    # ----- bookkeeping -----

    def _completed(self) -> list[Evaluation]:
        """The completed evaluations with a profit, all objectives and constraints, all of them finite numbers."""
        k, h = len(self.objective_names), len(self.constraint_names)
        out: list[Evaluation] = []
        for e in self.evaluations:
            if not (e.status == "completed" and len(e.objectives) == k and len(e.constraints) == h
                    and e.profit is not None):
                continue
            if all(math.isfinite(v) for v in (*e.objectives, *e.constraints, e.profit)):
                out.append(e)
            elif e.run_id not in self._not_finite:
                self._not_finite.add(e.run_id)
                log.warning("search: run %s has a value that is not a finite number; it is left out of the models",
                            e.run_id)
        return out

    def _round_seed(self, step: int) -> int:
        """The seed of one step of a round: a fixed function of the settings' seed and the evaluations so far."""
        return random.Random(f"zrt-search:{self.settings.seed}:{len(self.evaluations)}:{step}").getrandbits(31)

    def _reseed(self, step: int) -> int:
        """Seed the global generators of torch, numpy and Python's own `random` for `step`; return the seed.

        Every random choice of a round is a function of the evaluations recorded so far, so that a search resumed
        from them draws what an uninterrupted search draws.
        """
        seed = self._round_seed(step)
        torch.manual_seed(seed)
        np.random.seed(seed)
        random.seed(seed)      # BoTorch draws the choices of a categorical knob with it
        return seed

    def _begin_round(self) -> None:
        """Start a round of proposals: seed the generators, rebuild the state that depends on the evaluations."""
        seed = self._reseed(_PROPOSE)
        self.operator.begin_round(seed)
        self.municipality.begin_round(seed)
        self._fills = 0
        self._keys = {self._key(e.profile) for e in self.evaluations}

    def _refit(self) -> None:
        self._reseed(_FIT)
        done = self._completed()
        self._ready = False
        self._note = ""
        if len(done) < _MIN_COMPLETED:
            self._note = (f"no model could be fitted: {len(done)} runs completed with a profit and the full "
                          f"objective and constraint vectors, all finite, and at least {_MIN_COMPLETED} are needed")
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
        """Up to `n` unused space-filling profiles (at the policy `policy` if given).

        A policy with an empty service area has at most one.
        """
        out: list[Profile] = []
        if policy is not None:
            only = self.operator.only_response(policy)
            if only is not None:
                return self._take([self._profile(policy, only)], n)
        for _ in range(_FILL_TRIES):
            if len(out) >= n:
                break
            self._fills += 1
            m = 8 * (n - len(out)) + 8
            seed = self.settings.seed + 5000 + 1009 * len(self.evaluations) + 2 * self._fills
            xo = self.space_o.sample(m, seed)
            xm = self.space_m.sample(m, seed + 1) if policy is None else policy.reshape(1, -1).expand(m, -1)
            out += self._take([self._profile(a, b) for a, b in zip(xm, xo)], n - len(out))
        if len(out) < n:
            log.warning("search: only %d of %d new designs found; the design space may be used up", len(out), n)
        return out

    def _profile(self, xm: torch.Tensor, xo: torch.Tensor, seed: int | None = None) -> Profile:
        """The profile of (xm, xo). With an empty service area, the only strategy of the operator replaces xo."""
        only = self.operator.only_response(xm)
        return Profile(municipality=self.space_m.decode(xm),
                       operator=self.space_o.decode(xo if only is None else only), seed=seed)

    def _initial_profiles(self, limit: int) -> list[Profile]:
        s = self.settings
        self._begin_round()
        n_pol, n_resp = s.initial_policies, s.initial_responses
        main = limit + len(self.evaluations)         # the runs of the search itself: the design is cut to fit them
        if n_pol * n_resp > main:
            n_pol = max(1, main // n_resp)
        pols = self.space_m.sample(n_pol, s.seed)
        cands = [self._profile(pols[i], xo) for i in range(n_pol) for xo in self.space_o.sample(n_resp, s.seed + 1 + i)]
        want = min(limit, n_pol * n_resp - len(self.evaluations))    # the points of the design not yet run
        out = self._take(cands, want)
        return out + self._fill(want - len(out))

    def _next_profiles(self, remaining: int) -> list[Profile]:
        s = self.settings
        self._begin_round()
        n_done = len(self.evaluations)
        n_pol = min(s.batch_policies, math.ceil(remaining / s.batch_responses))
        seen = self._seen_policies()
        pols = None
        if self._ready and len(seen) >= _MIN_POLICIES:
            try:
                pols = self.municipality.propose(n_pol, seen)
            except Exception as exc:
                log.warning("policy proposal failed (%s); using a space-filling design", exc)
        if pols is None:
            pols = self.space_m.sample(n_pol, s.seed + 1000 + n_done)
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
                resp = self.space_o.sample(s.batch_responses + _SPARE, s.seed + 2000 + 100 * n_done + i)
            mine = self._take([self._profile(pols[i], xo) for xo in resp], room)
            mine += self._fill(room - len(mine), policy=pols[i])
            out += mine + self._fill(room - len(mine))       # the policy is used up: any other design
        return out

    def _reserve_profiles(self, n: int, position: int = 0) -> list[Profile]:
        """`n` runs, with new seeds, at the estimated worst eps-best responses of the policies of the current front.

        Such a response is a candidate of the operator, so no earlier run need have simulated it. The targets go
        round the policies of the front; without a front the runs are ordinary proposals.
        `position` is the number of reserve runs already made: the seed of a run is a function of the settings'
        seed and of its position (`run_seed`). The seeds are far from each other, because MATSim starts the random
        numbers of iteration i from seed + i, so that close seeds would share random numbers. Other runs have no seed
        of their own: the flow gives each of them one, from the seed of the run settings and the number of the run.
        """
        self._begin_round()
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
            pol, resp = targets[(position + t) % len(targets)]
            out += self._take([Profile(municipality=pol, operator=resp,
                                       seed=run_seed(self.settings.seed, f"reserve{position + t + 1}"))], 1)
        return out

    # ----- main loop -----

    def run(self, prior: list[Evaluation] | None = None) -> SearchResult:
        """Run the search. `prior` holds the evaluations of an earlier call (a resume).

        They count in the budget, the completed ones feed the models and all of them are in the result. The
        initial design runs once, and a failed run of it is not run again. It is skipped when the prior evaluations
        hold at least as many runs as it has points; a prior with fewer runs gets the remaining design points. If too
        few runs completed to fit the models, the next batches are space-filling.
        The last `reserve` runs of the budget go, with new seeds, to the estimated worst responses of the front.
        """
        s = self.settings
        self.evaluations = list(prior or [])
        self._keys = {self._key(e.profile) for e in self.evaluations}
        self._fills = 0
        used = len(self.evaluations)
        main = max(0, s.budget_runs - s.reserve)           # runs of the search itself
        n_initial = min(s.initial_policies, max(1, main // s.initial_responses)) * s.initial_responses
        if self.evaluations:
            self._refit()
            log.info("search: resumed with %d evaluations (%d completed)", used, len(self._completed()))
        while used < s.budget_runs:
            if used >= main:
                profiles = self._reserve_profiles(s.budget_runs - used, used - main)
            elif len(self.evaluations) < min(n_initial, main):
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
        self._reseed(_ANALYSE)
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
                    feasible_probability=a.p_feasible,
                ))
                outcome_sets.append(a.outcomes)
                feasible.append(a.feasible)
        ok = [i for i, f in enumerate(feasible) if f]
        ok_sets = [outcome_sets[i] for i in ok]
        front = [ok[j] for j in (front_indices(ok_sets) if s.delta is None else front_indices_delta(ok_sets, s.delta))]
        # the rule that the next policy proposal would use: a function of the evaluations, not of the calls made
        rule = "violation" if self.constraint_names and policies and not ok else self.municipality.objective_rule
        method = {"name": "nested BO, shared profit GP", "acquisition_policies": self.municipality.acquisition,
                  "acquisition_responses": "qLogNEI", "epsilon": s.epsilon, "budget_runs": s.budget_runs,
                  "reserve_runs": s.reserve, "policy_rule": rule, "hypervolume_alpha": self.municipality.alpha(),
                  "feasibility_level": s.feasibility_level, "initial_policies": s.initial_policies,
                  "initial_responses": s.initial_responses, "batch_policies": s.batch_policies,
                  "batch_responses": s.batch_responses, "seed": s.seed,
                  "hv_approx_min_objectives": s.hv_approx_min_objectives}
        if not policies:
            method["note"] = self._note or "no policy estimate: no model could be fitted"
        return SearchResult(
            experiment=self.experiment, epsilon=s.epsilon, delta=s.delta,
            objective_names=list(self.objective_names), constraint_names=list(self.constraint_names),
            evaluations=list(self.evaluations), policies=policies, front=front, method=method,
            versions=library_versions(), platform=platform_record(),
        )
