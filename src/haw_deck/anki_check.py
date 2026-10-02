"""Import the built packages into throwaway collections with Anki's own backend.

Checks (README section 11, "Package and Anki behaviour"):
- note/card counts, deck name, note type, new-card order;
- every card renders without template errors;
- the preset that actually landed after import;
- re-importing creates no duplicates;
- a corrected rebuild updates the note in place and keeps scheduling;
- importing the full deck over the pilot adds exactly the remaining notes and keeps the pilot's review history.

Runs on the host with anki 24.11, and in a Debian container with the current anki release
(see `haw-deck check-anki --docker`).
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ERROR_MARKERS = ("{{", "}}", "Unknown field", "Template error", "template error", "is blank", "No cards", "Error:")


def _anki():
    from anki import import_export_pb2 as ie
    from anki.collection import Collection

    return Collection, ie


def _options(ie, *, update_notes: int = 0) -> object:
    return ie.ImportAnkiPackageOptions(
        merge_notetypes=True,
        update_notes=update_notes,
        update_notetypes=0,
        with_scheduling=True,
        with_deck_configs=True,
    )


def _import(col, ie, path: Path, **kw):
    req = ie.ImportAnkiPackageRequest(package_path=str(path), options=_options(ie, **kw))
    out = col.import_anki_package(req)
    log = out.log
    return {
        "new": len(log.new), "updated": len(log.updated), "duplicate": len(log.duplicate),
        "conflicting": len(log.conflicting), "first_field_match": len(log.first_field_match),
        "missing_notetype": len(log.missing_notetype), "found_notes": log.found_notes,
    }


def _deck_state(col, deck_name: str) -> dict:
    did = col.decks.id_for_name(deck_name)
    if not did:
        return {"deck_found": False}
    conf = col.decks.config_dict_for_deck_id(did)
    cids = col.find_cards(f'"deck:{deck_name}"')
    cards = [col.get_card(c) for c in cids]
    new_cards = sorted((c for c in cards if c.type == 0), key=lambda c: (c.due, c.id))
    positions = [int(c.note()["Position"]) for c in new_cards]
    notetypes = sorted({c.note().note_type()["name"] for c in cards})
    return {
        "deck_found": True,
        "deck_id": did,
        "cards": len(cards),
        "notes": len({c.nid for c in cards}),
        "note_types": notetypes,
        "new_cards": len(new_cards),
        "new_order_matches_position": positions == sorted(positions),
        "first_new_positions": positions[:5],
        "preset": {
            "name": conf.get("name"),
            "new_per_day": conf.get("new", {}).get("perDay"),
            "reviews_per_day": conf.get("rev", {}).get("perDay"),
            "learning_steps": conf.get("new", {}).get("delays"),
            "new_mix": conf.get("newMix"),
            "new_gather_priority": conf.get("newGatherPriority"),
            "new_sort_order": conf.get("newSortOrder"),
            "desired_retention": conf.get("desiredRetention"),
        },
    }


def _render_all(col, deck_name: str, collect_html: bool) -> tuple[list[str], list[dict]]:
    problems = []
    rendered = []
    for cid in col.find_cards(f'"deck:{deck_name}"'):
        card = col.get_card(cid)
        out = card.render_output(reload=True)
        q, a = out.question_and_style(), out.answer_and_style()
        note = card.note()
        for side, text in (("front", out.question_text), ("back", out.answer_text)):
            for marker in ERROR_MARKERS:
                if marker in text:
                    problems.append(f"{note['Key']}: {side} contains {marker!r}")
            if note["Hawaiian"] not in text:
                problems.append(f"{note['Key']}: {side} does not show the headword")
        if collect_html:
            rendered.append({"key": note["Key"], "position": int(note["Position"]), "question": q, "answer": a})
    return problems, rendered


def _answer_first_card(col, deck_name: str) -> dict:
    did = col.decks.id_for_name(deck_name)
    col.decks.select(did)
    queued = col.sched.get_queued_cards(fetch_limit=1)
    qc = queued.cards[0]
    card = col.get_card(qc.card.id)
    card.start_timer()
    from anki.scheduler.v3 import CardAnswer

    for _ in range(4):  # Good through the learning steps until the card becomes a review card
        card.start_timer()
        states = col._backend.get_scheduling_states(card.id)
        col.sched.answer_card(col.sched.build_answer(card=card, states=states, rating=CardAnswer.GOOD))
        card = col.get_card(card.id)
        if card.type == 2:
            break
    revlog = col.db.scalar("select count() from revlog where cid = ?", card.id)
    return {"card_id": card.id, "note_key": card.note()["Key"], "type": card.type, "ivl": card.ivl,
            "due": card.due, "revlog": revlog}


def run(full: Path, pilot: Path, updated: Path | None, deck_name: str, expected_full: int, expected_pilot: int,
        rendered_out: Path | None = None) -> dict:
    import anki.buildinfo

    Collection, ie = _anki()
    report: dict = {"anki_version": anki.buildinfo.version, "python": sys.version.split()[0], "checks": {}}
    errors: list[str] = []
    tmp = Path(tempfile.mkdtemp(prefix="haw-anki-"))
    try:
        # 1. full package into an empty collection
        col = Collection(str(tmp / "a.anki2"))
        report["import_full"] = _import(col, ie, full)
        state = _deck_state(col, deck_name)
        report["full_state"] = state
        if state.get("notes") != expected_full or state.get("cards") != expected_full:
            errors.append(f"full import: expected {expected_full} notes/cards, got {state.get('notes')}/{state.get('cards')}")
        if not state.get("new_order_matches_position"):
            errors.append("full import: new-card order does not follow teaching position")
        if state.get("note_types") != ["Hawaiian From Zero (recognition)"]:
            errors.append(f"full import: unexpected note types {state.get('note_types')}")
        problems, rendered = _render_all(col, deck_name, rendered_out is not None)
        report["render_problems"] = problems[:50]
        report["cards_rendered"] = len(rendered) if rendered_out else state.get("cards")
        errors += problems[:50]
        if rendered_out:
            rendered.sort(key=lambda r: r["position"])
            rendered_out.parent.mkdir(parents=True, exist_ok=True)
            rendered_out.write_text(json.dumps(rendered, ensure_ascii=False), encoding="utf-8")
        # 2. re-import the same package: nothing new
        report["reimport_full"] = _import(col, ie, full)
        after = _deck_state(col, deck_name)
        if after.get("notes") != expected_full or report["reimport_full"]["new"] != 0:
            errors.append(f"re-import created notes: {report['reimport_full']}")
        # 3. corrected rebuild updates in place and keeps scheduling
        if updated:
            reviewed = _answer_first_card(col, deck_name)
            key = reviewed["note_key"]
            nid_before = col.get_card(reviewed["card_id"]).nid
            report["reviewed_before_update"] = reviewed
            report["import_updated"] = _import(col, ie, updated)
            card = col.get_card(reviewed["card_id"])
            note = card.note()
            report["after_update"] = {
                "same_note_id": card.nid == nid_before,
                "note_key": note["Key"],
                "meaning_now": note["Meaning"],
                "type": card.type, "ivl": card.ivl, "due": card.due,
                "revlog": col.db.scalar("select count() from revlog where cid = ?", card.id),
                "notes_in_deck": _deck_state(col, deck_name).get("notes"),
            }
            au = report["after_update"]
            if not au["same_note_id"] or au["note_key"] != key:
                errors.append("update: note was not updated in place")
            if "[updated]" not in au["meaning_now"]:
                errors.append("update: corrected field did not arrive")
            if (au["type"], au["ivl"], au["due"], au["revlog"]) != (reviewed["type"], reviewed["ivl"], reviewed["due"], reviewed["revlog"]):
                errors.append("update: scheduling changed")
            if au["notes_in_deck"] != expected_full:
                errors.append("update: note count changed")
        col.close()

        # 4. pilot first, review one card, then the full deck
        col = Collection(str(tmp / "b.anki2"))
        report["import_pilot"] = _import(col, ie, pilot)
        ps = _deck_state(col, deck_name)
        report["pilot_state"] = {k: ps.get(k) for k in ("notes", "cards", "new_order_matches_position")}
        if ps.get("notes") != expected_pilot:
            errors.append(f"pilot import: expected {expected_pilot} notes, got {ps.get('notes')}")
        reviewed = _answer_first_card(col, deck_name)
        report["pilot_reviewed"] = reviewed
        report["import_full_over_pilot"] = _import(col, ie, full)
        fs = _deck_state(col, deck_name)
        card = col.get_card(reviewed["card_id"])
        report["full_over_pilot_state"] = {
            "notes": fs.get("notes"), "added": report["import_full_over_pilot"]["new"],
            "reviewed_card_kept": (card.type, card.ivl, card.due) == (reviewed["type"], reviewed["ivl"], reviewed["due"]),
            "revlog_kept": col.db.scalar("select count() from revlog where cid = ?", card.id) == reviewed["revlog"],
        }
        fop = report["full_over_pilot_state"]
        if fop["notes"] != expected_full or fop["added"] != expected_full - expected_pilot:
            errors.append(f"full over pilot: expected {expected_full - expected_pilot} added, got {fop}")
        if not (fop["reviewed_card_kept"] and fop["revlog_kept"]):
            errors.append("full over pilot: pilot review history was not kept")
        col.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    report["errors"] = errors
    report["ok"] = not errors
    return report


if __name__ == "__main__":  # used inside the Docker check
    args = json.loads(sys.argv[1])
    result = run(Path(args["full"]), Path(args["pilot"]), Path(args["updated"]) if args.get("updated") else None,
                 args["deck_name"], args["expected_full"], args["expected_pilot"])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)
