"""Command-line interface: loganalyzer FILE [--top N] [--format text|json|markdown]."""
import argparse
import sys

from .parser import parse_with_stats
from .report import FORMATS
from .stats import error_rate, summarise


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="loganalyzer",
        description="Summarise a web server access log (Common or Combined Log Format).",
    )
    parser.add_argument("logfile", help="path to the log file, or - to read from standard input")
    parser.add_argument("--top", type=int, default=5, help="how many items in each top list (default 5)")
    parser.add_argument("--format", choices=sorted(FORMATS), default="text", help="output format")
    parser.add_argument(
        "--max-error-rate", type=float, default=None, metavar="FRACTION",
        help="exit with status 2 if the share of 4xx/5xx responses is above this fraction (for example 0.1)",
    )
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.top < 1:
        print("error: --top must be at least 1", file=sys.stderr)
        return 1
    try:
        if args.logfile == "-":
            entries, skipped = parse_with_stats(sys.stdin)
        else:
            with open(args.logfile, encoding="utf-8", errors="replace") as handle:
                entries, skipped = parse_with_stats(handle)
    except OSError as exc:
        print(f"error: cannot read {args.logfile}: {exc.strerror}", file=sys.stderr)
        return 1

    print(FORMATS[args.format](summarise(entries, top=args.top), skipped))

    if args.max_error_rate is not None and error_rate(entries) > args.max_error_rate:
        print(f"Error rate {error_rate(entries):.1%} is above the limit.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
