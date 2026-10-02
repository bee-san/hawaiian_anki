"""Build the .apkg packages (full deck and 30-card pilot) with genanki.

- Fixed model, deck and preset IDs unique to this project.
- Note GUIDs come from the stable entry key, so corrections keep review history.
- New-card due number = teaching position.
- The dedicated preset "Hawaiian From Zero · 3 a day" is written into the package.
- The zip is written with fixed timestamps so the same inputs give the same bytes.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import sqlite3
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path

import genanki

from . import design, fonts, freq, media, ortho
from . import entries as E

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"

MODEL_ID = 1946503211
DECK_ID = 1946503212
PRESET_ID = 1946503213
GUID_NAMESPACE = "hawaiian-from-zero-1.5k"
DECK_NAME = "Hawaiian From Zero · 1.5K"
MODEL_NAME = "Hawaiian From Zero (recognition)"
PRESET_NAME = "Hawaiian From Zero · 3 a day"
PILOT_SIZE = 30
VERSION = "1.0.0"

FIELDS = [
    "Key",
    "Position",
    "Hawaiian",
    "Meaning",
    "PartOfSpeech",
    "Example",
    "ExampleTranslation",
    "Notes",
    "Details",
    "WordAudio",
    "SentenceAudio",
    "AudioCredit",
]
REQUIRED_FIELDS = FIELDS[:9]

DECK_DESCRIPTION = """<div style="max-width:34rem;margin:0 auto;text-align:left;line-height:1.5">
<p><b>Hawaiian From Zero · 1.5K</b> — 1,500 curated, frequency-informed words in teaching order,
each with an example sentence written for this deck.</p>
<p><b>How to review:</b> read the word and the example, try to understand the highlighted word,
then reveal the answer. Press <b>Again</b> if you missed the meaning, <b>Good</b> if you got it.
Synonyms count.</p>
<p><b>Pace:</b> the preset “Hawaiian From Zero · 3 a day” shows reviews first, then 3 new cards.
Check it under the deck’s options after importing.</p>
<p><b>Audio:</b> none in this version. No licensed human recording was available, and the deck
never uses text-to-speech.</p>
</div>"""


def build_timestamp() -> float:
    """SOURCE_DATE_EPOCH, else the HEAD commit time, else now.

    Anki updates an existing note on re-import only when the package's note is newer,
    so each release must carry a later timestamp than the previous one.
    """
    if os.environ.get("SOURCE_DATE_EPOCH"):
        return float(os.environ["SOURCE_DATE_EPOCH"])
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%ct"], cwd=ROOT, capture_output=True, text=True, timeout=10, check=True
        )
        return float(out.stdout.strip())
    except (subprocess.SubprocessError, ValueError, OSError):
        import time

        return time.time()


def make_model() -> genanki.Model:
    return genanki.Model(
        MODEL_ID,
        MODEL_NAME,
        fields=[{"name": f} for f in FIELDS],
        templates=[{"name": "Recognition", "qfmt": design.FRONT, "afmt": design.BACK}],
        css=design.css(),
        sort_field_index=FIELDS.index("Hawaiian"),
    )


def note_guid(key: str) -> str:
    return genanki.guid_for(GUID_NAMESPACE, key)


def _haw_inline(text: str) -> str:
    return f'<i lang="haw" class="hw">{html.escape(text, quote=False)}</i>'


def part_of_speech(e: E.Entry) -> str:
    label = html.escape(e.pos_name)
    if e.article:
        return f"{label} · {_haw_inline(e.article + ' ' + e.headword)}"
    return label


def details(e: E.Entry, total: int, audio_status: str) -> str:
    items = []
    if e.more:
        items.append(E.render_english(e.more))
    if e.forms:
        items.append("Forms: " + ", ".join(_haw_inline(f) for f in e.forms))
    unmarked = " ".join(ortho.fold(p) for p in e.parts) if not e.is_split else " … ".join(ortho.fold(p) for p in e.parts)
    if ortho.lower(e.headword) != unmarked:
        items.append("Older spelling without ʻokina and kahakō: " + _haw_inline(unmarked))
    rank = freq.rank_of(e.headword) if not (e.is_multiword or e.is_split) else None
    if e.is_multiword or e.is_split:
        items.append("Corpus rank: not ranked (multi-word entry)")
    elif rank:
        items.append(f"Corpus rank: {rank:,} (counted without ʻokina and kahakō)")
    else:
        items.append("Corpus rank: not in the frequency list (curated addition)")
    items.append(audio_status)
    items.append(f"Deck position {e.position:,} of {total:,}")
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def note_fields(e: E.Entry, total: int, audio: media.NoteAudio) -> list[str]:
    return [
        e.key,
        str(e.position),
        html.escape(e.headword, quote=False),
        E.render_english(e.meaning),
        part_of_speech(e),
        E.render_example(e.example),
        E.render_english(e.translation),
        E.render_english(e.note),
        details(e, total, audio.status_line),
        audio.word_field,
        audio.sentence_field,
        audio.credit_field,
    ]


def note_tags(e: E.Entry) -> list[str]:
    tags = [f"HFZ::stage{e.stage}", f"HFZ::pos::{e.pos_name.replace(' ', '_')}"]
    tags += [f"HFZ::topic::{t}" for t in e.tags if t not in ("homograph", "set-phrase")]
    if "homograph" in e.tags:
        tags.append("HFZ::homograph")
    return tags


def preset_json(timestamp: float) -> dict:
    """Legacy (schema 11) deck-config JSON; Anki converts it on import."""
    return {
        "id": PRESET_ID,
        "mod": int(timestamp),
        "name": PRESET_NAME,
        "usn": -1,
        "maxTaken": 60,
        "autoplay": True,
        "timer": 0,
        "replayq": True,
        "dyn": False,
        "new": {
            "bury": False,
            "delays": [1.0, 10.0],
            "initialFactor": 2500,
            "ints": [1, 4, 0],
            "order": 1,  # due order (legacy "show new cards in order added")
            "perDay": 3,
        },
        "rev": {"bury": False, "ease4": 1.3, "ivlFct": 1.0, "maxIvl": 36500, "perDay": 9999, "hardFactor": 1.2},
        "lapse": {"delays": [10.0], "leechAction": 1, "leechFails": 8, "minInt": 1, "mult": 0.0},
        "newMix": 1,  # REVIEW_MIX_AFTER_REVIEWS: reviews first, then new cards
        "newPerDayMinimum": 0,
        "interdayLearningMix": 0,
        "reviewOrder": 0,
        "newSortOrder": 1,  # NEW_CARD_SORT_ORDER_NO_SORT: order gathered
        "newGatherPriority": 1,  # NEW_CARD_GATHER_PRIORITY_LOWEST_POSITION
        "buryInterdayLearning": False,
        "desiredRetention": 0.9,
    }


@dataclass
class BuildResult:
    path: Path
    notes: int
    sha256: str
    media: list[str]


def _write_zip(dest: Path, db_path: Path, media_files: list[Path]) -> None:
    fixed = (2026, 10, 2, 0, 0, 0)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as z:
        def add(name: str, data: bytes) -> None:
            info = zipfile.ZipInfo(name, date_time=fixed)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)

        add("collection.anki2", db_path.read_bytes())
        add("media", json.dumps({str(i): p.name for i, p in enumerate(media_files)}, ensure_ascii=False).encode())
        for i, p in enumerate(media_files):
            add(str(i), p.read_bytes())


def build_package(entries: list[E.Entry], dest: Path, *, total: int, timestamp: float) -> BuildResult:
    model = make_model()
    deck = genanki.Deck(DECK_ID, DECK_NAME, description=DECK_DESCRIPTION)
    manifest = media.load_manifest()
    media_paths: list[Path] = list(fonts.font_files())
    for e in entries:
        audio = media.audio_for(e.key, manifest)
        media_paths += audio.files
        fields = note_fields(e, total, audio)
        for name, value in zip(FIELDS, fields):
            if name in REQUIRED_FIELDS and not value.strip():
                raise ValueError(f"{e.key}: required field {name} is empty")
        deck.add_note(
            genanki.Note(model=model, fields=fields, guid=note_guid(e.key), tags=note_tags(e), due=e.position)
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "collection.anki2"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        id_gen = iter(range(int(timestamp * 1000), 1 << 62))
        genanki.Package(deck).write_to_db(cursor, timestamp, id_gen)
        # dedicated preset, attached to the deck
        (dconf_json,) = cursor.execute("SELECT dconf FROM col").fetchone()
        dconf = json.loads(dconf_json)
        dconf[str(PRESET_ID)] = preset_json(timestamp)
        (decks_json,) = cursor.execute("SELECT decks FROM col").fetchone()
        decks = json.loads(decks_json)
        decks[str(DECK_ID)]["conf"] = PRESET_ID
        decks[str(DECK_ID)]["mod"] = int(timestamp)
        cursor.execute("UPDATE col SET dconf = ?, decks = ?, crt = ?, mod = ?", (
            json.dumps(dconf), json.dumps(decks), int(timestamp) - 86400, int(timestamp * 1000)))
        conn.commit()
        conn.execute("VACUUM")
        conn.close()
        _write_zip(dest, db_path, media_paths)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    return BuildResult(dest, len(entries), digest, [p.name for p in media_paths])


def build_all(entries: list[E.Entry] | None = None, timestamp: float | None = None) -> list[BuildResult]:
    entries = entries if entries is not None else E.load_entries()
    timestamp = timestamp if timestamp is not None else build_timestamp()
    total = len(entries)
    full = build_package(entries, DIST / f"hawaiian-from-zero-1.5k-v{VERSION}.apkg", total=total, timestamp=timestamp)
    pilot = build_package(
        entries[:PILOT_SIZE], DIST / f"hawaiian-from-zero-pilot-30-v{VERSION}.apkg", total=total, timestamp=timestamp
    )
    return [full, pilot]
