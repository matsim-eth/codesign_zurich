"""Pipeline of the Zurich robotaxi study: run files, runs on Euler, metrics, search."""

from .reproducibility import fix_settings

fix_settings()      # before anything of the package loads numpy or torch: they read their settings once

__version__ = "0.1.0"
