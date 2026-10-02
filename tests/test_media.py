"""The audio check must accept a valid file and reject broken ones.

v1.0.0 ships zero recordings, so these fixtures (generated at test time, never packaged)
prove the ffprobe/ffmpeg validation actually works.
"""

import json
import subprocess

import pytest

from haw_deck import media

FFMPEG = media.tool("ffmpeg")
pytestmark = pytest.mark.skipif(not FFMPEG or not media.tool("ffprobe"), reason="ffmpeg/ffprobe not available")


@pytest.fixture()
def fixtures(tmp_path):
    good = tmp_path / "good.mp3"
    subprocess.run(
        [FFMPEG, "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=1", "-ac", "1", str(good)],
        check=True, timeout=60,
    )
    truncated = tmp_path / "truncated.mp3"
    data = good.read_bytes()
    truncated.write_bytes(data[: len(data) // 3] + b"\x00garbage" * 50)
    empty = tmp_path / "empty.mp3"
    empty.write_bytes(b"")
    html = tmp_path / "error-page.mp3"
    html.write_text("<html><body>403 Forbidden</body></html>")
    return {"good": good, "truncated": truncated, "empty": empty, "html": html}


def test_valid_file_passes(fixtures):
    res = media.check_file(fixtures["good"])
    assert res.ok, res.error
    assert 0.9 < res.duration < 1.2
    assert res.sha256 and len(res.sha256) == 64


@pytest.mark.parametrize("name", ["empty", "html", "truncated"])
def test_broken_files_fail(fixtures, name):
    res = media.check_file(fixtures[name])
    assert not res.ok, f"{name} should be rejected"


def test_missing_file_fails(tmp_path):
    assert not media.check_file(tmp_path / "nope.mp3").ok


def test_manifest_validation(fixtures, monkeypatch, tmp_path):
    monkeypatch.setattr(media, "MEDIA_DIR", fixtures["good"].parent)
    good = media.check_file(fixtures["good"])
    entry = {
        "key": "aloha", "role": "word", "file": "good.mp3", "spoken_text": "aloha", "speaker": "test",
        "speaker_level": "native", "licence": "CC0", "source_url": "https://example.org", "retrieved": "2026-10-02",
        "sha256": good.sha256,
    }
    ok = media.validate_manifest({"shipped": [entry], "rejected": []})
    assert ok["errors"] == []
    bad = media.validate_manifest({"shipped": [dict(entry, file="truncated.mp3")], "rejected": []})
    assert bad["errors"]
    wrong_sum = media.validate_manifest({"shipped": [dict(entry, sha256="0" * 64)], "rejected": []})
    assert any("checksum" in e for e in wrong_sum["errors"])


def test_real_manifest_ships_nothing_and_lists_rejections():
    manifest = media.load_manifest()
    assert manifest["shipped"] == []
    assert manifest["coverage"] == {"notes": 1500, "word_recordings": 0, "sentence_recordings": 0}
    assert len(manifest["rejected"]) >= 20
    assert all(r["reason"] for r in manifest["rejected"])
    assert media.validate_manifest()["errors"] == []


def test_audio_for_unrecorded_note_is_empty():
    audio = media.audio_for("aloha", media.load_manifest())
    assert audio.files == [] and audio.word_field == "" and audio.sentence_field == ""
    assert "none yet" in audio.status_line
    json.dumps(audio.__dict__, default=str)
