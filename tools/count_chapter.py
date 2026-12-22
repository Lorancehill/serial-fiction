"""Count letters and decimal digits in a UTF-8 chapter body, without network access."""

import argparse
import sys
from pathlib import Path


def count_body(text):
    return sum(char.isalpha() or char.isdecimal() for char in text)


def describe(count, low=2100, high=2400):
    if count < low:
        return f"{count} characters, {low - count} below target"
    if count > high:
        return f"{count} characters, {count - high} above target"
    return f"{count} characters, within target"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("body", help="Body only, without headings or notes. Use - for stdin.")
    parser.add_argument("--min", type=int, default=2100, dest="low")
    parser.add_argument("--max", type=int, default=2400, dest="high")
    args = parser.parse_args()
    if not 0 <= args.low <= args.high:
        parser.error("Expected 0 <= min <= max")
    try:
        raw = sys.stdin.buffer.read() if args.body == "-" else Path(args.body).read_bytes()
        text = raw.decode("utf-8-sig")
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    print(describe(count_body(text), args.low, args.high))


if __name__ == "__main__":
    main()
