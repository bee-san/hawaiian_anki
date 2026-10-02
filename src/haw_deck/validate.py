"""Content validation for the curriculum (README section 11, "Curriculum and content").

Run:  uv run haw-deck validate            (full deck: exactly 1,500 entries)
      uv run haw-deck validate --partial  (while authoring: any multiple of the files present)
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from . import entries as E
from . import freq, ortho, refdict

EXPECTED_TOTAL = 1500
BATCH_SIZE = 100
STAGE_MAX_WORDS = {1: 6, 2: 9, 3: 12, 4: 14}
INTRO_MAX_UNKNOWN = 2
MIN_SINGLE_NEW_RATE = 0.90
OVERLAP_N = 6
CORPUS_ATTESTATION_MIN = 20
SET_PHRASE_MAX_WORDS = 4
ENGLISH_STOPWORDS = set(
    """a an the of to in on at for from by with and or but not no is are was were be been being
    it its this that these those as if then than so such there here who whom which what when where
    how why all any some each other one two very can will would should may might must do does did
    done have has had i you he she we they me him her us them my your his our their also used use
    usually often into out up down over about after before again more most only same own just""".split()
)
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# English text: a letter, an apostrophe-like mark, then a vowel looks like a mistyped ʻokina (Hawai'i).
ENGLISH_OKINA_RE = re.compile(r"[A-Za-zāēīōū]['\u2018\u2019\u02bc`][aeiouāēīōū]")


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict = field(default_factory=dict)
    exceptions: list[dict] = field(default_factory=list)  # dependency exceptions (glossed)
    intro_glosses: list[dict] = field(default_factory=list)
    homographs: list[list[str]] = field(default_factory=list)
    corpus_attested: list[dict] = field(default_factory=list)
    exact_reference_matches: list[dict] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _where(e: E.Entry) -> str:
    return f"#{e.position} {e.key} ({e.source})"


def _known_phrases_match(words: list[str], phrases: set[tuple[str, ...]], max_len: int) -> list[bool]:
    """Mark tokens covered by a known multi-word phrase (longest match first)."""
    covered = [False] * len(words)
    i = 0
    while i < len(words):
        matched = 0
        for n in range(min(max_len, len(words) - i), 1, -1):
            if tuple(words[i : i + n]) in phrases:
                matched = n
                break
        if matched:
            for j in range(i, i + matched):
                covered[j] = True
            i += matched
        else:
            i += 1
    return covered


def _ngrams(words: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def _english_words(text: str) -> list[str]:
    text = text.lower().replace("\u02bb", "").replace("'", "").replace("\u2019", "")
    return re.findall(r"[a-zāēīōū]+", text)


def _haw_words(text: str) -> list[str]:
    return [ortho.lower(t) for t in ortho.tokens(ortho.normalise_input(text))]


def validate(entries: list[E.Entry], names: list[E.Name], *, partial: bool = False) -> Result:
    r = Result()
    name_set = {n.name for n in names}

    # ---- names ----------------------------------------------------------------------
    for n in names:
        for p in ortho.check_hawaiian(n.name, field=f"name {n.name!r}"):
            r.errors.append(p)

    # ---- counts and files -----------------------------------------------------------
    r.stats["entries"] = len(entries)
    per_file = Counter(e.source.split(":")[0] for e in entries)
    r.stats["files"] = dict(sorted(per_file.items()))
    if not partial and len(entries) != EXPECTED_TOTAL:
        r.errors.append(f"expected exactly {EXPECTED_TOTAL} entries, found {len(entries)}")
    for fname, count in per_file.items():
        if count != BATCH_SIZE:
            r.errors.append(f"{fname}: expected {BATCH_SIZE} entries, found {count}")
    positions = [e.position for e in entries]
    if positions != list(range(1, len(entries) + 1)):
        r.errors.append("positions are not 1..N without gaps")

    # ---- keys, required fields, POS -------------------------------------------------
    keys = Counter(e.key for e in entries)
    for k, c in keys.items():
        if c > 1:
            r.errors.append(f"duplicate key {k!r} ({c}x)")
    for e in entries:
        if not KEY_RE.match(e.key):
            r.errors.append(f"{_where(e)}: key must be lower-case ASCII letters, digits and hyphens")
        for fname in ("headword", "pos", "meaning", "example", "translation", "note"):
            if not getattr(e, fname).strip():
                r.errors.append(f"{_where(e)}: required field {fname} is empty")
        if e.pos not in E.POS_NAMES:
            r.errors.append(f"{_where(e)}: unknown part-of-speech code {e.pos!r}")
        if e.article_override and (e.pos != "n" or e.article_override not in ("ka", "ke", "-")):
            r.errors.append(f"{_where(e)}: article override only allowed as n:ka, n:ke or n:- (no article shown)")

    # ---- orthography ------------------------------------------------------------------
    for e in entries:
        for part in e.parts:
            r.errors += [f"{_where(e)}: {p}" for p in ortho.check_hawaiian(part, field="headword")]
        for form in e.forms:
            r.errors += [f"{_where(e)}: {p}" for p in ortho.check_hawaiian(form, field="form")]
        plain = e.example_plain
        r.errors += [f"{_where(e)}: {p}" for p in ortho.check_hawaiian(plain, field="example", sentence=True)]
        if "{" in plain or "}" in plain:
            r.errors.append(f"{_where(e)}: unbalanced braces in example")
        for fname in ("meaning", "translation", "note", "more"):
            text = getattr(e, fname)
            for span in E.haw_spans(text):
                r.errors += [f"{_where(e)}: {p}" for p in ortho.check_hawaiian(span, field=f"*{fname}*")]
            outside = re.sub(r"\*[^*]+\*", " ", text)
            if ENGLISH_OKINA_RE.search(outside):
                r.errors.append(f"{_where(e)}: {fname} has an apostrophe where an ʻokina (U+02BB) belongs")
            if text.count("*") % 2:
                r.errors.append(f"{_where(e)}: {fname} has an unpaired * marker")
            if "|" in text or "\t" in text:
                r.errors.append(f"{_where(e)}: {fname} contains a separator character")
        tr = e.translation.strip()
        if tr and (tr[0].islower() or tr[-1] not in ".?!”\""):
            r.errors.append(f"{_where(e)}: translation should be a capitalised sentence with end punctuation")

    # ---- uniqueness and homographs ---------------------------------------------------
    by_sense = Counter((ortho.lower(e.headword), e.meaning.lower()) for e in entries)
    for (hw, meaning), c in by_sense.items():
        if c > 1:
            r.errors.append(f"duplicate headword+meaning: {hw!r} / {meaning!r}")
    by_head: dict[str, list[E.Entry]] = defaultdict(list)
    for e in entries:
        by_head[ortho.lower(e.headword)].append(e)
    for hw, group in by_head.items():
        if len(group) > 1:
            r.homographs.append([f"{g.headword} = {g.meaning} (#{g.position})" for g in group])
            for g in group:
                if "homograph" not in g.tags:
                    r.errors.append(f"{_where(g)}: shares its spelling with another entry; tag it 'homograph'")
    r.stats["homograph_groups"] = len(r.homographs)

    # ---- targets ----------------------------------------------------------------------
    for e in entries:
        targets = e.targets
        allowed = {ortho.lower(x) for x in [e.headword, *e.forms]}
        if e.is_split:
            if len(targets) != len(e.parts):
                r.errors.append(f"{_where(e)}: split construction needs {len(e.parts)} marked parts, found {len(targets)}")
            else:
                for t, p in zip(targets, e.parts):
                    if ortho.lower(t) != ortho.lower(p) and ortho.lower(t) not in allowed:
                        r.errors.append(f"{_where(e)}: marked {t!r} does not match part {p!r}")
        else:
            if len(targets) != 1:
                r.errors.append(f"{_where(e)}: example must contain exactly one {{target}}, found {len(targets)}")
            elif ortho.lower(targets[0]) not in allowed:
                r.errors.append(
                    f"{_where(e)}: marked {targets[0]!r} is not the headword or a declared form ({', '.join(sorted(allowed))})"
                )

    # ---- example length -----------------------------------------------------------------
    for e in entries:
        n = len(ortho.tokens(e.example_plain))
        limit = STAGE_MAX_WORDS[e.stage]
        if n > limit:
            r.errors.append(f"{_where(e)}: example has {n} words; stage {e.stage} limit is {limit}")

    # ---- dependency rule -----------------------------------------------------------------
    known_words: set[str] = set()
    known_phrases: set[tuple[str, ...]] = set()
    max_phrase = 1
    single_new = 0
    later_total = 0
    for e in entries:
        plain_tokens = ortho.tokens(e.example_plain)
        # tokens inside the target braces are exempt
        target_mask = []
        for chunk in re.split(r"(\{[^{}]+\})", e.example):
            n_tok = len(ortho.tokens(chunk))
            target_mask += [chunk.startswith("{")] * n_tok
        lowered = [ortho.lower(t) for t in plain_tokens]
        covered = _known_phrases_match(lowered, known_phrases, max_phrase)
        unknown = []
        for i, (tok, low) in enumerate(zip(plain_tokens, lowered)):
            if target_mask[i] or covered[i] or low in known_words:
                continue
            if tok in name_set:
                continue
            unknown.append(low)
        unknown = list(dict.fromkeys(unknown))
        glossed = {ortho.lower(s) for s in E.haw_spans(e.note)}
        unglossed = [u for u in unknown if u not in glossed]
        if e.position <= 100:
            if len(unknown) > INTRO_MAX_UNKNOWN:
                r.errors.append(f"{_where(e)}: {len(unknown)} not-yet-introduced words {unknown}; at most {INTRO_MAX_UNKNOWN}")
            if unglossed:
                r.errors.append(f"{_where(e)}: gloss these in the note as *word*: {unglossed}")
            if unknown:
                r.intro_glosses.append({"position": e.position, "key": e.key, "words": unknown})
        else:
            later_total += 1
            if unknown:
                r.exceptions.append({"position": e.position, "key": e.key, "headword": e.headword, "words": unknown})
                if unglossed:
                    r.errors.append(f"{_where(e)}: not-yet-introduced {unglossed} must be glossed in the note as *word*")
            else:
                single_new += 1
        # this entry's own vocabulary becomes known
        if e.is_split:
            known_words.update(ortho.lower(p) for p in e.parts)
        elif e.is_multiword:
            phrase = tuple(ortho.lower(t) for t in ortho.tokens(e.headword))
            known_phrases.add(phrase)
            max_phrase = max(max_phrase, len(phrase))
        else:
            known_words.add(ortho.lower(e.headword))
        for form in e.forms:
            ftoks = tuple(ortho.lower(t) for t in ortho.tokens(form))
            if len(ftoks) == 1:
                known_words.add(ftoks[0])
            else:
                known_phrases.add(ftoks)
                max_phrase = max(max_phrase, len(ftoks))
    rate = single_new / later_total if later_total else 1.0
    r.stats["later_examples"] = later_total
    r.stats["later_single_new"] = single_new
    r.stats["single_new_rate"] = round(rate, 4)
    if later_total and rate < MIN_SINGLE_NEW_RATE:
        r.errors.append(f"only {rate:.1%} of examples after #100 introduce only the target (minimum {MIN_SINGLE_NEW_RATE:.0%})")

    # ---- corpus ranks -----------------------------------------------------------------
    ranks = [freq.rank_of(e.headword) for e in entries if not e.is_multiword and not e.is_split]
    r.stats["with_corpus_rank"] = sum(1 for x in ranks if x)
    r.stats["in_corpus_top_1500"] = sum(1 for x in ranks if x and x <= 1500)
    r.stats["in_corpus_top_3000"] = sum(1 for x in ranks if x and x <= 3000)

    # ---- reference dictionaries ---------------------------------------------------------
    ref = refdict.load()
    if ref is None:
        r.warnings.append("reference dictionaries not found (set HAW_REFERENCE_DIR); headword and licence checks skipped")
        r.stats["reference_checks"] = "skipped"
    else:
        r.stats["reference_checks"] = "run"
        missing = []
        attested = []
        for e in entries:
            words = e.parts if e.is_split else ([e.headword] if not e.is_multiword else ortho.tokens(e.headword))
            if e.is_multiword and ref.has(e.headword):
                continue
            for w in words:
                if ref.has(w) or "not-in-reference" in e.tags:
                    continue
                count = freq.exact_count(w)
                if count >= CORPUS_ATTESTATION_MIN:
                    attested.append({"position": e.position, "key": e.key, "word": w, "corpus_count": count})
                else:
                    missing.append(
                        f"{_where(e)}: {w!r} not found in the reference dictionaries "
                        f"(exact spelling occurs {count}x in the corpus; need {CORPUS_ATTESTATION_MIN})"
                    )
            for f in e.forms:
                ftoks = ortho.tokens(f)
                if len(ftoks) == 1 and not ref.has(f) and freq.exact_count(f) < CORPUS_ATTESTATION_MIN:
                    r.warnings.append(f"{_where(e)}: form {f!r} not listed as a reference headword")
        r.errors += missing
        r.corpus_attested = attested
        r.stats["headwords_corpus_attested_only"] = len(attested)
        # articles
        for e in entries:
            if e.pos == "n" and not e.article_override:
                hw = ortho.lower(e.headword)
                if hw in ref.ke_marked and ortho.ke_article(hw) == "ka":
                    r.errors.append(f"{_where(e)}: dictionary marks this noun 'preceded by ke'; use n:ke or n:ka explicitly")
        # licence: overlap with reference text (only runs with 3+ content words count)
        ref_en = _english_words(ref.definition_text)
        ref_en_grams = _ngrams(ref_en, OVERLAP_N)
        ref_haw = _haw_words(ref.definition_text)
        ref_haw_grams = _ngrams(ref_haw, OVERLAP_N)
        haw_stop = freq.stopwords()

        def contentful(gram: tuple[str, ...], stop: set[str]) -> bool:
            return sum(1 for w in gram if ortho.fold(w) not in stop) >= 3

        overlaps = 0
        for e in entries:
            for fname in ("meaning", "translation", "note", "more"):
                grams = _ngrams(_english_words(getattr(e, fname)), OVERLAP_N) & ref_en_grams
                grams = {g for g in grams if contentful(g, ENGLISH_STOPWORDS)}
                if grams:
                    overlaps += 1
                    r.errors.append(f"{_where(e)}: {fname} shares a {OVERLAP_N}-word run with a reference definition: {' '.join(sorted(grams)[0])!r}")
            grams = _ngrams(_haw_words(e.example_plain), OVERLAP_N) & ref_haw_grams
            grams = {g for g in grams if contentful(g, haw_stop)}
            if grams:
                overlaps += 1
                r.errors.append(f"{_where(e)}: example shares a {OVERLAP_N}-word run with reference text: {' '.join(sorted(grams)[0])!r}")
        r.stats["licence_overlaps"] = overlaps
        # licence: no example may equal a whole sentence or clause in the reference text
        segments = set()
        for seg in re.split(r"[.,;:?!()\[\]\n“”\"]+", ref.definition_text):
            toks = tuple(_haw_words(seg))
            if len(toks) >= 2:
                segments.add(toks)
        exact = []
        for e in entries:
            toks = tuple(_haw_words(e.example_plain))
            if "set-phrase" in e.tags and len(toks) > SET_PHRASE_MAX_WORDS:
                r.errors.append(f"{_where(e)}: 'set-phrase' is only for greetings and stock phrases of up to {SET_PHRASE_MAX_WORDS} words")
            if toks in segments:
                exact.append({"position": e.position, "key": e.key, "example": e.example_plain, "words": len(toks),
                              "set_phrase": "set-phrase" in e.tags})
        r.exact_reference_matches = exact
        r.stats["examples_equal_to_reference_text"] = len(exact)
        r.stats["of_which_tagged_set_phrases"] = sum(1 for x in exact if x["set_phrase"])
        for x in exact:
            if not x["set_phrase"]:
                r.errors.append(f"#{x['position']} {x['key']}: example equals a sentence in the reference text: {x['example']!r}")
    return r


def run(partial: bool = False, report: Path | None = None) -> Result:
    entries = E.load_entries()
    names = E.load_names()
    result = validate(entries, names, partial=partial)
    if report:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(
            json.dumps(
                {
                    "ok": result.ok,
                    "stats": result.stats,
                    "errors": result.errors,
                    "warnings": result.warnings,
                    "exceptions": result.exceptions,
                    "intro_glosses": result.intro_glosses,
                    "homographs": result.homographs,
                    "corpus_attested": result.corpus_attested,
                    "exact_reference_matches": result.exact_reference_matches,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    return result
