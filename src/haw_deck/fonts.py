"""Subset the bundled OFL fonts to the characters the deck needs, as WOFF2.

Source TTFs (Noto Serif / Noto Sans, SIL OFL 1.1) are downloaded once into a cache;
the subset files are committed under fonts/ and bundled into the package with a "_"
prefix so Anki's media check keeps them.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FONT_DIR = ROOT / "fonts"
CACHE = Path("/tmp/haw_fonts")
BASE_URL = "https://raw.githubusercontent.com/notofonts/notofonts.github.io/main/fonts/"

FONTS = {
    "_haw_serif_regular.woff2": "NotoSerif/hinted/ttf/NotoSerif-Regular.ttf",
    "_haw_serif_bold.woff2": "NotoSerif/hinted/ttf/NotoSerif-Bold.ttf",
    "_haw_serif_italic.woff2": "NotoSerif/hinted/ttf/NotoSerif-Italic.ttf",
    "_haw_sans_regular.woff2": "NotoSans/hinted/ttf/NotoSans-Regular.ttf",
    "_haw_sans_bold.woff2": "NotoSans/hinted/ttf/NotoSans-Bold.ttf",
}

# Basic Latin, Latin-1, Latin Extended-A (all kahakō vowels), ʻokina, punctuation.
UNICODE_RANGES = [
    (0x0020, 0x007E),
    (0x00A0, 0x00FF),
    (0x0100, 0x017F),
    (0x02BB, 0x02BB),
    (0x2010, 0x2027),
    (0x2030, 0x203A),
    (0x2190, 0x2193),
]
REQUIRED = "\u02bbāēīōūĀĒĪŌŪ"


def codepoints() -> list[int]:
    out: list[int] = []
    for lo, hi in UNICODE_RANGES:
        out.extend(range(lo, hi + 1))
    return out


def _source(rel: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / Path(rel).name
    if not path.exists():
        with urllib.request.urlopen(BASE_URL + rel, timeout=60) as resp:  # noqa: S310 (fixed https URL)
            path.write_bytes(resp.read())
    return path


def build_fonts() -> list[Path]:
    from fontTools import subset

    FONT_DIR.mkdir(exist_ok=True)
    written = []
    for out_name, rel in FONTS.items():
        src = _source(rel)
        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = ["kern", "liga", "mark", "mkmk", "ccmp", "locl"]
        options.name_IDs = ["*"]
        options.notdef_outline = True
        font = subset.load_font(str(src), options)
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=codepoints())
        subsetter.subset(font)
        out = FONT_DIR / out_name
        subset.save_font(font, str(out), options)
        written.append(out)
    return written


def missing_glyphs(path: Path, chars: str = REQUIRED) -> list[str]:
    """Characters from `chars` that the font cannot display."""
    from fontTools.ttLib import TTFont

    cmap = TTFont(str(path)).getBestCmap()
    return [c for c in chars if ord(c) not in cmap]


def font_files() -> list[Path]:
    return [FONT_DIR / name for name in FONTS]
