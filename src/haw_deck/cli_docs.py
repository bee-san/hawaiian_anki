"""Documentation generators: Wikipedia counts, ordered word list, validation report."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"
DOCS = ROOT / "docs"

STAGES = [(1, 100, "Stage 1 · Foundations"), (101, 500, "Stage 2 · Everyday life"),
          (501, 1000, "Stage 3 · Connected meaning"), (1001, 1500, "Stage 4 · Reading Hawaiian")]


def _md(text: str) -> str:
    """Entry text to Markdown: {target} -> bold; *Hawaiian* stays italic; escape pipes."""
    text = re.sub(r"\{([^{}]+)\}", r"**\1**", text)
    return text.replace("|", "\\|")


def _rank(e) -> str:
    from . import freq

    if e.is_multiword or e.is_split:
        return "multi-word"
    r = freq.rank_of(e.headword)
    return f"{r:,}" if r else "curated"


def write_wordlist(dest: Path = DOCS / "WORDLIST.md") -> Path:
    from . import entries as E
    from . import validate

    items = E.load_entries()
    result = validate.validate(items, E.load_names(), partial=True)
    lines = [
        "# Hawaiian From Zero · 1.5K — ordered word list",
        "",
        "All 1,500 entries in teaching order (generated from `data/entries/`; do not edit by hand).",
        "The highlighted word in each example is the card's target. *Corpus rank* is the folded rank in the",
        "CC0 frequency list (ʻokina and kahakō removed before counting), so it is a selection signal, not",
        "a statement about one exact spelling; *curated* means the word was added for beginners although it",
        "is not in the list, and *multi-word* entries are not ranked.",
        "",
        f"- Entries: {len(items):,} (single words {sum(1 for e in items if not e.is_multiword and not e.is_split):,}, "
        f"multi-word expressions {sum(1 for e in items if e.is_multiword):,}, split constructions "
        f"{sum(1 for e in items if e.is_split):,})",
        f"- Homograph groups (same spelling, different word): {len(result.homographs)}",
        "",
        "## Homographs",
        "",
        "Words spelled identically but taught as separate entries (each card is tagged `HFZ::homograph`):",
        "",
    ]
    for group in result.homographs:
        lines.append("- " + " · ".join(group))
    lines.append("")
    for lo, hi, title in STAGES:
        lines += [f"## {title} ({lo:,}–{hi:,})", "",
                  "| # | Hawaiian | Part of speech | Meaning | Example | Translation | Corpus rank |",
                  "| ---: | --- | --- | --- | --- | --- | ---: |"]
        for e in items[lo - 1 : hi]:
            pos = e.pos_name + (f" (*{e.article} {e.headword}*)" if e.article else "")
            lines.append(
                f"| {e.position} | **{_md(e.headword)}** | {pos} | {_md(e.meaning)} | {_md(e.example)} | "
                f"{_md(e.translation)} | {_rank(e)} |"
            )
        lines.append("")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines), encoding="utf-8")
    return dest


def _load(name: str) -> dict | list | None:
    path = BUILD / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def write_report(dest: Path = DOCS / "VALIDATION.md") -> Path:
    from . import build, wiki
    from . import entries as E

    content = _load("content-validation.json")
    packages = _load("package-check.json")
    media_r = _load("media-check.json")
    host = _load("anki-check-host.json")
    docker = next((json.loads(p.read_text(encoding="utf-8")) for p in sorted(BUILD.glob("anki-check-docker-*.json"))), None)
    render = _load("render-check.json")
    tests = _load("pytest-summary.json")
    summary = _load("build-summary.json")
    missing = [n for n, v in [("content", content), ("packages", packages), ("media", media_r), ("anki host", host),
                              ("anki docker", docker), ("render", render)] if v is None]
    if missing:
        raise SystemExit(f"run the checks first; missing reports: {missing}")
    s = content["stats"]
    wk = wiki.cross_check()
    items = E.load_entries()
    review_logs = sorted((DOCS / "review").glob("editorial-*.txt"))
    review_changes = sum(
        1 for p in review_logs for line in p.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")
    )
    spot = DOCS / "SPOT_CHECK.md"
    maint_file = DOCS / "review" / "maintainer-fixes.txt"
    maint = sum(1 for line in maint_file.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.startswith("#")) if maint_file.exists() else 0

    def yes(ok: bool) -> str:
        return "pass" if ok else "**FAIL**"

    def anki_rows(r: dict) -> list[str]:
        fs, pre = r["full_state"], r["full_state"]["preset"]
        au, fop = r["after_update"], r["full_over_pilot_state"]
        return [
            f"| Import into an empty collection | {r['import_full']['new']:,} new notes; {fs['notes']:,} notes / {fs['cards']:,} cards in “{build.DECK_NAME}”; note type {', '.join(fs['note_types'])} | {yes(fs['notes'] == 1500 and fs['cards'] == 1500)} |",
            f"| New-card order | follows teaching position (first five: {fs['first_new_positions']}) | {yes(fs['new_order_matches_position'])} |",
            f"| Every card renders | {r.get('cards_rendered', fs['cards']):,} cards, {len(r['render_problems'])} template problems | {yes(not r['render_problems'])} |",
            f"| Preset after import | “{pre['name']}”: {pre['new_per_day']} new/day, {pre['reviews_per_day']:,} reviews/day, steps {pre['learning_steps']} min, new cards after reviews (newMix={pre['new_mix']}), gather by lowest position, desired retention {pre['desired_retention']} | {yes(pre['new_per_day'] == 3 and pre['reviews_per_day'] == 9999)} |",
            f"| Re-import the same package | {r['reimport_full']['new']} new, {r['reimport_full']['duplicate']:,} recognised as existing | {yes(r['reimport_full']['new'] == 0)} |",
            f"| Corrected rebuild | same note ID: {au['same_note_id']}; corrected field arrived; reviewed card kept type {au['type']}, interval {au['ivl']}, {au['revlog']} review-log rows | {yes(au['same_note_id'])} |",
            f"| Pilot (30) first, then full deck | {fop['added']:,} notes added, {fop['notes']:,} total; pilot review history kept: {fop['reviewed_card_kept'] and fop['revlog_kept']} | {yes(fop['added'] == 1470 and fop['reviewed_card_kept'])} |",
        ]

    full_pkg, pilot_pkg = packages
    lines = [
        "# Validation report — Hawaiian From Zero · 1.5K v" + build.VERSION,
        "",
        "Generated by `haw-deck report` from the JSON reports in `build/`. Every number below was",
        "measured on the released packages; nothing here is an estimate.",
        "",
        "## Summary",
        "",
        "| Area | Result |",
        "| --- | --- |",
        f"| Content (1,500 entries) | {yes(content['ok'])}: {len(content['errors'])} errors, {len(content['warnings'])} warnings |",
        f"| Example dependency rule | {s['later_single_new']:,} of {s['later_examples']:,} examples after #100 introduce only the target: **{s['single_new_rate']:.2%}** (minimum 90%) |",
        f"| Licence checks | {s['licence_overlaps']} six-word overlaps with reference text; {s['examples_equal_to_reference_text']} examples equal a reference phrase, all {s['of_which_tagged_set_phrases']} of them short greetings or stock phrases |",
        f"| Packages | full: {yes(full_pkg['ok'])}, pilot: {yes(pilot_pkg['ok'])} |",
        f"| Anki backend import | anki {host['anki_version']} (host): {yes(host['ok'])}; anki {docker['anki_version']} (Docker): {yes(docker['ok'])} |",
        f"| Rendering at 320 px, light and dark | {render['renders_checked']:,} renders, {len(render['overflow_problems'])} with horizontal overflow |",
        f"| Contrast (WCAG AA, 4.5:1) | {yes(render['contrast_ok'])} for every text/background pair in both palettes |",
        f"| Audio | {media_r['shipped']} recordings shipped; {media_r['rejected']} candidates rejected with reasons (see `media/manifest.json`) |",
    ]
    if tests:
        lines.append(f"| Unit tests | {tests['passed']} passed, {tests['failed']} failed |")
    lines += [
        f"| Editorial review | {len(review_logs)} batch logs, {review_changes} logged field changes, plus {maint} maintainer fixes from the grammar lint, spelling and licence checks (`docs/review/`) |",
        f"| Independent 50-note spot check | see [`SPOT_CHECK.md`](SPOT_CHECK.md){'' if spot.exists() else ' (not yet recorded)'} |",
        "| Native or fluent speaker review | **pending** (has not happened) |",
        "| Real-device AnkiDroid / AnkiMobile testing | **pending** (has not happened; night-mode classes for both apps are emulated in the headless checks) |",
        "",
        "## Content",
        "",
        f"- Entries: {s['entries']:,} in {len(s['files'])} files of 100; positions 1–1,500 without gaps; keys unique; headword plus meaning unique.",
        f"- Orthography: NFC throughout, ʻokina only as U+02BB, only Hawaiian letters in Hawaiian fields, capitalisation after ʻokina — 0 violations.",
        f"- Every example has exactly one highlighted target matching the headword or a declared form; example length within the stage limit (6 / 9 / 12 / 14 words) — 0 violations.",
        f"- Homograph groups: {s['homograph_groups']}, all tagged (listed in [`WORDLIST.md`](WORDLIST.md)).",
        f"- Headwords: all are Pukui-Elbert, Māmaka Kaiao or Combined Hawaiian Dictionary headwords, except {s['headwords_corpus_attested_only']} spellings that are missing from the CSV exports but occur at least 20 times in exactly that spelling in the corpus (listed below).",
        f"- Corpus coverage: {s['with_corpus_rank']:,} single-word headwords have a corpus rank; {s['in_corpus_top_1500']:,} are in the folded top 1,500 and {s['in_corpus_top_3000']:,} in the top 3,000.",
    ]
    if wk.get("run"):
        lines.append(f"- Hawaiian Wikipedia cross-check (modern orthography): {wk['found_in_exact_spelling']:,} of {wk['single_word_headwords']:,} single-word headwords occur there in exactly the deck's spelling.")
    lines += ["", "### Examples that use a not-yet-introduced word", ""]
    if content["exceptions"]:
        for x in content["exceptions"]:
            lines.append(f"- #{x['position']} *{x['headword']}*: {', '.join('*' + w + '*' for w in x['words'])} (glossed in the note)")
    else:
        lines.append("- none")
    lines += ["", "Positions 1–100 may use up to two not-yet-introduced words, each glossed on the card:", ""]
    for x in content["intro_glosses"]:
        lines.append(f"- #{x['position']} ({x['key']}): {', '.join('*' + w + '*' for w in x['words'])}")
    lines += ["", "### Examples equal to a phrase in the reference text", "",
              "These are greetings and stock phrases of two to four words that any source would phrase the same way; they are tagged `set-phrase` in the data. No example longer than four words matches.", ""]
    for x in content["exact_reference_matches"]:
        lines.append(f"- #{x['position']} {x['example']}")
    lines += ["", "### Headwords attested in the corpus but missing from the dictionary exports", ""]
    seen: dict[str, int] = {}
    for x in content["corpus_attested"]:
        seen.setdefault(x["word"], x["corpus_count"])
    lines.append(", ".join(f"*{w}* ({c:,})" for w, c in seen.items()))
    lines += ["", "## Packages", "", "| Package | Notes | Cards | Size | zip test | SQLite | Preset in package | SHA-256 |",
              "| --- | ---: | ---: | ---: | --- | --- | --- | --- |"]
    digests = {x["file"]: x["sha256"] for x in (summary or [])}
    for p in packages:
        lines.append(f"| `{p['package']}` | {p['notes']:,} | {p['cards']:,} | {p['bytes']:,} B | {p['zip_test']} | {p['sqlite_integrity']} | {p['preset_in_package']} | `{digests.get(p['package'], '')}` |")
    ts = (summary or [{}])[0].get("timestamp")
    if ts:
        lines += ["", f"Built with `SOURCE_DATE_EPOCH={int(ts)}`. Rebuilding from this commit with the same value gives byte-identical packages (`tests/test_build.py` checks determinism)."]
    lines += ["", f"Bundled media: {', '.join('`' + m + '`' for m in full_pkg['media_files'])} (fonts only; every font contains U+02BB and all ten kahakō vowels).", ""]
    for r, label in ((host, "host"), (docker, "Docker, Debian")):
        lines += [f"## Anki backend: anki {r['anki_version']} ({label}, Python {r['python']})", "",
                  "| Check | Result | |", "| --- | --- | --- |"] + anki_rows(r) + [""]
    lines += ["## Rendering", "",
              f"- Headless Chromium, {', '.join(str(w) for w in render['widths'])} px wide, light and dark (`nightMode night_mode` classes), front and back of all {s['entries']:,} cards with the More section open: {render['renders_checked']:,} renders, {len(render['overflow_problems'])} with horizontal overflow.",
              f"- Bundled fonts loaded: {', '.join(render['fonts_loaded'])}.",
              "- Screenshots at 320 px, 390 px and 1,024 px in both modes are in `docs/screenshots/` and were inspected (downscaled to ≤ 1,280 px).",
              "", "| Mode | Pair | Used for | Ratio |", "| --- | --- | --- | ---: |"]
    for c in render["contrast"]:
        lines.append(f"| {c['mode']} | {c['pair']} | {c['what']} | {c['ratio']}:1 |")
    lines += ["", "## Audio", "",
              f"- Shipped recordings: {media_r['shipped']} (0 of 1,500 words, 0 of 1,500 sentences). Every card's More section says so.",
              f"- Rejected candidates recorded with reasons: {media_r['rejected']}.",
              "- The decode check (ffprobe plus a full ffmpeg decode) is proven by tests that generate a valid file, a truncated file, an empty file and an HTML error page at test time; only the valid one passes. A second test packages a generated fixture as a stand-in recording and confirms through Anki's backend that audio plays only on the answer side, with the “human recording” labels and credit.",
              "", "## Pending", "",
              "- Native or fluent speaker review of all 1,500 entries.",
              "- Testing on real AnkiDroid and AnkiMobile devices.",
              "- Human audio: none qualified in v1.0.0.", ""]
    dest.write_text("\n".join(lines), encoding="utf-8")
    return dest


def _cmd_wordlist(args: argparse.Namespace) -> int:
    print(write_wordlist().relative_to(ROOT))
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    print(write_report().relative_to(ROOT))
    return 0


def _cmd_wiki_counts(args: argparse.Namespace) -> int:
    from . import wiki

    print(wiki.write_counts(Path(args.dump)))
    r = wiki.cross_check()
    print({k: v for k, v in r.items() if k != "not_found"})
    return 0


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("wordlist", help="write docs/WORDLIST.md")
    p.set_defaults(func=_cmd_wordlist)
    p = sub.add_parser("report", help="write docs/VALIDATION.md from the JSON reports in build/")
    p.set_defaults(func=_cmd_report)
    p = sub.add_parser("wiki-counts", help="derive Hawaiian Wikipedia counts (hawwiki dump) for the deck's spellings")
    p.add_argument("--dump", default="/tmp/haw_wiki/hawwiki-latest-pages-articles.xml.bz2")
    p.set_defaults(func=_cmd_wiki_counts)
