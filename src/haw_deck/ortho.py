"""Hawaiian orthography: normalisation, validation, folding, and tokenising.

Rules (README section 4):
- The ʻokina is U+02BB MODIFIER LETTER TURNED COMMA. Look-alikes are rejected.
- Kahakō vowels are precomposed (NFC). Combining U+0304 is rejected.
- Hawaiian fields contain only Hawaiian letters, spaces, and sentence punctuation.
- Capital letters only start a word, or follow a word-initial ʻokina.
"""

from __future__ import annotations

import re
import unicodedata

OKINA = "\u02bb"

# Characters that are commonly typed instead of the ʻokina. Never allowed in Hawaiian text.
OKINA_LOOKALIKES = {
    "'": "U+0027 APOSTROPHE",
    "\u2018": "U+2018 LEFT SINGLE QUOTATION MARK",
    "\u2019": "U+2019 RIGHT SINGLE QUOTATION MARK",
    "\u02bc": "U+02BC MODIFIER LETTER APOSTROPHE",
    "\u02bd": "U+02BD MODIFIER LETTER REVERSED COMMA",
    "`": "U+0060 GRAVE ACCENT",
    "\u00b4": "U+00B4 ACUTE ACCENT",
    "\u02b9": "U+02B9 MODIFIER LETTER PRIME",
    "\u2032": "U+2032 PRIME",
}

LONG_VOWELS = "āēīōū"
LONG_VOWELS_UPPER = "ĀĒĪŌŪ"
LETTERS_LOWER = "aeiouhklmnpw" + LONG_VOWELS
LETTERS_UPPER = "AEIOUHKLMNPW" + LONG_VOWELS_UPPER
WORD_CHARS = LETTERS_LOWER + LETTERS_UPPER + OKINA

# Sentence punctuation allowed in Hawaiian fields (no apostrophes, no digits).
HAW_PUNCT = " .,?!;:—–-…()“”"

_WORD_RE = re.compile(f"[{re.escape(WORD_CHARS)}]+")
_SENTENCE_START_RE = re.compile(r"(?:^|[.?!…]\s+)(\S)")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def normalise_input(text: str) -> str:
    """Normalise *source* data (e.g. frequency lists) to NFC with U+02BB ʻokina.

    Used only for third-party data. Deck content is never auto-fixed: it must be
    correct as written, and `check_hawaiian` reports anything that is not.
    """
    text = nfc(text)
    for ch in OKINA_LOOKALIKES:
        text = text.replace(ch, OKINA)
    return text


def fold(word: str) -> str:
    """Remove ʻokina and kahakō and lower-case: ʻŌlelo -> olelo."""
    word = normalise_input(word).replace(OKINA, "")
    decomposed = unicodedata.normalize("NFD", word)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return stripped.lower()


def lower(word: str) -> str:
    return nfc(word).lower()


def has_marks(word: str) -> bool:
    return OKINA in word or any(ch in word.lower() for ch in LONG_VOWELS)


def tokens(text: str) -> list[str]:
    """Hawaiian word tokens in order, original case preserved."""
    return _WORD_RE.findall(text)


def check_hawaiian(text: str, *, field: str = "text", sentence: bool = False) -> list[str]:
    """Return a list of problems with a Hawaiian string (empty if it is valid)."""
    problems: list[str] = []
    if text != nfc(text):
        problems.append(f"{field}: not NFC")
    if "\u0304" in text:
        problems.append(f"{field}: combining macron U+0304 (use a precomposed vowel)")
    for ch, name in OKINA_LOOKALIKES.items():
        if ch in text:
            problems.append(f"{field}: {name} used; the ʻokina must be U+02BB")
    for ch in sorted(set(text)):
        if ch in WORD_CHARS or ch in HAW_PUNCT or ch in OKINA_LOOKALIKES:
            continue
        problems.append(f"{field}: character {ch!r} (U+{ord(ch):04X}) is not allowed in Hawaiian text")
    for word in tokens(text):
        problems.extend(_check_word_case(word, field))
    if "  " in text:
        problems.append(f"{field}: double space")
    if text != text.strip():
        problems.append(f"{field}: leading or trailing space")
    if sentence:
        for match in _SENTENCE_START_RE.finditer(text):
            start = match.start(1)
            first = text[start]
            if first in "“(":
                start += 1
                first = text[start] if start < len(text) else ""
            if first == OKINA:
                nxt = text[start + 1] if start + 1 < len(text) else ""
                if nxt and nxt not in LETTERS_UPPER:
                    problems.append(f"{field}: sentence starts with ʻokina but {nxt!r} is not capitalised")
            elif first and first in LETTERS_LOWER:
                problems.append(f"{field}: sentence should start with a capital letter")
        if text and text[-1] not in ".?!…”":
            problems.append(f"{field}: sentence should end with . ? or !")
    return problems


def _check_word_case(word: str, field: str) -> list[str]:
    problems = []
    for i, ch in enumerate(word):
        if ch in LETTERS_UPPER:
            allowed = i == 0 or (i == 1 and word[0] == OKINA)
            if not allowed:
                problems.append(f"{field}: capital letter inside word {word!r}")
        if ch == OKINA and i == len(word) - 1:
            problems.append(f"{field}: word {word!r} ends with an ʻokina")
        if ch == OKINA and i + 1 < len(word) and word[i + 1] == OKINA:
            problems.append(f"{field}: double ʻokina in {word!r}")
    return problems


def cap_first(text: str) -> str:
    """Capitalise the first letter, skipping a leading ʻokina: ʻae -> ʻAe."""
    if not text:
        return text
    if text[0] == OKINA and len(text) > 1:
        return text[0] + text[1].upper() + text[2:]
    return text[0].upper() + text[1:]


def ke_article(word: str) -> str:
    """Default article by rule: ke before k, e, a, o; ka otherwise.

    The ʻokina is a consonant, so ʻāina takes ka. Exceptions are listed in
    data/article_exceptions.tsv and applied by the caller.
    """
    w = lower(word)
    return "ke" if w[:1] in ("k", "e", "a", "o", "ē", "ā", "ō") else "ka"
