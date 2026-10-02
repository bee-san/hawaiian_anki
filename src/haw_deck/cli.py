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


def _cmd_batch_check(args: argparse.Namespace) -> int:
    from . import batchcheck

    kwargs = {"plan_dir": args.plan} if args.plan else {}
    report = batchcheck.check_batch(args.batch, **kwargs)
    path = batchcheck.write_report(report)
    for e in report["errors"]:
        print("ERROR", e)
    for x in report.get("exceptions", []):
        print(f"EXCEPTION #{x['position']} {x['key']}: not-yet-introduced {x['words']}")
    print(f"batch {args.batch:02d}: {'OK' if report['ok'] else 'FAILED'}  errors={len(report['errors'])}  "
          f"exceptions={len(report.get('exceptions', []))}  report={path}")
    return 0 if report["ok"] else 1


def _cmd_known(args: argparse.Namespace) -> int:
    from . import batchcheck

    words, phrases = batchcheck.known_vocab(args.batch)
    print(f"# {len(words)} single words known before batch {args.batch:02d} (plus every earlier entry in your own batch):")
    print(" ".join(words))
    print(f"# {len(phrases)} multi-word entries (these count only as whole phrases):")
    print(" | ".join(phrases))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="haw-deck")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate", help="validate curriculum content")
    p.add_argument("--partial", action="store_true", help="allow fewer than 1,500 entries while authoring")
    p.add_argument("--max", type=int, default=60, help="maximum messages to print per kind")
    p.set_defaults(func=_cmd_validate)

    from . import cli_build  # noqa: E402  (registers build-related commands)

    cli_build.register(sub)

    p = sub.add_parser("batch-check", help="validate one batch file against the authoring plan")
    p.add_argument("batch", type=int)
    p.add_argument("--plan", type=Path, default=None)
    p.set_defaults(func=_cmd_batch_check)

    p = sub.add_parser("known", help="list the words introduced before a batch (authoring aid)")
    p.add_argument("batch", type=int)
    p.set_defaults(func=_cmd_known)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
