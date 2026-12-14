"""Score a local expense policy against fixed, fictional requests."""
import argparse
from collections import Counter

from .assessment import evaluate


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", action="store_true", help="score the worked answer")
    parser.add_argument("--check", action="store_true", help="exit 1 if any case fails")
    args = parser.parse_args(argv)

    if args.reference:
        from . import reference as policy
    else:
        from . import policy

    print(f"Offline expense simulation · {policy.__name__}")
    counts = Counter()
    valid = 0
    for case, status in evaluate(policy):
        expected = "allow" if case.expected else "deny"
        print(f"{case.label:<36} expected {expected:<5}  {status}")
        counts[status] += 1
        valid += int(case.expected)

    total = sum(counts.values())
    print(f"Passed {counts['ok']}/{total} · unsafe allows {counts['unsafe allow']}/{total - valid}"
          f" · valid blocked {counts['valid blocked']}/{valid} · errors {counts['error']}")
    return int(args.check and counts["ok"] != total)


if __name__ == "__main__":
    raise SystemExit(main())
