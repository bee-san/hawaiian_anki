"""Command line: uv run haw-deck <command>."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"


def _cmd_validate(args: argparse.Namespace) -> int:
    from . import validate

    result = validate.run(partial=args.partial, report=BUILD / "content-validation.json")
    for w in result.warnings[: args.max]:
        print("WARN ", w)
    if len(result.warnings) > args.max:
        print(f"WARN  ... {len(result.warnings) - args.max} more warnings")
    for e in result.errors[: args.max]:
        print("ERROR", e)
    if len(result.errors) > args.max:
        print(f"ERROR ... {len(result.errors) - args.max} more errors")
    print("stats:", result.stats)
    print(f"{'OK' if result.ok else 'FAILED'}: {len(result.errors)} errors, {len(result.warnings)} warnings")
    return 0 if result.ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="haw-deck")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate", help="validate curriculum content")
    p.add_argument("--partial", action="store_true", help="allow fewer than 1,500 entries while authoring")
    p.add_argument("--max", type=int, default=60, help="maximum messages to print per kind")
    p.set_defaults(func=_cmd_validate)

    from . import cli_build  # noqa: E402  (registers build-related commands)

    cli_build.register(sub)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
