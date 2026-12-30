"""Check the tax and the subsidy of metric definitions against knob domains, before an experiment.

usage: python -m zrt.municipality METRIC_DEFINITIONS KNOB_DOMAINS
"""
import sys

from zrt.data import KnobDomains, MetricDefinitions, load_yaml

from .money_flows import check_definitions


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    problems = check_definitions(load_yaml(argv[0], MetricDefinitions), load_yaml(argv[1], KnobDomains))
    print("\n".join(problems) if problems else "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
