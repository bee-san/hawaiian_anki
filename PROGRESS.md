# Progress

Task: build "Hawaiian From Zero · 1.5K", a Kaishi-style beginner recognition deck
(1,500 notes), modelled on the private `bee-san/spanish_anki` spec, and release `v1.0.0`
with the `.apkg` attached.

## Done

- Private repo `bee-san/hawaiian_anki` created; spec (README) and SOURCES pushed to `main`.
- Research, including tested audio feasibility: no packageable human recording of a fluent
  speaker exists, so v1.0.0 ships without audio (README section 7). No TTS.
- Pipeline on branch `build/v1`: uv + pinned genanki, orthography checks, CC0 frequency ranks,
  Hawaiian Wikipedia cross-check, content validator, grammar lint, design with light/dark
  palettes, subset OFL fonts, builder with the 3-a-day preset, package checks, media manifest,
  Anki backend checks (anki 24.11 on the host, 26.9.3 in Docker), headless render checks,
  screenshots, offline preview, word list and validation report generators, 19 tests.
- Curriculum: 1,500 entries in `data/entries/01–15.txt`; independent editorial review of every
  batch (`docs/review/`); independent 50-note spot check with fixes (`docs/SPOT_CHECK.md`).
- Final build (`SOURCE_DATE_EPOCH=1790945021`): every check passes (`docs/VALIDATION.md`).

## Next

1. Merge PR `build/v1` → `main`.
2. Release `v1.0.0` with the full package, the pilot, and the offline preview.

## Pending (cannot be done by automation)

- Native or fluent speaker review.
- Real-device AnkiDroid / AnkiMobile testing.
- Human audio.

## Decisions

- `main` received the spec directly because the repo was brand new; build work went through
  branch `build/v1` and a PR.
- ʻokina is U+02BB everywhere; text is NFC; look-alikes are rejected.
- IDs: model 1946503211, deck 1946503212, preset 1946503213. GUIDs from entry keys, so later
  corrections update notes in place.
- Hawaiian Wikipedia is `hawwiki` (not `hawiki`, which is Hausa).

## Rebuilding

```
uv sync
export HAW_REFERENCE_DIR=/path/to/awesome-hawaiian-language/dictionaries   # reference checks
export SOURCE_DATE_EPOCH=1790945021                                         # byte-identical v1.0.0
uv run haw-deck validate && uv run haw-deck build && uv run haw-deck package-check
uv run haw-deck check-anki && uv run haw-deck check-anki --docker
uv run haw-deck render-check && uv run haw-deck screenshots && uv run haw-deck preview
uv run haw-deck wordlist && uv run haw-deck report
```

ffmpeg/ffprobe must be on PATH (or set `HAW_FFMPEG` / `HAW_FFPROBE`) for the media tests.
