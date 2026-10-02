"""Heuristic grammar lint for Hawaiian examples and notes.

These are patterns that are usually wrong in modern standard Hawaiian. Findings are
reported for human review (some may be false positives); `haw-deck lint` lists them.
"""

from __future__ import annotations

import re

from . import entries as E
from . import ortho

PRONOUNS = {"au", "wau", "ʻoe", "ia", "lākou", "mākou", "kākou", "ʻoukou", "lāua", "kāua", "māua", "ʻolua"}
DIRECTIONALS = {"mai", "aku", "iho", "aʻe", "akula", "maila", "ihola", "aʻela"}
O_POSS = {"koʻu", "kou", "kona", "ko"}
A_POSS = {"kaʻu", "kāu", "kāna", "kā"}
# Nouns whose possessive class is not in doubt for the common sense taught in this deck.
A_CLASS = {"keiki", "moʻopuna", "haumāna", "puke", "peni", "penikala", "pepa", "leka", "ʻai", "meaʻai",
           "kālā", "hana", "haʻawina", "mea pāʻani", "ipo", "kamaliʻi", "pēpē", "keiki hānai"}
O_CLASS = {"makua", "mākua", "makuahine", "makuakāne", "kupuna", "kūpuna", "kupunawahine", "kupunakāne",
           "kaikuaʻana", "kaikaina", "kaikunāne", "kaikuahine", "ʻohana", "inoa", "kino", "poʻo", "maka",
           "lima", "wāwae", "waha", "ihu", "pepeiao", "lauoho", "niho", "hale", "lumi", "kaʻa", "waʻa",
           "lole", "pāpale", "kāmaʻa", "pālule", "ʻāina", "kula", "kumu", "hoaaloha", "aliʻi", "akua",
           "manaʻo", "puʻuwai", "naʻau", "ʻāina hānau", "kūlanakauhale", "noho"}
KE_EXCEPTIONS = {"ʻano", "poʻo", "pā", "pihi"}
KA_BEFORE_K_EAO_OK = set()  # none known


def _tokens(text: str) -> list[str]:
    return [ortho.lower(t) for t in ortho.tokens(text)]


def lint_entry(e: E.Entry, person_names: set[str]) -> list[str]:
    out = []
    plain = e.example_plain
    toks = _tokens(plain)
    orig = ortho.tokens(plain)
    for i, (t, o) in enumerate(zip(toks, orig)):
        nxt = toks[i + 1] if i + 1 < len(toks) else ""
        nxt_o = orig[i + 1] if i + 1 < len(orig) else ""
        nxt2 = toks[i + 2] if i + 2 < len(toks) else ""
        # articles
        if t == "ka" and nxt and nxt[0] in "keao" and nxt not in KA_BEFORE_K_EAO_OK:
            out.append(f"article: 'ka {nxt}' (k/e/a/o words usually take ke)")
        if t == "ke" and nxt and nxt[0] not in "keaoāēō" and nxt not in KE_EXCEPTIONS and nxt not in PRONOUNS:
            # ke + verb is also a verb marker after hiki/pono … iā …, and ke … nei
            prev = toks[i - 1] if i else ""
            after_hiki = any(w in {"hiki", "pono", "makemake"} for w in toks[max(0, i - 4):i])
            if not (nxt2 == "nei" or toks[i + 3:i + 4] == ["nei"] or prev in PRONOUNS or prev in {"iaʻu"}
                    or (i >= 2 and toks[i - 2] == "iā") or after_hiki or nxt == "ʻoluʻolu"):
                out.append(f"article: 'ke {nxt}' (only k/e/a/o words and listed exceptions take ke)")
        # object marking
        if t == "i" and (nxt in PRONOUNS - {"ia"} or nxt_o in person_names):
            out.append(f"object: 'i {nxt_o}' (people and pronouns take iā)")
        if t == "iā" and nxt in {"ka", "ke", "nā", "kēia", "kēlā"}:
            out.append(f"object: 'iā {nxt}' (common nouns take i)")
        # possessive class
        if t in O_POSS or t in A_POSS:
            noun = nxt if nxt != "mau" else nxt2
            if t in O_POSS and noun in A_CLASS and t != "ko":
                out.append(f"possessive: '{t} {noun}' ({noun} is usually a-class)")
            if t in A_POSS and noun in O_CLASS and t != "kā":
                out.append(f"possessive: '{t} {noun}' ({noun} is usually o-class)")
        # directional after nei / ana, or after a name subject
        if t in {"nei", "ana"} and nxt in {"mai", "aku", "iho", "aʻe"} and i > 0:
            out.append(f"word order: '{t} {nxt}' (directionals go before nei/ana)")
        # ʻaʻole … i/e verb pronoun  -> pronoun should follow ʻaʻole
        if t == "ʻaʻole" and nxt in {"i", "e"} and i + 3 < len(toks) and toks[i + 3] in PRONOUNS - {"ia"}:
            out.append(f"negation: '{' '.join(orig[i:i + 4])}' (a pronoun subject goes right after ʻaʻole)")
    # same checks inside notes (Hawaiian spans)
    for span in E.haw_spans(e.note) + E.haw_spans(e.more):
        st = _tokens(span)
        for i in range(len(st) - 1):
            a, b = st[i], st[i + 1]
            b2 = st[i + 2] if i + 2 < len(st) else ""
            noun = b if b != "mau" else b2
            if a in O_POSS - {"ko"} and noun in A_CLASS:
                out.append(f"note possessive: '{a} {noun}'")
            if a in A_POSS - {"kā"} and noun in O_CLASS:
                out.append(f"note possessive: '{a} {noun}'")
            if a == "ka" and b and b[0] in "keao" and not (b == "kekahi" and "never" in e.note):
                out.append(f"note article: 'ka {b}'")
    return out


def run() -> list[tuple[E.Entry, list[str]]]:
    names = {n.name for n in E.load_names() if n.kind == "person"}
    found = []
    for e in E.load_entries():
        issues = lint_entry(e, names)
        if issues:
            found.append((e, issues))
    return found
