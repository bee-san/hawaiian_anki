"""Preview, screenshot, word-list and report commands."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"


def _cmd_render_check(args: argparse.Namespace) -> int:
    from . import design, preview

    rendered = preview.load_rendered()
    widths = tuple(int(w) for w in args.widths.split(","))
    report = preview.check_overflow(rendered, widths=widths)
    report["contrast"] = design.contrast_report()
    report["contrast_ok"] = all(r["ok"] for r in report["contrast"])
    (BUILD / "render-check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: (v if k != "overflow_problems" else v[:10]) for k, v in report.items() if k != "contrast"},
                     ensure_ascii=False, indent=1))
    return 0 if not report["overflow_problems"] and report["contrast_ok"] else 1


def _cmd_screenshots(args: argparse.Namespace) -> int:
    from . import preview

    written = preview.screenshots(preview.load_rendered())
    print(f"{len(written)} screenshots in {preview.SHOTS.relative_to(ROOT)}")
    return 0


def _cmd_preview(args: argparse.Namespace) -> int:
    from . import build, preview

    dest = ROOT / "dist" / f"hawaiian-from-zero-preview-v{build.VERSION}.html"
    preview.offline_preview(preview.load_rendered(), dest)
    print(f"{dest.relative_to(ROOT)}  {dest.stat().st_size:,} bytes")
    return 0


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("render-check", help="render every card headlessly; check overflow and contrast")
    p.add_argument("--widths", default="320")
    p.set_defaults(func=_cmd_render_check)

    p = sub.add_parser("screenshots", help="screenshots of showcase cards (light/dark, 320/390/desktop)")
    p.set_defaults(func=_cmd_screenshots)

    p = sub.add_parser("preview", help="write the searchable offline preview HTML into dist/")
    p.set_defaults(func=_cmd_preview)

    from . import cli_docs

    cli_docs.register(sub)
