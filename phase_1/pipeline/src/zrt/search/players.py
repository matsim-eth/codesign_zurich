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
from gpytorch.settings import cholesky_jitter

from zrt.data import Profile, Strategy

from .models import ROUNDING, fit_gp, fit_model_list
from .optimise import maximise
from .setorder import set_lt, worst_indices
from .space import DTYPE, StrategySpace

log = logging.getLogger(__name__)

_MC_SAMPLES = 64
_FEASIBILITY_DRAWS = 1024     # joint posterior draws behind the verdict on the constraints
_FEASIBILITY_SEED = 15485863  # its offset from the municipality's seed: the profit, then one seed per constraint
_JITTER = 1e-8                # GPyTorch's constant for a covariance matrix, here a share of the outcome's variance


def _sampler(seed: int, n: int = _MC_SAMPLES) -> SobolQMCNormalSampler:
    return SobolQMCNormalSampler(sample_shape=torch.Size([n]), seed=seed)


def _joint_draws(model, inputs: torch.Tensor, n: int, seed: int) -> tuple[torch.Tensor, torch.Tensor]:
    """The posterior mean of a one-outcome model at `inputs` and n joint draws of it, shapes (m,) and (n, m).

    The covariance matrix of many near points is almost singular. If its factorisation fails, GPyTorch adds a constant
    to its diagonal, by default 1e-8 in the squared unit of the outcome. This is too much for an outcome with small
    values, whose draws become too wide, and too little for one with large values. Here the constant is a share of the
    variance of the outcome, so the draws do not depend on its unit. An outcome with the same value in every run, up to
    rounding (`fit_gp`), has no variance: its draws are this value.
    """
    outcome = model.outcome_transform
    with torch.no_grad():
        post = model.posterior(inputs)
        mean = post.mean.reshape(-1)
        if float(model.train_targets.abs().max()) < 0.5:      # standardised: at least 0.7, unless all are the same
            return mean, outcome.means.reshape(1, 1).expand(n, len(inputs))
        with cholesky_jitter(double_value=_JITTER * float(outcome.stdvs) ** 2):
            return mean, _sampler(seed, n)(post).reshape(n, len(inputs))


def _in_spreads(g: torch.Tensor) -> torch.Tensor:
    """The columns of g, one per constraint with a row per policy, each divided by its standard deviation.

    The choice of the next policies then does not depend on the unit of a constraint: BoTorch smooths a constraint over
    a width of 1e-3, and before the first feasible policy the violations of different constraints are added. A column
    with one value, up to rounding, is left out: such a constraint says nothing about where to look.
    """
    spread = g.std(dim=0, correction=0)
    varies = spread > ROUNDING * g.abs().amax(dim=0)
    return g[:, varies] / spread[varies]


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
    """The robotaxi operator: one shared GP of the profit over (x_M, x_O).

    At a policy with an empty service area, the only strategy of the operator is a fleet of 0 vehicles.
    """

    name = "operator"

    def __init__(self, space_m: StrategySpace, space_o: StrategySpace, epsilon: float, *,
                 n_candidates: int = 512, seed: int = 0, num_restarts: int = 4, raw_samples: int = 128,
                 n_draws: int = 256) -> None:
        self.space_m, self.space_o, self.space = space_m, space_o, space_o
        self.epsilon = epsilon
        self.n_draws = n_draws
        self.n_candidates, self.seed = n_candidates, seed
        self.num_restarts, self.raw_samples = num_restarts, raw_samples
        self._no_fleet = space_o.no_fleet_point() if space_m.area_can_be_empty else None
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

    def only_response(self, x_m: torch.Tensor) -> torch.Tensor | None:
        """The one strategy at the policy x_m if its service area is empty, else None."""
        if self._no_fleet is None or not self.space_m.empty_area(x_m.to(DTYPE)):
            return None
        return self._no_fleet.clone()

    def _candidates_at(self, x_m: torch.Tensor) -> torch.Tensor:
        """The strategies that can answer the policy x_m, shape (n_cand, dim_o)."""
        only = self.only_response(x_m)
        return self._candidates() if only is None else only.reshape(1, -1)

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
        cand = self._candidates_at(x_m)
        x_m = x_m.to(DTYPE).reshape(1, -1)
        inputs = torch.cat([x_m.expand(len(cand), -1), cand], dim=-1)
        with torch.no_grad():
            post = model.posterior(inputs)
            mu = post.mean.reshape(-1)
            std = post.variance.clamp_min(0.0).sqrt().reshape(-1)
        keep = mu >= mu.max() - self.epsilon
        return cand[keep], mu[keep], std[keep]

    def best_response_draws(self, x_m: torch.Tensor, n_draws: int,
                            seed: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Joint posterior draws of the profit over all the candidates at x_m.

        Returns the candidates (n_cand, dim_o), the posterior mean of the profit there (n_cand,) and the mask
        (n_draws, n_cand) of the points that are eps-best responses in each draw: their profit is within epsilon
        of the best profit of the draw.
        """
        model = self._need_model()
        cand = self._candidates_at(x_m)
        x_m = x_m.to(DTYPE).reshape(1, -1)
        inputs = torch.cat([x_m.expand(len(cand), -1), cand], dim=-1)
        mu, draws = _joint_draws(model, inputs, n_draws, seed)
        return cand, mu, draws >= draws.max(dim=1, keepdim=True).values - self.epsilon

    def best_response_probabilities(self, x_m: torch.Tensor) -> torch.Tensor:
        """For each point returned by `best_responses`, the probability that it is an eps-best response.

        The share of the draws of `best_response_draws` in which it is one.
        """
        _, mu, within = self.best_response_draws(x_m, self.n_draws, self.seed + 7919)
        return within.to(DTYPE).mean(dim=0)[mu >= mu.max() - self.epsilon]

    def propose(self, x_m: torch.Tensor, q: int) -> torch.Tensor:
        """q points x_O for the policy x_m, by qLogNEI on the profit GP with x_M fixed; shape (q, dim_o)."""
        model = self._need_model()
        dim_m, dim_o = self.space_m.dim, self.space_o.dim
        if dim_o == 0:
            return torch.zeros((q, 0), dtype=DTYPE)
        x_m = x_m.to(DTYPE).reshape(1, -1)
        self._calls += 1             # also without a choice: the seeds of the other policies stay the same
        only = self.only_response(x_m)
        if only is not None:
            return only.repeat(q, 1)
        assert self._X_o is not None
        known = torch.unique(self._X_o, dim=0)
        baseline = torch.cat([x_m.expand(len(known), -1), known], dim=-1)
        acq = qLogNoisyExpectedImprovement(model, X_baseline=baseline, sampler=_sampler(self._round_seed + self._calls))
        fixed = {i: float(x_m[0, i]) for i in range(dim_m)}
        cand = maximise(acq, dim_m + dim_o, [(dim_m, self.space_o)], q=q, num_restarts=self.num_restarts,
                        raw_samples=self.raw_samples, fixed=fixed)
        return cand[:, dim_m:]

    def improve(self, profile: Profile, direction: torch.Tensor, *, t_max: float = 1.0) -> Strategy | None:
        """The best point of the segment x_O + t d, t in [0, t_max], by the posterior mean of the profit.

        None with an empty service area: no strategy is better than another.
        """
        model = self._need_model()
        if self.space_o.dim == 0:
            return None
        x_m = self.space_m.encode(profile.municipality)
        if self.only_response(x_m) is not None:
            return None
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
    # every constraint holds at every eps-best response in at least a share feasibility_level of the draws
    feasible: bool
    # (h,), per constraint: the quantile of level 1 - (1 - feasibility_level) / h, over joint posterior draws, of
    # G_max_j, the largest G_j over BR_eps
    g_worst: torch.Tensor | None = None
    br_prob: torch.Tensor | None = None   # (n_br,): P(the point is an eps-best response); with uncertainty only
    p_feasible: float | None = None       # share of the draws with every constraint met at every eps-best response


class Municipality(Player):
    """The municipality: GPs of the objectives F (and constraints G) over (x_M, x_O)."""

    name = "municipality"

    def __init__(self, space_m: StrategySpace, space_o: StrategySpace, operator: Operator, n_objectives: int,
                 n_constraints: int, *, num_restarts: int = 4, raw_samples: int = 128, seed: int = 0,
                 hv_approx_min_objectives: int = 4, hv_alpha: float | None = None,
                 feasibility_level: float = 0.95) -> None:
        self.feasibility_level = feasibility_level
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

    def _g_max_draws(self, x_m: torch.Tensor) -> torch.Tensor:
        """Joint posterior draws of G_max_j(x_m), the largest G_j over BR_eps(x_m), shape (n_draws, h).

        In each draw, BR_eps(x_m) is the one of a draw of the profit over all the operator's candidates, and
        G_max_j the largest value on it of a draw of G_j. The seeds are fixed, so the draws depend on the models
        and on the seed only.
        """
        n, seed = _FEASIBILITY_DRAWS, self.seed + _FEASIBILITY_SEED
        cand, _, within = self.operator.best_response_draws(x_m, n, seed)
        inputs = torch.cat([x_m.to(DTYPE).reshape(1, -1).expand(len(cand), -1), cand], dim=-1)
        g_max = []
        for j in range(self.h):
            _, g = _joint_draws(self.model.models[self.k + j], inputs, n, seed + 1 + j)
            # Sobol samples of different seeds are dependent draw by draw: the shuffle pairs them at random
            g = g[torch.randperm(n, generator=torch.Generator().manual_seed(seed + 1 + j))]
            g_max.append(torch.where(within, g, -math.inf).amax(dim=1))
        return torch.stack(g_max, dim=-1)

    def analyse(self, x_m: torch.Tensor, uncertainty: bool = False) -> Analysis:
        """The estimated BR_eps, W_eps, O_eps and feasibility at the policy x_m.

        BR_eps, W_eps and O_eps come from the posterior means. The verdict on the constraints comes from n joint
        posterior draws of G_max_j(x_M) = max {G_j(x_M, x_O) : x_O in BR_eps(x_M)}. With p = `feasibility_level`,
        the policy is feasible if all G_max_j <= 0 together in at least ceil(p n) draws; `p_feasible` is the share
        of these draws. g_worst[j] is the r-th smallest draw of G_max_j, r = n - floor((n - ceil(p n)) / h): its
        quantile of level 1 - (1 - p) / h. If every g_worst[j] <= 0, each constraint fails in at most n - r draws,
        all of them together in at most h (n - r) <= n - ceil(p n) draws, so the policy is feasible. The converse
        holds for h = 1 and not in general.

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
        g_worst, p_feasible, feasible = None, None, True
        if self.h > 0:
            g_max = self._g_max_draws(x_m)
            n = len(g_max)
            needed = math.ceil(self.feasibility_level * n - 1e-9)     # 1e-9: rounding of p n, as 0.7 * 10
            rank = n - (n - needed) // self.h         # whole numbers: no rounding can break the implication
            g_worst = g_max.kthvalue(rank, dim=0).values
            met = int((g_max <= 0.0).all(dim=1).sum())
            p_feasible, feasible = met / n, met >= needed
        prob = self.operator.best_response_probabilities(x_m) if uncertainty else None
        return Analysis(best=br, worst=w, outcomes=f_mean[w], std=f_std[w], feasible=feasible, g_worst=g_worst,
                        br_prob=prob, p_feasible=p_feasible)

    def worst_outcomes(self, x_m: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, bool]:
        """(O_eps points, their std, feasible), with the verdict of `analyse` on the constraints."""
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

        With constraints, a GP also models, per constraint, the g_worst of `analyse` at each policy seen: the
        quantile of level 1 - (1 - p) / h of G_max_j, the largest G_j over BR_eps. While no policy seen is
        estimated feasible (all constraints together, in a share p of the draws), the policies
        minimise the expected total violation sum_j E[max(G_j, 0)] (the rule of SCBO, Eriksson and Poloczek 2021).
        After that, qLogNEHVI (with one objective, qLogNEI on its nadir) keeps only the policies where these values
        are <= 0 (outcome constraints). Both rules use each constraint divided by its spread (`_in_spreads`).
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
            gw = _in_spreads(torch.stack([a.g_worst for a in analyses]))     # (n, at most h), feasible when <= 0
            Y = torch.cat([Y, gw], dim=-1)
            kwargs["constraints"] = [(lambda Z, j=j: Z[..., self.k + j]) for j in range(gw.shape[1])] or None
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
        """q policies that minimise sum_j E[max(G_j, 0)] under a GP of the g_worst of each policy seen.

        If each constraint has the same value at every policy seen, q space-filling policies.
        """
        self.rule = "violation"
        self._calls += 1
        gw = _in_spreads(torch.stack([a.g_worst for a in analyses]))         # (n, at most h)
        if gw.shape[1] == 0:
            return self.space_m.sample(q, self._round_seed + self._calls)
        model = fit_model_list(X, gw)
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
