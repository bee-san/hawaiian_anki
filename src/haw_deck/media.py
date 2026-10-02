"""Audio policy, media manifest, and decode validation.

Policy (README section 7): human recordings only, from a native or self-declared fluent /
"good level" speaker, exactly matching the card text, under a licence that allows
packaging. No TTS of any language. v1.0.0 ships zero recordings because none qualified.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "media" / "manifest.json"
MEDIA_DIR = ROOT / "media" / "files"

NO_AUDIO_LINE = "Audio: none yet (no licensed human recording of a fluent speaker was available)"


@dataclass
class NoteAudio:
    files: list[Path] = field(default_factory=list)
    word_field: str = ""
    sentence_field: str = ""
    credit_field: str = ""
    status_line: str = NO_AUDIO_LINE


def load_manifest(path: Path = MANIFEST) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def audio_for(key: str, manifest: dict) -> NoteAudio:
    items = [m for m in manifest.get("shipped", []) if m["key"] == key]
    if not items:
        return NoteAudio()
    out = NoteAudio()
    credits = []
    for m in items:
        path = MEDIA_DIR / m["file"]
        out.files.append(path)
        tag = f"[sound:{m['file']}]"
        if m["role"] == "word":
            out.word_field = tag
        elif m["role"] == "sentence":
            out.sentence_field = tag
        credits.append(f"{m['role'].capitalize()}: {m['speaker']} ({m['licence']}), {m['source_url']}")
    out.credit_field = "Human recording · " + " · ".join(credits)
    out.status_line = "Audio: human recording (see credit above)"
    return out


def tool(name: str) -> str | None:
    env = os.environ.get(f"HAW_{name.upper()}")
    if env and Path(env).exists():
        return env
    found = shutil.which(name)
    if found:
        return found
    fallback = Path("/tmp/haw_tools") / name
    return str(fallback) if fallback.exists() else None


@dataclass
class DecodeResult:
    path: str
    ok: bool
    duration: float | None
    codec: str | None
    sha256: str | None
    error: str = ""


def check_file(path: Path) -> DecodeResult:
    """Probe and fully decode one audio file with ffprobe and ffmpeg."""
    ffprobe, ffmpeg = tool("ffprobe"), tool("ffmpeg")
    if not ffprobe or not ffmpeg:
        return DecodeResult(str(path), False, None, None, None, "ffprobe/ffmpeg not found")
    if not path.exists() or path.stat().st_size == 0:
        return DecodeResult(str(path), False, None, None, None, "missing or empty file")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    probe = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration:stream=codec_name,codec_type",
         "-of", "json", str(path)],
        capture_output=True, text=True, timeout=60,
    )
    if probe.returncode != 0:
        return DecodeResult(str(path), False, None, None, digest, probe.stderr.strip()[:300] or "ffprobe failed")
    info = json.loads(probe.stdout or "{}")
    streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    duration = float(info.get("format", {}).get("duration") or 0)
    if not streams:
        return DecodeResult(str(path), False, duration, None, digest, "no audio stream")
    decode = subprocess.run(
        [ffmpeg, "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"],
        capture_output=True, text=True, timeout=120,
    )
    if decode.returncode != 0 or decode.stderr.strip():
        return DecodeResult(str(path), False, duration, streams[0].get("codec_name"), digest,
                            decode.stderr.strip()[:300] or "decode failed")
    if duration <= 0.1:
        return DecodeResult(str(path), False, duration, streams[0].get("codec_name"), digest, "too short")
    return DecodeResult(str(path), True, duration, streams[0].get("codec_name"), digest)


def validate_manifest(manifest: dict | None = None) -> dict:
    """Every shipped file exists, decodes fully, and matches its recorded checksum."""
    manifest = manifest if manifest is not None else load_manifest()
    results = []
    errors = []
    for m in manifest.get("shipped", []):
        res = check_file(MEDIA_DIR / m["file"])
        results.append(res.__dict__)
        if not res.ok:
            errors.append(f"{m['file']}: {res.error}")
        elif m.get("sha256") and m["sha256"] != res.sha256:
            errors.append(f"{m['file']}: checksum mismatch")
        for fld in ("key", "role", "spoken_text", "speaker", "speaker_level", "licence", "source_url", "retrieved"):
            if not m.get(fld):
                errors.append(f"{m.get('file')}: manifest field {fld} missing")
    return {"shipped": len(manifest.get("shipped", [])), "rejected": len(manifest.get("rejected", [])),
            "results": results, "errors": errors}
