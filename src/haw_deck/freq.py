"""Folded corpus ranks from the vendored CC0 frequency list (dohliam/hawaiian-corpus).

Most corpus texts omit ʻokina and kahakō, so counts are merged on the folded form
(ʻōlelo, olelo, ōlelo -> olelo). Folding also merges distinct words (kau, kaʻu, kāu),
so a rank is a selection signal, not a statement about one particular word.
"""

from __future__ import annotations

import collections
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import ortho

ROOT = Path(__file__).resolve().parents[2]
FREQ_FILE = ROOT / "data" / "frequency" / "freqlist_haw.txt"


@dataclass(frozen=True)
class FoldedType:
    folded: str
    rank: int
    count: int
    forms: tuple[tuple[str, int], ...]  # (spelling, count), most frequent first


@lru_cache(maxsize=1)
def folded_table(path: Path = FREQ_FILE) -> dict[str, FoldedType]:
    totals: collections.Counter[str] = collections.Counter()
    forms: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 2 or not parts[0].isdigit():
                continue
            count, word = int(parts[0]), ortho.normalise_input(parts[1]).lower()
            key = ortho.fold(word)
            if not key:
                continue
            totals[key] += count
            forms[key][word] += count
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        key: FoldedType(key, rank, count, tuple(forms[key].most_common()))
        for rank, (key, count) in enumerate(ranked, 1)
    }


def total_tokens() -> int:
    return sum(t.count for t in folded_table().values())


def rank_of(headword: str) -> int | None:
    """Folded rank of a single-word headword, or None for multi-word entries / unseen words."""
    if " " in headword:
        return None
    entry = folded_table().get(ortho.fold(headword))
    return entry.rank if entry else None


def exact_count(word: str) -> int:
    """Corpus count of this exact spelling (marks included), case-insensitive."""
    low = ortho.lower(word)
    entry = folded_table().get(ortho.fold(low))
    if not entry:
        return 0
    return sum(c for w, c in entry.forms if w == low)


def stopwords(n: int = 60) -> set[str]:
    """The n most frequent folded types, used to ignore function-word-only overlaps."""
    return {t.folded for t in folded_table().values() if t.rank <= n}


def write_ranks(out: Path, limit: int = 5000) -> None:
    """Write the top folded types with their attested spellings (data/frequency/folded_ranks.tsv)."""
    table = sorted(folded_table().values(), key=lambda t: t.rank)[:limit]
    total = total_tokens()
    lines = ["rank\tfolded\tcount\tshare_pct\tspellings"]
    for t in table:
        spellings = " ".join(f"{w}:{c}" for w, c in t.forms[:6])
        lines.append(f"{t.rank}\t{t.folded}\t{t.count}\t{100 * t.count / total:.4f}\t{spellings}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
