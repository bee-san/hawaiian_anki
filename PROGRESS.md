# Progress

Task: build "Hawaiian From Zero · 1.5K", a Kaishi-style beginner recognition deck
(1,500 notes), modelled on the private `bee-san/spanish_anki` spec. Spec phase first,
then build phase, then release `v1.0.0` with the `.apkg` attached.

## Done

- 2026-10-02: created private repo `bee-san/hawaiian_anki` (it did not exist) and cloned it.
- 2026-10-02: research finished (sources, decks, licences, audio feasibility tested).
- 2026-10-02: spec written: `README.md` (implementation plan) and `SOURCES.md`.

## Next

1. Build phase on branch `build/v1`: pipeline skeleton (pyproject + uv, genanki pinned,
   orthography utils, validator, templates, fonts).
2. Curriculum: 15 batches of 100 entries in `data/entries/`, validating as they land.
3. Media manifest (zero shipped recordings, rejected candidates listed).
4. Build, validate (incl. Anki backend import), render previews and screenshots.
5. Independent 50-note spot check, fixes, rebuild.
6. Docs, PR merge, release `v1.0.0`.

## Decisions

- Repo is private. `main` receives the spec directly because the repo was brand new;
  all build work goes through a branch and PR.
- Audio: human recordings only. None qualifies (see README section 7), so v1.0.0 has
  no audio. No TTS of any language.
- Frequency input: dohliam/hawaiian-corpus (CC0). Dictionaries (Pukui-Elbert, Māmaka
  Kaiao) are reference only; never copied or committed.
- ʻokina is U+02BB everywhere; text is NFC; the validator rejects look-alike characters.
- Anki backend checks: `anki==24.11` on the host (glibc 2.34) plus the latest `anki`
  in a `python:3.12-slim-bookworm` Docker container.

## Environment notes (for a restarted agent)

- ffmpeg/ffprobe static 7.0.2 extracted to `/tmp/haw_tools/` (not on PATH). If missing,
  re-download from johnvansickle.com (md5 checked).
- Reference data cloned to `/tmp/haw_awesome`, `/tmp/haw_wordlist`, `/tmp/haw_corpus`.
