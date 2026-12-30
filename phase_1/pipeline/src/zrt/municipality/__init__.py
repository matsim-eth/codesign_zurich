"""The municipality's money flows (spec.tex, Money flows): the tax T and the subsidy S.

Their rates, the knobs `tax_rates` and `subsidy_rates`, act on the money flows only and need no applier.
"""
from .money_flows import TAX_COMPONENTS, Subsidy, Tax, check_definitions

__all__ = ["TAX_COMPONENTS", "Subsidy", "Tax", "check_definitions"]
