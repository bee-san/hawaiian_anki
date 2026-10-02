"""Static checks on a built .apkg (no Anki needed)."""

from __future__ import annotations

import json
import re
import sqlite3
import tempfile
import zipfile
from pathlib import Path

from . import build, fonts


def check(path: Path, expected_notes: int) -> dict:
    errors: list[str] = []
    out: dict = {"package": path.name, "bytes": path.stat().st_size}
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        out["zip_test"] = "ok" if bad is None else f"bad member {bad}"
        if bad is not None:
            errors.append(f"zip test failed at {bad}")
        names = set(z.namelist())
        media_map = json.loads(z.read("media"))
        out["media_files"] = sorted(media_map.values())
        for idx in media_map:
            if idx not in names:
                errors.append(f"media index {idx} missing from zip")
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "c.anki2"
            db.write_bytes(z.read("collection.anki2"))
            for idx, name in media_map.items():
                if name.endswith(".woff2"):
                    fpath = Path(tmp) / name
                    fpath.write_bytes(z.read(idx))
                    missing = fonts.missing_glyphs(fpath)
                    if missing:
                        errors.append(f"{name}: missing glyphs {missing}")
            conn = sqlite3.connect(db)
            integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
            out["sqlite_integrity"] = integrity
            if integrity != "ok":
                errors.append(f"sqlite integrity: {integrity}")
            notes = conn.execute("SELECT id, guid, mid, flds, tags FROM notes").fetchall()
            cards = conn.execute("SELECT id, nid, did, ord, type, queue, due FROM cards").fetchall()
            out["notes"], out["cards"] = len(notes), len(cards)
            if len(notes) != expected_notes or len(cards) != expected_notes:
                errors.append(f"expected {expected_notes} notes and cards, found {len(notes)}/{len(cards)}")
            guids = [n[1] for n in notes]
            if len(set(guids)) != len(guids):
                errors.append("duplicate GUIDs")
            models = json.loads(conn.execute("SELECT models FROM col").fetchone()[0])
            model = models.get(str(build.MODEL_ID))
            if not model:
                errors.append("note type missing")
            else:
                fields = [f["name"] for f in model["flds"]]
                out["fields"] = fields
                if fields != build.FIELDS:
                    errors.append(f"unexpected fields {fields}")
                css = model["css"]
                for name in media_map.values():
                    if name.endswith(".woff2") and name not in css:
                        errors.append(f"font {name} bundled but not referenced by CSS")
                for ref in re.findall(r'url\("([^"]+)"\)', css):
                    if ref not in media_map.values():
                        errors.append(f"CSS references {ref} which is not in the package")
            decks = json.loads(conn.execute("SELECT decks FROM col").fetchone()[0])
            deck = decks.get(str(build.DECK_ID))
            dconf = json.loads(conn.execute("SELECT dconf FROM col").fetchone()[0])
            out["deck_name"] = deck and deck["name"]
            out["preset_in_package"] = dconf.get(str(build.PRESET_ID), {}).get("name")
            if not deck or deck["conf"] != build.PRESET_ID:
                errors.append("deck is not attached to the dedicated preset")
            # required fields non-empty, sound references resolve
            idx_req = [build.FIELDS.index(f) for f in build.REQUIRED_FIELDS]
            for nid, guid, mid, flds, tags in notes:
                values = flds.split("\x1f")
                for i in idx_req:
                    if not values[i].strip():
                        errors.append(f"note {values[0]}: empty required field {build.FIELDS[i]}")
                for snd in re.findall(r"\[sound:([^\]]+)\]", flds):
                    if snd not in media_map.values():
                        errors.append(f"note {values[0]}: sound {snd} not in package")
            dues = sorted(c[6] for c in cards)
            out["due_numbers_unique"] = len(set(dues)) == len(dues)
            if dues != list(range(1, len(cards) + 1)):
                errors.append("new-card due numbers are not 1..N")
            conn.close()
    out["errors"] = errors
    out["ok"] = not errors
    return out
