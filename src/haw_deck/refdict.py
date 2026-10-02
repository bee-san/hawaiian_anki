"""Reference dictionaries, used only to *verify* the deck (never copied into it).

The dictionaries are © University of Hawaiʻi Press (Pukui-Elbert 1986, Māmaka Kaiao).
They are not committed to this repository. Point HAW_REFERENCE_DIR at the
`dictionaries/` directory of a clone of bee-san/awesome-hawaiian-language.
"""

from __future__ import annotations

import csv
import html
import os
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import ortho

ROOT = Path(__file__).resolve().parents[2]
_CANDIDATES = [
    os.environ.get("HAW_REFERENCE_DIR", ""),
    str(ROOT.parent / "awesome-hawaiian-language" / "dictionaries"),
    "/tmp/haw_awesome/dictionaries",
]

FILES = {
    "Pukui-Elbert 1986": "Pukui-Elbert-1986/Pukui-Elbert-1986-Deduped.csv",
    "Māmaka Kaiao 2003": "Māmaka-Kaiao-2003/Māmaka-Kaiao-2003+.csv",
    "Combined Hawaiian Dictionary": "combined_dict/Combined-Hawaiian-Dictionary-2020-Mitch-Cleaned.csv",
}


def reference_dir() -> Path | None:
    for candidate in _CANDIDATES:
        if candidate and (Path(candidate) / FILES["Pukui-Elbert 1986"]).exists():
            return Path(candidate)
    return None


def _clean_headword(raw: str) -> list[str]:
    word = ortho.normalise_input(raw).strip().lower().replace(".", "")
    variants = {word, word.replace("-", ""), word.replace("-", " ")}
    return [v.strip() for v in variants if v.strip()]


def _strip_html(text: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(text)


@dataclass
class Reference:
    directory: Path
    headwords: dict[str, set[str]] = field(default_factory=dict)  # word -> dictionaries
    ke_marked: set[str] = field(default_factory=set)
    definition_text: str = ""  # all definition text, for overlap checks

    def has(self, word: str) -> bool:
        return ortho.lower(word) in self.headwords

    def sources(self, word: str) -> set[str]:
        return self.headwords.get(ortho.lower(word), set())


@lru_cache(maxsize=1)
def load() -> Reference | None:
    directory = reference_dir()
    if directory is None:
        return None
    ref = Reference(directory)
    chunks = []
    for name, rel in FILES.items():
        path = directory / rel
        if not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.reader(handle):
                if not row or not row[0].strip():
                    continue
                for variant in _clean_headword(row[0]):
                    ref.headwords.setdefault(variant, set()).add(name)
                body = _strip_html(" ".join(row[1:]))
                chunks.append(body)
                if name == "Pukui-Elbert 1986" and re.search(r"\(preceded by ke\)|Preceded by ke\.", body):
                    if not re.search(r"(sometimes|formerly|occasionally|often|commonly) preceded by ke", body):
                        for variant in _clean_headword(row[0]):
                            ref.ke_marked.add(variant)
    ref.definition_text = ortho.normalise_input("\n".join(chunks))
    return ref
