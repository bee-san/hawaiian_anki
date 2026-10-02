"""Package builder tests.

- The same inputs and timestamp give a byte-identical package.
- The audio path works end to end: v1.0.0 ships no recordings, so a generated fixture
  stands in for a licensed human recording. It must be packaged, resolve, decode, and
  render on the answer side only, with the "human recording" labels and credit.
"""

import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

from haw_deck import build, media, package_check
from haw_deck import entries as E

FIXED_TS = 1790000000.0


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_build_is_reproducible(tmp_path):
    items = E.load_entries()
    a = build.build_package(items, tmp_path / "a.apkg", total=len(items), timestamp=FIXED_TS)
    b = build.build_package(items, tmp_path / "b.apkg", total=len(items), timestamp=FIXED_TS)
    assert a.sha256 == b.sha256 == _sha(tmp_path / "a.apkg")


def test_guids_are_stable_and_keyed():
    assert build.note_guid("aloha") == build.note_guid("aloha")
    assert build.note_guid("aloha") != build.note_guid("mahalo")


@pytest.fixture()
def fixture_recording(tmp_path, monkeypatch):
    ffmpeg = media.tool("ffmpeg")
    if not ffmpeg:
        pytest.skip("ffmpeg not available")
    media_dir = tmp_path / "media"
    media_dir.mkdir()
    word = media_dir / "haw_aloha_word_test.mp3"
    sentence = media_dir / "haw_aloha_sentence_test.mp3"
    for out, secs in ((word, 1), (sentence, 2)):
        subprocess.run([ffmpeg, "-v", "error", "-f", "lavfi", "-i", f"sine=frequency=330:duration={secs}",
                        "-ac", "1", str(out)], check=True, timeout=60)
    manifest = {"shipped": [], "rejected": []}
    for role, path in (("word", word), ("sentence", sentence)):
        manifest["shipped"].append({
            "key": "aloha", "role": role, "file": path.name, "spoken_text": "aloha", "speaker": "Test Speaker",
            "speaker_level": "native", "licence": "CC0", "source_url": "https://example.org/test",
            "retrieved": "2026-10-02", "sha256": _sha(path),
        })
    monkeypatch.setattr(media, "MEDIA_DIR", media_dir)
    monkeypatch.setattr(media, "load_manifest", lambda path=None: manifest)
    return manifest


def test_audio_path_end_to_end(tmp_path, fixture_recording):
    assert media.validate_manifest(fixture_recording)["errors"] == []
    items = E.load_entries()[:2]
    dest = tmp_path / "audio-test.apkg"
    build.build_package(items, dest, total=1500, timestamp=FIXED_TS)
    report = package_check.check(dest, 2)
    assert report["ok"], report["errors"]
    assert "haw_aloha_word_test.mp3" in report["media_files"]

    anki = pytest.importorskip("anki.collection")
    from anki import import_export_pb2 as ie

    tmpdir = Path(tempfile.mkdtemp())
    try:
        col = anki.Collection(str(tmpdir / "c.anki2"))
        col.import_anki_package(ie.ImportAnkiPackageRequest(
            package_path=str(dest),
            options=ie.ImportAnkiPackageOptions(merge_notetypes=True, with_scheduling=True, with_deck_configs=True)))
        nid = col.find_notes("Key:aloha")[0]
        card = col.get_card(col.find_cards(f"nid:{nid}")[0])
        out = card.render_output(reload=True)
        assert len(out.question_av_tags) == 0, "audio must not play before the answer"
        assert len(out.answer_av_tags) == 2
        assert "Word · human recording" in out.answer_text
        assert "Sentence · human recording" in out.answer_text
        assert "Test Speaker (CC0)" in out.answer_text
        other = col.get_card(col.find_cards("Key:mahalo")[0]).render_output(reload=True)
        assert "· human recording" not in other.answer_text and len(other.answer_av_tags) == 0
        assert "Audio: none yet" in other.answer_text
        col.close()
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
