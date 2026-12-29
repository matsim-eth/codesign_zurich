"""Maximise an acquisition function over valid designs (integers, zones and choices are discrete)."""
from __future__ import annotations

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.optim import optimize_acqf, optimize_acqf_mixed_alternating

from .space import DTYPE, StrategySpace


class _Padded(AcquisitionFunction):
    """An acquisition function with one extra, ignored, continuous coordinate (the last one).

    `optimize_acqf_mixed_alternating` fails when no continuous coordinate is left free (BoTorch 0.16.1, in
    `_optimize_acqf_all_features_fixed`); the extra coordinate avoids that case.
    """

    def __init__(self, acq: AcquisitionFunction) -> None:
        super().__init__(model=acq.model)
        self.acq = acq

    @property
    def X_pending(self) -> torch.Tensor | None:
        p = self.acq.X_pending
        return None if p is None else torch.cat([p, torch.zeros(*p.shape[:-1], 1, dtype=p.dtype)], dim=-1)

    def set_X_pending(self, X_pending: torch.Tensor | None = None) -> None:
        self.acq.set_X_pending(None if X_pending is None else X_pending[..., :-1])

    def forward(self, X: torch.Tensor) -> torch.Tensor:
        return self.acq(X[..., :-1])


def maximise(acq: AcquisitionFunction, dim: int, parts: list[tuple[int, StrategySpace]], *, q: int,
             num_restarts: int, raw_samples: int, fixed: dict[int, float] | None = None) -> torch.Tensor:
    """The q best points of [0, 1]^dim, shape (q, dim), as `optimize_acqf_mixed_alternating` finds them.

    `parts` lists the free spaces and the first coordinate of each in the point; every other coordinate is
    continuous, or fixed by `fixed`. The points returned are valid: each part is snapped.
    """
    bounds = torch.stack([torch.zeros(dim, dtype=DTYPE), torch.ones(dim, dtype=DTYPE)])
    discrete: dict[int, list[float]] = {}
    categorical: dict[int, list[float]] = {}
    for offset, space in parts:
        discrete.update({offset + i: v for i, v in space.discrete_dims().items()})
        categorical.update({offset + i: v for i, v in space.cat_dims().items()})

    def post(X: torch.Tensor) -> torch.Tensor:
        X = X.clone()
        for offset, space in parts:
            X[..., offset:offset + space.dim] = space.snap(X[..., offset:offset + space.dim])
        return X

    if not discrete and not categorical:
        cand, _ = optimize_acqf(acq, bounds=bounds, q=q, num_restarts=num_restarts, raw_samples=raw_samples,
                                fixed_features=fixed, sequential=q > 1)
        return cand.detach()
    pad = dim - len(fixed or {}) == len(discrete) + len(categorical)      # no continuous coordinate is free
    if pad:
        acq = _Padded(acq)
        bounds = torch.cat([bounds, torch.tensor([[0.0], [1.0]], dtype=DTYPE)], dim=1)
    cand, _ = optimize_acqf_mixed_alternating(
        acq, bounds=bounds, discrete_dims=discrete, cat_dims=categorical, q=q, raw_samples=raw_samples,
        num_restarts=num_restarts, post_processing_func=post, fixed_features=fixed)
    return post(cand.detach()[..., :dim])
