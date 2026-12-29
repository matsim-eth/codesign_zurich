"""The two players of the search. Each one proposes points and improves a strategy along a direction."""
from __future__ import annotations

import logging
import math
from abc import ABC, abstractmethod
from dataclasses import dataclass

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.acquisition.monte_carlo import qSimpleRegret
from botorch.acquisition.multi_objective.logei import qLogNoisyExpectedHypervolumeImprovement
from botorch.acquisition.multi_objective.objective import IdentityMCMultiOutputObjective
from botorch.acquisition.multi_objective.utils import get_default_partitioning_alpha
from botorch.acquisition.objective import GenericMCObjective
from botorch.optim import optimize_acqf
from botorch.sampling.normal import SobolQMCNormalSampler
from botorch.utils.transforms import t_batch_mode_transform

from zrt.data import Profile, Strategy

from .models import fit_gp, fit_model_list
from .optimise import maximise
from .setorder import set_lt, worst_indices
from .space import DTYPE, StrategySpace

log = logging.getLogger(__name__)

_MC_SAMPLES = 64


def _sampler(seed: int, n: int = _MC_SAMPLES) -> SobolQMCNormalSampler:
    return SobolQMCNormalSampler(sample_shape=torch.Size([n]), seed=seed)


class Player(ABC):
    """A decision-maker with a strategy space."""

    name: str
    space: StrategySpace

    @abstractmethod
    def improve(self, profile: Profile, direction: torch.Tensor, *, t_max: float = 1.0) -> Strategy | None:
        """A better strategy along `direction` of the player's own space, or None."""


class _Segment(AcquisitionFunction):
    """The posterior mean of the profit at x_O + t d, for t in [0, t_max] (the point is clamped to [0, 1])."""

    def __init__(self, model, x_m: torch.Tensor, x_o: torch.Tensor, d: torch.Tensor) -> None:
        super().__init__(model=model)
        self.register_buffer("x_m", x_m.reshape(1, -1))
        self.register_buffer("x_o", x_o.reshape(1, -1))
        self.register_buffer("d", d.reshape(1, -1))

    @t_batch_mode_transform(expected_q=1)
    def forward(self, X: torch.Tensor) -> torch.Tensor:
        t = X[:, 0, :]                                        # (b, 1)
        pts = (self.x_o + t * self.d).clamp(0.0, 1.0)         # (b, dim_o)
        full = torch.cat([self.x_m.expand(pts.shape[0], -1), pts], dim=-1).unsqueeze(1)   # (b, 1, D)
        return self.model.posterior(full).mean.reshape(-1)


class Operator(Player):
    """The robotaxi operator: one shared GP of the profit over (x_M, x_O)."""

    name = "operator"

    def __init__(self, space_m: StrategySpace, space_o: StrategySpace, epsilon: float, *,
                 n_candidates: int = 512, seed: int = 0, num_restarts: int = 4, raw_samples: int = 128,
                 n_draws: int = 256) -> None:
        self.space_m, self.space_o, self.space = space_m, space_o, space_o
        self.epsilon = epsilon
        self.n_draws = n_draws
        self.n_candidates, self.seed = n_candidates, seed
        self.num_restarts, self.raw_samples = num_restarts, raw_samples
        self.model = None
        self._X_o: torch.Tensor | None = None
        self._round_seed = seed
        self._calls = 0

    def begin_round(self, seed: int) -> None:
        """Start a round of proposals: the samplers of its calls are seeded from `seed` and the call index."""
        self._round_seed, self._calls = seed, 0

    def update(self, X_m: torch.Tensor, X_o: torch.Tensor, profit: torch.Tensor) -> None:
        """Fit the shared GP of the profit on [x_M, x_O]."""
        X_m, X_o = X_m.to(DTYPE), X_o.to(DTYPE)
        self.model = fit_gp(torch.cat([X_m, X_o], dim=-1), profit)
        self._X_o = X_o

    def _need_model(self):
        if self.model is None:
            raise RuntimeError("the profit model is not fitted: call update() first")
        return self.model

    def _candidates(self) -> torch.Tensor:
        if self.space_o.dim == 0:
            return torch.zeros((1, 0), dtype=DTYPE)
        cand = self.space_o.sample(self.n_candidates, self.seed)
        if self._X_o is not None:
            cand = torch.cat([cand, torch.unique(self._X_o, dim=0)])
        return torch.unique(self.space_o.snap(cand), dim=0)      # valid designs, each once

    def best_responses(self, x_m: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """The estimated BR_eps(x_m): candidate points, the posterior mean of the profit and its std there."""
        model = self._need_model()
        cand = self._candidates()
        x_m = x_m.to(DTYPE).reshape(1, -1)
        inputs = torch.cat([x_m.expand(len(cand), -1), cand], dim=-1)
        with torch.no_grad():
            post = model.posterior(inputs)
            mu = post.mean.reshape(-1)
            std = post.variance.clamp_min(0.0).sqrt().reshape(-1)
        keep = mu >= mu.max() - self.epsilon
        return cand[keep], mu[keep], std[keep]

    def best_response_probabilities(self, x_m: torch.Tensor) -> torch.Tensor:
        """For each point returned by `best_responses`, the probability that it is an eps-best response.

        The share of joint posterior draws of the profit over all the candidates in which its profit is within
        epsilon of the best profit of the draw.
        """
        model = self._need_model()
        cand = self._candidates()
        x_m = x_m.to(DTYPE).reshape(1, -1)
        inputs = torch.cat([x_m.expand(len(cand), -1), cand], dim=-1)
        with torch.no_grad():
            post = model.posterior(inputs)
            mu = post.mean.reshape(-1)
            draws = _sampler(self.seed + 7919, self.n_draws)(post).reshape(self.n_draws, len(cand))
        within = (draws >= draws.max(dim=1, keepdim=True).values - self.epsilon).to(DTYPE).mean(dim=0)
        return within[mu >= mu.max() - self.epsilon]

    def propose(self, x_m: torch.Tensor, q: int) -> torch.Tensor:
        """q points x_O for the policy x_m, by qLogNEI on the profit GP with x_M fixed; shape (q, dim_o)."""
        model = self._need_model()
        dim_m, dim_o = self.space_m.dim, self.space_o.dim
        if dim_o == 0:
            return torch.zeros((q, 0), dtype=DTYPE)
        x_m = x_m.to(DTYPE).reshape(1, -1)
        assert self._X_o is not None
        known = torch.unique(self._X_o, dim=0)
        baseline = torch.cat([x_m.expand(len(known), -1), known], dim=-1)
        self._calls += 1
        acq = qLogNoisyExpectedImprovement(model, X_baseline=baseline, sampler=_sampler(self._round_seed + self._calls))
        fixed = {i: float(x_m[0, i]) for i in range(dim_m)}
        cand = maximise(acq, dim_m + dim_o, [(dim_m, self.space_o)], q=q, num_restarts=self.num_restarts,
                        raw_samples=self.raw_samples, fixed=fixed)
        return cand[:, dim_m:]

    def improve(self, profile: Profile, direction: torch.Tensor, *, t_max: float = 1.0) -> Strategy | None:
        """The best point of the segment x_O + t d, t in [0, t_max], by the posterior mean of the profit."""
        model = self._need_model()
        if self.space_o.dim == 0:
            return None
        x_m = self.space_m.encode(profile.municipality)
        x_o = self.space_o.encode(profile.operator)
        d = direction.to(DTYPE).reshape(-1)
        if d.numel() != self.space_o.dim:
            raise ValueError(f"the direction has {d.numel()} entries, expected {self.space_o.dim}")
        seg = _Segment(model, x_m, x_o, d)
        bounds = torch.tensor([[0.0], [float(t_max)]], dtype=DTYPE)
        t_best, _ = optimize_acqf(seg, bounds=bounds, q=1, num_restarts=self.num_restarts,
                                  raw_samples=self.raw_samples)
        with torch.no_grad():
            mu0 = float(seg(torch.zeros(1, 1, 1, dtype=DTYPE)))
            mu1 = float(seg(t_best.reshape(1, 1, 1).to(DTYPE)))
        if mu1 <= mu0 + 1e-6 * (1.0 + abs(mu0)):
            return None
        x_new = self.space_o.snap((x_o + float(t_best.reshape(-1)[0]) * d).clamp(0.0, 1.0))
        return self.space_o.decode(x_new)


@dataclass
class Analysis:
    """The estimate at one policy: BR_eps points, the indices of W_eps in them, outcomes and feasibility."""

    best: torch.Tensor           # (n_br, dim_o)
    worst: list[int]             # indices into `best`: the points of W_eps
    outcomes: torch.Tensor       # (n_w, k): O_eps
    std: torch.Tensor            # (n_w, k)
    feasible: bool
    g_worst: torch.Tensor | None = None   # (h,): the largest G mean over the estimated BR_eps, per constraint
    br_prob: torch.Tensor | None = None   # (n_br,): P(the point is an eps-best response); with uncertainty only


class Municipality(Player):
    """The municipality: GPs of the objectives F (and constraints G) over (x_M, x_O)."""

    name = "municipality"

    def __init__(self, space_m: StrategySpace, space_o: StrategySpace, operator: Operator, n_objectives: int,
                 n_constraints: int, *, num_restarts: int = 4, raw_samples: int = 128, seed: int = 0,
                 hv_approx_min_objectives: int = 4, hv_alpha: float | None = None) -> None:
        self.space_m, self.space_o, self.space = space_m, space_o, space_m
        self.hv_approx_min_objectives, self.hv_alpha = hv_approx_min_objectives, hv_alpha
        self.rule = ""     # the rule of the last call of `propose`: "violation" or `objective_rule`
        self.operator = operator
        self.k, self.h = n_objectives, n_constraints
        self.num_restarts, self.raw_samples, self.seed = num_restarts, raw_samples, seed
        self.model = None
        self._round_seed = seed
        self._calls = 0

    def begin_round(self, seed: int) -> None:
        """Start a round of proposals: the samplers of its calls are seeded from `seed` and the call index."""
        self._round_seed, self._calls = seed, 0

    def update(self, X_m: torch.Tensor, X_o: torch.Tensor, F: torch.Tensor, G: torch.Tensor | None) -> None:
        """Fit a ModelListGP of F (and G) on [x_M, x_O]."""
        X = torch.cat([X_m.to(DTYPE), X_o.to(DTYPE)], dim=-1)
        Y = F.to(DTYPE).reshape(len(X), -1)
        if G is not None and self.h > 0:
            Y = torch.cat([Y, G.to(DTYPE).reshape(len(X), -1)], dim=-1)
        self.model = fit_model_list(X, Y)

    def analyse(self, x_m: torch.Tensor, uncertainty: bool = False) -> Analysis:
        """The estimated BR_eps, W_eps, O_eps and feasibility at the policy x_m.

        With `uncertainty`, also the probability that each point of BR_eps is an eps-best response.
        """
        if self.model is None:
            raise RuntimeError("the outcome model is not fitted: call update() first")
        br, _, _ = self.operator.best_responses(x_m)
        x_m = x_m.to(DTYPE).reshape(1, -1)
        inputs = torch.cat([x_m.expand(len(br), -1), br], dim=-1)
        with torch.no_grad():
            post = self.model.posterior(inputs)
            mean = post.mean
            std = post.variance.clamp_min(0.0).sqrt()
        f_mean, f_std = mean[:, :self.k], std[:, :self.k]
        w = worst_indices(f_mean)
        g_worst = mean[:, self.k:].max(dim=0).values if self.h > 0 else None
        feasible = True if g_worst is None else bool((g_worst <= 0.0).all())
        prob = self.operator.best_response_probabilities(x_m) if uncertainty else None
        return Analysis(best=br, worst=w, outcomes=f_mean[w], std=f_std[w], feasible=feasible, g_worst=g_worst,
                        br_prob=prob)

    def worst_outcomes(self, x_m: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, bool]:
        """(O_eps points, their std, feasible): every G mean <= 0 on the estimated BR_eps."""
        a = self.analyse(x_m)
        return a.outcomes, a.std, a.feasible

    def nadir(self, x_m: torch.Tensor) -> torch.Tensor:
        """The componentwise maximum of O_eps(x_m): the pessimistic point used by the optimisation."""
        return self.worst_outcomes(x_m)[0].max(dim=0).values

    @property
    def acquisition(self) -> str:
        """The acquisition that proposes the policies: qLogNEI with one objective, else qLogNEHVI."""
        return "qLogNEI" if self.k == 1 else "qLogNEHVI"

    @property
    def objective_rule(self) -> str:
        """The name of the rule of `propose` once a policy seen is estimated feasible."""
        return "expected improvement" if self.k == 1 else "hypervolume"

    def alpha(self) -> float:
        """The approximation level of qLogNEHVI: 0 (exact) below `hv_approx_min_objectives` objectives.

        From that number on, `hv_alpha` if given, else BoTorch's recommendation for the number of objectives
        (`get_default_partitioning_alpha`: 1e-3 for 5, 1e-2 from 6), at least 1e-3.
        """
        if self.k == 1 or self.k < self.hv_approx_min_objectives:    # one objective: no hypervolume
            return 0.0
        if self.hv_alpha is not None:
            return float(self.hv_alpha)
        return max(1e-3, float(get_default_partitioning_alpha(self.k)))

    def propose(self, q: int, X_m_seen: torch.Tensor) -> torch.Tensor:
        """q policies, valid designs of shape (q, dim_m), by a GP of the nadirs of the policies seen.

        With constraints, a GP also models, per constraint, the largest G mean over the estimated BR_eps of each
        policy seen. While no policy seen is estimated feasible, the policies minimise the expected total
        violation sum_j E[max(G_j, 0)] (the rule of SCBO, Eriksson and Poloczek 2021). After that, qLogNEHVI
        (with one objective, qLogNEI on its nadir) keeps only the policies where these values are <= 0 (outcome
        constraints).
        """
        dim_m = self.space_m.dim
        if dim_m == 0:
            return torch.zeros((q, 0), dtype=DTYPE)
        X = X_m_seen.to(DTYPE)
        analyses = [self.analyse(x) for x in X]
        if self.h > 0 and not any(a.feasible for a in analyses):
            return self._propose_violation(q, X, analyses)
        self.rule = self.objective_rule
        nad = torch.stack([a.outcomes.max(dim=0).values for a in analyses])     # (n, k), to be minimised
        Y = -nad                                                       # BoTorch maximises
        kwargs = {}
        if self.h > 0:
            gw = torch.stack([a.g_worst for a in analyses])            # (n, h), feasible when <= 0
            Y = torch.cat([Y, gw], dim=-1)
            kwargs["constraints"] = [(lambda Z, j=j: Z[..., self.k + j]) for j in range(self.h)]
        model = fit_model_list(X, Y)
        self._calls += 1
        sampler = _sampler(self._round_seed + self._calls)
        if self.k == 1:                             # one objective has no hypervolume: expected improvement
            kwargs["objective"] = GenericMCObjective(lambda Z, X=None: Z[..., 0])
            acq = qLogNoisyExpectedImprovement(model, X_baseline=X, sampler=sampler, **kwargs)
        else:
            top, low = nad.max(dim=0).values, nad.min(dim=0).values
            margin = 0.1 * (top - low)
            margin = torch.where(margin > 0, margin, torch.full_like(margin, 0.1))
            ref_point = (-top - margin).tolist()
            if self.h > 0:
                kwargs["objective"] = IdentityMCMultiOutputObjective(outcomes=list(range(self.k)))
            acq = qLogNoisyExpectedHypervolumeImprovement(model, ref_point=ref_point, X_baseline=X,
                                                          alpha=self.alpha(), sampler=sampler, **kwargs)
        return maximise(acq, dim_m, [(0, self.space_m)], q=q, num_restarts=self.num_restarts,
                        raw_samples=self.raw_samples)

    def _propose_violation(self, q: int, X: torch.Tensor, analyses: list[Analysis]) -> torch.Tensor:
        """q policies that minimise sum_j E[max(G_j, 0)] under a GP of the worst G of each policy seen."""
        self.rule = "violation"
        gw = torch.stack([a.g_worst for a in analyses])                # (n, h)
        model = fit_model_list(X, gw)
        self._calls += 1
        objective = GenericMCObjective(lambda Z, X=None: -Z.clamp_min(0.0).sum(dim=-1))
        acq = qSimpleRegret(model, sampler=_sampler(self._round_seed + self._calls), objective=objective)
        return maximise(acq, self.space_m.dim, [(0, self.space_m)], q=q, num_restarts=self.num_restarts,
                        raw_samples=self.raw_samples)

    def improve(self, profile: Profile, direction: torch.Tensor, *, t_max: float = 1.0) -> Strategy | None:
        """The best feasible policy x_m + t d (t on a grid of 16 points) with O_eps strictly below O_eps(x_m)."""
        if self.space_m.dim == 0:
            return None
        x_m = self.space_m.encode(profile.municipality)
        d = direction.to(DTYPE).reshape(-1)
        if d.numel() != self.space_m.dim:
            raise ValueError(f"the direction has {d.numel()} entries, expected {self.space_m.dim}")
        o0, _, _ = self.worst_outcomes(x_m)
        best_x, best_val = None, math.inf
        for t in torch.linspace(0.0, float(t_max), 17, dtype=DTYPE)[1:]:
            x = self.space_m.snap((x_m + t * d).clamp(0.0, 1.0))
            o, _, feasible = self.worst_outcomes(x)
            if feasible and set_lt(o, o0):
                val = float(o.max(dim=0).values.sum())
                if val < best_val:
                    best_x, best_val = x, val
        return None if best_x is None else self.space_m.decode(best_x)
