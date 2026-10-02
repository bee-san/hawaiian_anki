"""Validate one 100-entry batch while the curriculum is being authored.

Earlier positions come from the authoring plan (key|headword|pos|gloss|forms|tags, one
file per batch) instead of finished entry files, so batches can be written in parallel.
Batch 01 is always read from data/entries/01.txt.

    haw-deck batch-check 07 [--plan /tmp/haw_work/master]
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from . import entries as E
from . import validate as V

DEFAULT_PLAN = Path(os.environ.get("HAW_PLAN_DIR", "/tmp/haw_work/master"))


def plan_entries(plan_dir: Path, batch: int) -> list[E.Entry]:
    out = []
    path = plan_dir / f"{batch:02d}.txt"
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        key, headword, pos, gloss, forms, tags = line.split("|")
        fields = [key, headword, pos, gloss, forms, "", "", "", "", tags]
        out.append(E.parse_line("|".join(fields), f"plan/{batch:02d}.txt:{i}"))
    return out


def check_batch(batch: int, plan_dir: Path = DEFAULT_PLAN) -> dict:
    first = []
    if batch > 1:
        lines = (E.ENTRIES_DIR / "01.txt").read_text(encoding="utf-8").splitlines()
        for lineno, line in enumerate(lines, 1):
            if line.strip() and not line.lstrip().startswith("#"):
                first.append(E.parse_line(line, f"01.txt:{lineno}"))
    context: list[E.Entry] = list(first)
    for b in range(2, batch):
        context += plan_entries(plan_dir, b)
    fname = f"{batch:02d}.txt"
    path = E.ENTRIES_DIR / fname
    errors: list[str] = []
    if not path.exists():
        return {"batch": batch, "ok": False, "errors": [f"{path} does not exist"]}
    mine = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            mine.append(E.parse_line(line, f"{fname}:{lineno}"))
        except E.EntryFormatError as exc:
            errors.append(str(exc))
    plan = plan_entries(plan_dir, batch)
    # conformance with the plan
    if len(mine) != len(plan):
        errors.append(f"{fname}: has {len(mine)} entries; the plan has {len(plan)}")
    for got, want in zip(mine, plan):
        where = f"{got.key} ({got.source})"
        if got.key != want.key:
            errors.append(f"{where}: key should be {want.key!r} (plan order)")
            continue
        if got.headword != want.headword:
            errors.append(f"{where}: headword should be {want.headword!r}")
        if got.raw_pos != want.raw_pos:
            errors.append(f"{where}: part of speech should be {want.raw_pos!r}")
        missing = [f for f in want.forms if f not in got.forms]
        if missing:
            errors.append(f"{where}: forms must include {missing}")
        if "homograph" in want.tags and "homograph" not in got.tags:
            errors.append(f"{where}: keep the 'homograph' tag")
    all_entries = context + mine
    for i, e in enumerate(all_entries, 1):
        e.position = i
    result = V.validate(all_entries, E.load_names(), partial=True)
    tag = f"({fname}:"
    errors += [m for m in result.errors if tag in m]
    batch_positions = {e.position for e in mine}
    exceptions = [x for x in result.exceptions if x["position"] in batch_positions]
    later = [e for e in mine if e.position > 100]
    rate = 1 - len(exceptions) / len(later) if later else 1.0
    if later and len(exceptions) > 5:
        errors.append(
            f"{fname}: {len(exceptions)} examples use not-yet-introduced words (keep it to 5 or fewer per batch; "
            f"the deck-wide minimum is {V.MIN_SINGLE_NEW_RATE:.0%} single-new examples)"
        )
    report = {
        "batch": batch,
        "positions": [mine[0].position, mine[-1].position] if mine else [],
        "ok": not errors,
        "errors": errors,
        "exceptions": exceptions,
        "single_new_rate": round(rate, 3),
        "warnings": [m for m in result.warnings if tag in m],
    }
    return report


def write_report(report: dict) -> Path:
    out = Path(__file__).resolve().parents[2] / "build" / f"batch-{report['batch']:02d}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def known_vocab(batch: int, plan_dir: Path = DEFAULT_PLAN) -> tuple[list[str], list[str]]:
    """Single words and multi-word phrases introduced before batch `batch` (plan order)."""
    from . import ortho

    items: list[E.Entry] = []
    lines = (E.ENTRIES_DIR / "01.txt").read_text(encoding="utf-8").splitlines()
    for lineno, line in enumerate(lines, 1):
        if line.strip() and not line.lstrip().startswith("#"):
            items.append(E.parse_line(line, f"01.txt:{lineno}"))
    for b in range(2, batch):
        items += plan_entries(plan_dir, b)
    words: list[str] = []
    phrases: list[str] = []
    for e in items:
        pieces = e.parts if e.is_split else [e.headword]
        for piece in pieces + e.forms:
            toks = [ortho.lower(t) for t in ortho.tokens(piece)]
            if len(toks) == 1 or e.is_split:
                words.extend(toks)
            else:
                phrases.append(" ".join(toks))
    return sorted(set(words)), sorted(set(phrases))
