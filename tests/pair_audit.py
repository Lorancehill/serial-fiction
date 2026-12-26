"""Audit two UTF-8 research bodies with declared length and pairing limits.

Strict eligibility means only length and pairing eligibility, not literary,
factual, or overall acceptance.
"""

import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

from writing_trials import body_count


def nonnegative_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a nonnegative integer") from None
    if number < 0:
        raise argparse.ArgumentTypeError("expected a nonnegative integer")
    return number


def decimal_percent(value):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?|\.[0-9]+", value):
        raise argparse.ArgumentTypeError("expected a nonnegative decimal percentage")
    try:
        Fraction(value)
    except ValueError:
        raise argparse.ArgumentTypeError("invalid decimal percentage") from None
    return value


def inspect_body(path, minimum, maximum, target):
    raw = path.read_bytes()
    count = body_count(raw.decode("utf-8-sig"))
    return {
        "body_characters": count,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "within_hard_range": minimum <= count <= maximum,
        "within_soft_target": None if target is None else target[0] <= count <= target[1],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("left", type=Path, help="First UTF-8 story body file")
    parser.add_argument("right", type=Path, help="Second UTF-8 story body file")
    parser.add_argument("--min", required=True, type=nonnegative_int, help="Inclusive hard minimum")
    parser.add_argument("--max", required=True, type=nonnegative_int, help="Inclusive hard maximum")
    parser.add_argument("--target-min", type=nonnegative_int, help="Inclusive soft minimum")
    parser.add_argument("--target-max", type=nonnegative_int, help="Inclusive soft maximum")
    parser.add_argument("--max-percent", required=True, type=decimal_percent,
                        help="Maximum difference as a percentage of the shorter body")
    parser.add_argument("--max-difference", required=True, type=nonnegative_int,
                        help="Maximum absolute difference in L/Nd characters")
    args, extras = parser.parse_known_args(argv)
    if extras:
        parser.error("unexpected arguments")
    if args.min > args.max:
        parser.error("--min must not exceed --max")
    if (args.target_min is None) != (args.target_max is None):
        parser.error("--target-min and --target-max must be provided together")
    target = None
    if args.target_min is not None:
        if args.target_min > args.target_max:
            parser.error("--target-min must not exceed --target-max")
        if not args.min <= args.target_min <= args.target_max <= args.max:
            parser.error("soft target must be contained within the hard range")
        target = (args.target_min, args.target_max)

    bodies = {}
    for side in ("left", "right"):
        try:
            bodies[side] = inspect_body(getattr(args, side), args.min, args.max, target)
        except UnicodeError:
            parser.error(f"{side} body is not valid UTF-8")
        except (OSError, ValueError):
            parser.error(f"cannot read {side} body file")

    left, right = (bodies[side]["body_characters"] for side in ("left", "right"))
    percent_limit = min(left, right) * Fraction(args.max_percent) // 100
    allowed = min(percent_limit, args.max_difference)
    difference = abs(left - right)
    paired_match = difference <= allowed
    strict = paired_match and all(body["within_hard_range"] for body in bodies.values())
    result = {
        **bodies,
        "hard_range": [args.min, args.max],
        "soft_target": target,
        "max_percent": args.max_percent,
        "max_difference": args.max_difference,
        "percent_difference_limit": percent_limit,
        "allowed_difference": allowed,
        "actual_difference": difference,
        "paired_match": paired_match,
        "strict_eligible": strict,
    }
    print(json.dumps(result, sort_keys=True))
    return 0 if strict else 1


if __name__ == "__main__":
    raise SystemExit(main())
