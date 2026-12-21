"""Gaussian process helpers (BoTorch)."""
from __future__ import annotations

import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import ModelListGP, SingleTaskGP
from botorch.models.transforms.outcome import Standardize
from gpytorch.mlls import ExactMarginalLogLikelihood


def fit_gp(X: torch.Tensor, Y: torch.Tensor) -> SingleTaskGP:
    """A fitted GP of one outcome; Y has shape (n,) or (n, 1); the outcome is standardised."""
    X = X.to(torch.float64)
    Y = Y.to(torch.float64).reshape(-1, 1)
    model = SingleTaskGP(X, Y, outcome_transform=Standardize(m=1))
    mll = ExactMarginalLogLikelihood(model.likelihood, model)
    fit_gpytorch_mll(mll)
    model.eval()
    return model


def fit_model_list(X: torch.Tensor, Y: torch.Tensor) -> ModelListGP:
    """One fitted GP per column of Y (shape (n, m)), in a ModelListGP."""
    Y = Y.to(torch.float64).reshape(len(X), -1)
    model = ModelListGP(*[fit_gp(X, Y[:, i]) for i in range(Y.shape[1])])
    model.eval()
    return model
