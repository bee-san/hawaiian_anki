"""Build-related CLI commands (package, media, previews, Anki checks)."""

from __future__ import annotations

import argparse
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"


def _cmd_build(args: argparse.Namespace) -> int:
    from . import build, entries, validate

    if not args.skip_validate:
        result = validate.run(partial=args.partial, report=BUILD / "content-validation.json")
        if not result.ok:
            print(f"content validation failed ({len(result.errors)} errors); run `haw-deck validate`")
            return 1
    items = entries.load_entries()
    timestamp = build.build_timestamp()
    results = build.build_all(items, timestamp=timestamp)
    summary = []
    for r in results:
        print(f"{r.path.relative_to(ROOT)}  notes={r.notes}  sha256={r.sha256}")
        summary.append({"file": r.path.name, "notes": r.notes, "sha256": r.sha256, "media": r.media,
                        "timestamp": timestamp})
    BUILD.mkdir(exist_ok=True)
    (BUILD / "build-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def _packages() -> tuple[Path, Path]:
    from . import build

    return (build.DIST / f"hawaiian-from-zero-1.5k-v{build.VERSION}.apkg",
            build.DIST / f"hawaiian-from-zero-pilot-30-v{build.VERSION}.apkg")


def _cmd_package_check(args: argparse.Namespace) -> int:
    from . import build, entries, package_check

    total = len(entries.load_entries())
    full, pilot = _packages()
    reports = [package_check.check(full, total), package_check.check(pilot, min(build.PILOT_SIZE, total))]
    for r in reports:
        print(json.dumps({k: v for k, v in r.items() if k != "media_files"}, ensure_ascii=False))
    (BUILD / "package-check.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if all(r["ok"] for r in reports) else 1


def _cmd_media_check(args: argparse.Namespace) -> int:
    from . import media

    report = media.validate_manifest()
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, ensure_ascii=False))
    (BUILD / "media-check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if not report["errors"] else 1


def _updated_package() -> Path:
    """A corrected rebuild: entry 1's meaning changes, with a later timestamp."""
    from . import build, entries

    items = entries.load_entries()
    changed = copy.deepcopy(items)
    changed[0].meaning = changed[0].meaning + " [updated]"
    dest = BUILD / "update-test.apkg"
    build.build_package(changed, dest, total=len(items), timestamp=build.build_timestamp() + 3600)
    return dest


def _cmd_check_anki(args: argparse.Namespace) -> int:
    from . import anki_check, build, entries

    total = len(entries.load_entries())
    full, pilot = _packages()
    updated = _updated_package()
    expected_pilot = min(build.PILOT_SIZE, total)
    if args.docker:
        mount = "/work"
        payload = json.dumps({
            "full": f"{mount}/{full.relative_to(ROOT)}", "pilot": f"{mount}/{pilot.relative_to(ROOT)}",
            "updated": f"{mount}/{updated.relative_to(ROOT)}", "deck_name": build.DECK_NAME,
            "expected_full": total, "expected_pilot": expected_pilot,
        })
        cmd = [
            "docker", "run", "--rm", "-v", f"{ROOT}:{mount}:ro", "-e", "PYTHONDONTWRITEBYTECODE=1",
            args.image, "sh", "-c",
            f"pip install --quiet --disable-pip-version-check anki=={args.anki_version} >/tmp/pip.log 2>&1 "
            f"|| (cat /tmp/pip.log; exit 2); python {mount}/src/haw_deck/anki_check.py '{payload}'",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        out = proc.stdout
        try:
            report = json.loads(out[out.index("{"):])
        except ValueError:
            print(out[-3000:], proc.stderr[-3000:])
            return 1
        name = f"anki-check-docker-{args.anki_version}.json"
    else:
        report = anki_check.run(full, pilot, updated, build.DECK_NAME, total, expected_pilot,
                                rendered_out=BUILD / "rendered.json")
        name = "anki-check-host.json"
    (BUILD / name).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in ("anki_version", "ok", "errors", "import_full", "full_state",
                                                 "reimport_full", "after_update", "full_over_pilot_state")},
                     ensure_ascii=False, indent=1)[:4000])
    return 0 if report.get("ok") else 1


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("build", help="build the full and pilot .apkg packages into dist/")
    p.add_argument("--partial", action="store_true")
    p.add_argument("--skip-validate", action="store_true")
    p.set_defaults(func=_cmd_build)

    p = sub.add_parser("package-check", help="zip/SQLite/media/font checks on the built packages")
    p.set_defaults(func=_cmd_package_check)

    p = sub.add_parser("media-check", help="validate the media manifest and decode every shipped file")
    p.set_defaults(func=_cmd_media_check)

    p = sub.add_parser("check-anki", help="import the packages with Anki's backend")
    p.add_argument("--docker", action="store_true", help="run inside a Debian container with a newer anki")
    p.add_argument("--image", default="python:3.12-slim-bookworm")
    p.add_argument("--anki-version", default="26.9.3")
    p.set_defaults(func=_cmd_check_anki)

    from . import cli_preview

    cli_preview.register(sub)
