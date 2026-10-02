"""Secondary frequency cross-check against Hawaiian Wikipedia (CC BY-SA 4.0).

Hawaiian Wikipedia is written in modern orthography (ʻokina and kahakō), unlike most of
the main corpus. Only derived word counts are kept (data/frequency/hawiki_counts.tsv), for
the spellings the deck actually uses; no article text is stored.

    haw-deck wiki-counts --dump /tmp/haw_wiki/hawwiki-latest-pages-articles.xml.bz2
"""

from __future__ import annotations

import bz2
import collections
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from . import entries as E
from . import ortho

ROOT = Path(__file__).resolve().parents[2]
COUNTS = ROOT / "data" / "frequency" / "hawiki_counts.tsv"

_RE_COMMENT = re.compile(r"<!--.*?-->", re.S)
_RE_REF = re.compile(r"<ref[^>/]*?>.*?</ref>|<ref[^>]*/>", re.S | re.I)
_RE_TAG = re.compile(r"<[^>]+>")
_RE_TABLE = re.compile(r"\{\|.*?\|\}", re.S)
_RE_FILE = re.compile(r"\[\[(?:File|Image|Kiʻi|Waihona|Category|Māhele):[^\]]*\]\]", re.I)
_RE_LINK = re.compile(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]")
_RE_EXT = re.compile(r"\[https?://\S+\s*([^\]]*)\]")
_RE_URL = re.compile(r"https?://\S+")


def _strip_templates(text: str) -> str:
    out, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith("{{", i):
            depth += 1
            i += 2
        elif text.startswith("}}", i) and depth:
            depth -= 1
            i += 2
        else:
            if not depth:
                out.append(text[i])
            i += 1
    return "".join(out)


def plain_text(wikitext: str) -> str:
    t = _RE_COMMENT.sub(" ", wikitext)
    t = _RE_REF.sub(" ", t)
    t = _RE_TABLE.sub(" ", t)
    t = _strip_templates(t)
    t = _RE_FILE.sub(" ", t)
    t = _RE_LINK.sub(r"\1", t)
    t = _RE_EXT.sub(r"\1", t)
    t = _RE_URL.sub(" ", t)
    t = _RE_TAG.sub(" ", t)
    t = t.replace("'''", "").replace("''", "")
    return t


def count_dump(dump: Path) -> tuple[collections.Counter, int, int]:
    counts: collections.Counter[str] = collections.Counter()
    pages = tokens = 0
    with bz2.open(dump, "rb") as handle:
        ns = title = None
        for _event, el in ET.iterparse(handle, events=("end",)):
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "ns":
                ns = el.text
            elif tag == "title":
                title = el.text
            elif tag == "text":
                text = el.text or ""
                if ns == "0" and not text.lstrip().lower().startswith("#redirect") and not text.lstrip().startswith("#HOʻOHULI"):
                    words = [ortho.lower(w) for w in ortho.tokens(ortho.normalise_input(plain_text(text)))]
                    counts.update(words)
                    tokens += len(words)
                    pages += 1
            elif tag == "page":
                el.clear()
    return counts, pages, tokens


def deck_words() -> set[str]:
    words: set[str] = set()
    for e in E.load_entries():
        for piece in (e.parts if e.is_split else [e.headword]) + e.forms:
            words.update(ortho.lower(t) for t in ortho.tokens(piece))
    return words


def write_counts(dump: Path, out: Path = COUNTS) -> dict:
    counts, pages, tokens = count_dump(dump)
    wanted = sorted(deck_words())
    lines = [
        "# Word counts derived from Hawaiian Wikipedia (https://haw.wikipedia.org/), CC BY-SA 4.0.",
        f"# Source dump: {dump.name}; {pages} articles (namespace 0, no redirects); {tokens} Hawaiian word tokens.",
        "# Only the spellings used by this deck are listed. word<TAB>count",
    ]
    lines += [f"{w}\t{counts.get(w, 0)}" for w in wanted]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"pages": pages, "tokens": tokens, "words_listed": len(wanted),
            "words_found": sum(1 for w in wanted if counts.get(w))}


def load_counts(path: Path = COUNTS) -> dict[str, int]:
    out = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        w, c = line.split("\t")
        out[w] = int(c)
    return out


def cross_check() -> dict:
    """How many single-word headwords appear in Wikipedia in exactly the deck's spelling."""
    counts = load_counts()
    if not counts:
        return {"run": False}
    single = [e for e in E.load_entries() if not e.is_multiword and not e.is_split]
    found = [e for e in single if counts.get(ortho.lower(e.headword), 0) > 0]
    missing = [e for e in single if counts.get(ortho.lower(e.headword), 0) == 0]
    return {
        "run": True,
        "single_word_headwords": len(single),
        "found_in_exact_spelling": len(found),
        "not_found": [{"position": e.position, "headword": e.headword} for e in missing],
    }
