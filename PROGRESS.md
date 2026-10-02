# Progress

Task: build "Hawaiian From Zero · 1.5K", a Kaishi-style beginner recognition deck
(1,500 notes), modelled on the private `bee-san/spanish_anki` spec. Spec phase first,
then build phase, then release `v1.0.0` with the `.apkg` attached.

## Done

- 2026-10-02: created private repo `bee-san/hawaiian_anki` (it did not exist) and cloned it.
- 2026-10-02: research finished (sources, decks, licences, audio feasibility tested).
- 2026-10-02: spec written: `README.md` (implementation plan) and `SOURCES.md`; pushed to `main`.
- Branch `build/v1`: pipeline skeleton (uv + pinned genanki, orthography, frequency ranks,
  validator, design with light/dark palettes, subset OFL fonts, builder with 3-a-day preset,
  package checks, media manifest, Anki backend checks on anki 24.11 host + 26.9.3 Docker).
- Entries 1–100 written (`data/entries/01.txt`) and valid.
- Curriculum plan for 101–1500 (`tools/plan/NN.txt`: key|headword|pos|gloss|forms|tags, in
  teaching order; every headword attested in the reference dictionaries or the corpus).
  `haw-deck batch-check NN` validates a batch against the plan; `haw-deck known NN` lists
  the vocabulary known at the start of a batch. Writer guide: `tools/plan/AUTHORING_GUIDE.txt`.

## Next

1. Write batches 02–15 (`data/entries/NN.txt`) from the plan; each must pass batch-check.
2. Full `haw-deck validate`, then build, package-check, check-anki (host + Docker), previews,
   screenshots (light/dark, 320/390/desktop).
3. Independent 50-note spot check, fixes, rebuild, report.
4. Docs (word list, Start Here guide, validation report, SOURCES), PR merge, release `v1.0.0`.

## Decisions

- Repo is private. `main` received the spec directly because the repo was brand new;
  build work goes through branch `build/v1` and a PR.
- Audio: human recordings only. None qualifies (README section 7), so v1.0.0 has no audio.
- Frequency input: dohliam/hawaiian-corpus (CC0). Dictionaries are reference only.
- ʻokina is U+02BB everywhere; text is NFC; the validator rejects look-alikes.
- IDs: model 1946503211, deck 1946503212, preset 1946503213. GUIDs from entry keys.

## Environment notes (for a restarted agent)

- ffmpeg/ffprobe static 7.0.2 in `/tmp/haw_tools/` (not on PATH).
- Reference dictionaries: `/tmp/haw_awesome/dictionaries` (clone of bee-san/awesome-hawaiian-language),
  or set `HAW_REFERENCE_DIR`. Batch-check reads the plan from `HAW_PLAN_DIR`
  (default `/tmp/haw_work/master`; copy `tools/plan/*.txt` there if missing).
