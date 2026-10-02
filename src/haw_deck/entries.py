"""Load the canonical curriculum data from data/entries/*.txt.

One entry per line, ten fields separated by "|":

    key | headword | pos | meaning | forms | example | translation | note | more | tags

- key:         stable ASCII identifier (GUID source); never reused.
- headword:    Hawaiian, modern orthography. "ke … nei" marks a split construction.
- pos:         part-of-speech code (see POS_NAMES); nouns may force an article: "n:ke".
- meaning:     primary English meaning (the answer).
- forms:       extra Hawaiian forms this entry introduces, comma-separated (may be empty).
- example:     Hawaiian sentence; the target is wrapped in {braces}.
- translation: English translation of the example.
- note:        one concise usage note. Hawaiian inside English is written *like this*.
- more:        secondary senses and extra detail (may be empty).
- tags:        space-separated topic tags.

Lines starting with "#" and blank lines are ignored. Teaching position is the order of
entries across files sorted by name.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import ortho

ROOT = Path(__file__).resolve().parents[2]
ENTRIES_DIR = ROOT / "data" / "entries"
NAMES_FILE = ROOT / "data" / "names.tsv"

N_FIELDS = 10
SPLIT_MARK = " … "

POS_NAMES = {
    "n": "noun",
    "loc": "location word",
    "v": "verb",
    "vi": "verb",
    "vt": "verb",
    "vs": "stative verb",
    "pron": "pronoun",
    "poss": "possessive",
    "dem": "demonstrative",
    "art": "article",
    "part": "particle",
    "prep": "preposition",
    "conj": "conjunction",
    "interj": "interjection",
    "q": "question word",
    "num": "number",
    "adv": "adverb",
    "dir": "directional",
    "phrase": "expression",
    "gram": "grammar",
}

_TARGET_RE = re.compile(r"\{([^{}]+)\}")
_HAW_SPAN_RE = re.compile(r"\*([^*]+)\*")


@dataclass
class Entry:
    key: str
    headword: str
    pos: str
    meaning: str
    forms: list[str]
    example: str
    translation: str
    note: str
    more: str
    tags: list[str]
    position: int = 0
    source: str = ""
    article_override: str | None = None
    raw_pos: str = ""

    @property
    def pos_code(self) -> str:
        return self.pos

    @property
    def pos_name(self) -> str:
        return POS_NAMES.get(self.pos, self.pos)

    @property
    def is_split(self) -> bool:
        return SPLIT_MARK in self.headword

    @property
    def parts(self) -> list[str]:
        """Pieces of a split construction (ke … nei -> ['ke', 'nei'])."""
        return [p.strip() for p in self.headword.split(SPLIT_MARK)] if self.is_split else [self.headword]

    @property
    def is_multiword(self) -> bool:
        return not self.is_split and " " in self.headword

    @property
    def example_plain(self) -> str:
        return _TARGET_RE.sub(lambda m: m.group(1), self.example)

    @property
    def targets(self) -> list[str]:
        return _TARGET_RE.findall(self.example)

    @property
    def article(self) -> str | None:
        if self.pos != "n":
            return None
        if self.article_override == "-":
            return None
        if self.article_override:
            return self.article_override
        return ortho.ke_article(self.headword)

    @property
    def stage(self) -> int:
        p = self.position
        return 1 if p <= 100 else 2 if p <= 500 else 3 if p <= 1000 else 4


def haw_spans(text: str) -> list[str]:
    """Hawaiian words marked *like this* inside English text."""
    return _HAW_SPAN_RE.findall(text)


def render_english(text: str) -> str:
    """Escape English text and turn *Hawaiian* spans into language-tagged italics."""
    escaped = html.escape(text, quote=False)
    return _HAW_SPAN_RE.sub(lambda m: f'<i lang="haw" class="hw">{m.group(1)}</i>', escaped)


def render_example(example: str) -> str:
    """Escape the example and highlight {target} spans (bold, underlined, coloured)."""
    escaped = html.escape(example, quote=False)
    return _TARGET_RE.sub(lambda m: f'<b class="hl"><u>{m.group(1)}</u></b>', escaped)


class EntryFormatError(ValueError):
    pass


def parse_line(line: str, source: str) -> Entry:
    parts = [p.strip() for p in line.split("|")]
    if len(parts) != N_FIELDS:
        raise EntryFormatError(f"{source}: expected {N_FIELDS} fields, found {len(parts)}: {line[:80]!r}")
    key, headword, pos, meaning, forms, example, translation, note, more, tags = parts
    article_override = None
    raw_pos = pos
    if ":" in pos:
        pos, article_override = pos.split(":", 1)
    return Entry(
        key=key,
        headword=headword,
        pos=pos,
        meaning=meaning,
        forms=[f.strip() for f in forms.split(",") if f.strip()],
        example=example,
        translation=translation,
        note=note,
        more=more,
        tags=tags.split(),
        source=source,
        article_override=article_override,
        raw_pos=raw_pos,
    )


def load_entries(directory: Path = ENTRIES_DIR) -> list[Entry]:
    entries: list[Entry] = []
    for path in sorted(directory.glob("*.txt")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            entries.append(parse_line(line, f"{path.name}:{lineno}"))
    for i, entry in enumerate(entries, 1):
        entry.position = i
    return entries


@dataclass
class Name:
    name: str
    kind: str
    gloss: str


def load_names(path: Path = NAMES_FILE) -> list[Name]:
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, kind, gloss = [p.strip() for p in line.split("\t")]
        names.append(Name(name, kind, gloss))
    return names
