# Hawaiian From Zero · 1.5K

[![Discord](https://img.shields.io/discord/754001738184392704?logo=discord&label=Discord)](https://characterdictionary.tokyo/discord)

## Project status

**Released: v1.0.0.** The full 1,500-note deck and a 30-card pilot are attached to the [v1.0.0 release](https://github.com/bee-san/hawaiian_anki/releases/tag/v1.0.0), together with a searchable offline preview of every card.

| Start here | |
| --- | --- |
| [`docs/START_HERE.md`](docs/START_HERE.md) | Import, the 3-a-day preset, grading, a pronunciation primer, pacing |
| [`docs/WORDLIST.md`](docs/WORDLIST.md) | All 1,500 entries in teaching order |
| [`docs/VALIDATION.md`](docs/VALIDATION.md) | Every automated check and its measured result, including Anki-backend imports |
| [`docs/SPOT_CHECK.md`](docs/SPOT_CHECK.md) | The independent 50-note spot check and its fixes |
| [`SOURCES.md`](SOURCES.md), [`licenses/`](licenses/README.md) | Sources, licences, attribution |
| [`docs/screenshots/`](docs/screenshots/) | Cards in light and dark mode at 320 px, 390 px and desktop width |

**v1.0.0 has no audio** (section 7). The curriculum text was drafted and then reviewed by AI agents working from this plan, checked by the automated validation in section 11, and spot-checked by an independent reviewer session. **No native or fluent speaker has reviewed it yet**, and it has not been tested on a real AnkiDroid or AnkiMobile device.

The rest of this file is the implementation plan the deck was built from; section 14 lists the refinements made during the build.

The deck is inspired by [Kaishi 1.5k](https://github.com/donkuri/kaishi) and follows the structure of the owner's Spanish From Zero plan. It is an independent Hawaiian curriculum, not an official Kaishi adaptation.

## 1. Learner, purpose, and agreed choices

| Item | Decision |
| --- | --- |
| Starting level | Complete beginner |
| Explanation language | English |
| Language variety | Contemporary standard Hawaiian as taught in university and immersion programmes, written in modern orthography (ʻokina and kahakō) |
| Main purpose | Recognise and understand written Hawaiian, building a base for reading, listening, and later sentence mining |
| Size | Exactly 1,500 vocabulary notes, one recognition card each |
| Audio | Human recordings only, and only where the licence allows packaging. None currently qualifies, so v1.0.0 ships **without audio** (see section 7). No text-to-speech of any language. |
| Daily starting pace | Three new cards per day, reviews first |
| Design | Calm, readable, phone-friendly, with light and dark modes |
| Distribution | Personal `.apkg` attached to a release of this private GitHub repository |

At three new cards a day, introducing the whole deck takes about **500 study days**. That is an introduction schedule, not a mastery estimate. The Start Here guide explains how to raise the pace or pause new cards when reviews pile up.

## 2. Research and comparison

Research was carried out on **2 October 2026**. These findings shape the design; they do not mean another deck's full contents were audited.

### Existing decks and lists

| Resource | What was found | What this project takes from it |
| --- | --- | --- |
| [Kaishi 1.5k](https://github.com/donkuri/kaishi) | Japanese beginner deck: prominent target word, highlighted example sentence, separate word and sentence audio, modular fields. | The card task and structure. No content. |
| Owner's `hawaiian_top_1500.apkg` ([awesome-hawaiian-language/Anki_Decks](https://github.com/bee-san/awesome-hawaiian-language/tree/main/Anki_Decks)) | Unpacked and inspected: 1,500 notes taken directly from the top of the frequency list, with the first dictionary sense attached. 581 notes say `BROKEN` (no definition). Function words get misleading glosses (`i` → "while", `ka` → "the one who", `ua` → "aforementioned"), unmarked spellings appear as separate words (`hoopaa`, `iwaena`, `nalii`), and there are no examples or audio. | Shows why raw frequency plus raw dictionary output is not a beginner deck: forms must be merged, senses chosen by hand, and everything put in teaching order. |
| Owner's [Hawaiian all words HAW → ENG](https://ankiweb.net/shared/info/263193257) | The whole dictionary in no particular order (from the owner's resource list; not downloaded in this pass). | Reference, not a curriculum. |
| [Spoken Hawaiian (Elbert) vocabulary](https://ankiweb.net/shared/info/1190758092) | Vocabulary from Elbert's textbook. AnkiWeb lists 0 audio and 0 images. | Textbook vocabulary is copyrighted; used only as a reminder of which topics beginners need. |
| [Duolingo Hawaiian/English](https://ankiweb.net/shared/info/2085481698) | Duolingo course vocabulary. AnkiWeb lists 0 audio and 0 images. The owner's notes say the course has since moved to AI-generated content and voices. | Not used. |
| [ThomasLeigh/HawaiianAnki](https://github.com/ThomasLeigh/HawaiianAnki) | Unpacked: 153 notes, 146 audio files. The README says it draws on the Duolingo course and the commercial book *Learn Hawaiian at Home*. The repository is GPL-3.0, but the audio's origin is not documented, and a GPL label cannot license someone else's recordings. | Not used. |
| [HawCards](https://github.com/jonthysell/HawCards) | Word lists copied from commercial flashcards and books. No licence. | Not used. |
| [Tatoeba](https://tatoeba.org/) Hawaiian | 161 sentences (CC BY 2.0 FR), none with audio. Several are ungrammatical, for example `Hāʻawi ke akua i he iʻa i ke kanaka.` and `ʻO wauʻo Ricardo.` | Not used for examples. All examples are written for this deck. |

### Frequency and word-list sources

| Source | Licence | Finding | Use |
| --- | --- | --- | --- |
| [dohliam/hawaiian-corpus](https://github.com/dohliam/hawaiian-corpus) `freqlist_haw.txt`; the same file appears in the owner's `awesome-hawaiian-language/freq` | **CC0** | Built from Ulukau texts ("modern (post-20th century) and non-scriptural", 10.7 million words according to its README). The file itself lists 96,140 types totalling 4,671,097 tokens. Only 21.8% of tokens contain an ʻokina or kahakō, because older texts were typed without them. Once marks are folded away there are 83,451 types; the top 1,500 cover 89.7% of tokens and the top 3,000 cover 93.3%. | **Main ranking input.** It can be vendored and redistributed. |
| dohliam bigram/trigram lists | CC0 | Common sequences such as `a me ka`, `no ka mea`, `i loko o`. | Support for multi-word entries and natural example patterns. |
| Owner's [Hawaiian-Word-List](https://github.com/bee-san/Hawaiian-Word-List) (a scrape of Trussel's Combined Hawaiian Dictionary) | Mixed. See below. | Its `LICENSE` applies the Unlicense to the scraper, but also states that the data comes from Pukui & Elbert's *Hawaiian Dictionary* (© 1986 University of Hawaiʻi Press), *Māmaka Kaiao* (© 2003 & 2010 UH Press), *Place Names of Hawaiʻi* (© 1974 UH Press), and Andrews (1865, public domain). A scraper's licence cannot relicense the publishers' text. | **Reference only.** Used at build time to check spelling, part of speech, and `ke`-article exceptions. Neither definitions nor examples are copied, and the data is not committed to this repository. |
| Owner's [awesome-hawaiian-language](https://github.com/bee-san/awesome-hawaiian-language) dictionaries (Pukui-Elbert 1986, Māmaka Kaiao, Andrews 1865, Parker 1922, and others) | Repository MIT; dictionary contents keep their publishers' copyrights | 28,532 rows in the deduplicated Pukui-Elbert CSV, with part-of-speech codes and notes such as "(preceded by ke)". | Same as above: verification only, never copied. Māmaka Kaiao is checked for modern words such as `kamepiula` and `kelepona`. |
| [gbisaga/hawaiian-word-frequency](https://github.com/gbisaga/hawaiian-word-frequency) | No licence | Counts from nūpepa (Hawaiian-language newspapers), mostly before 1914, with every ʻokina and kahakō removed. | Comparison only. Not redistributed. |
| [Hawaiian Wikipedia](https://haw.wikipedia.org/) | CC BY-SA 4.0 | 2,896 articles and about 440,000 words (site statistics). Modern orthography. The dump used (`hawwiki-20261001`) has 3,358 article pages and 458,731 Hawaiian word tokens. Its database name is `hawwiki`; `hawiki` is Hausa. | Secondary cross-check, counts only, run by a pipeline script (`haw-deck wiki-counts`). |
| [FrequencyWords](https://github.com/hermitdave/FrequencyWords), [wordfreq](https://github.com/rspeer/wordfreq) | MIT / mixed | Checked their data directories: neither includes Hawaiian. | Not applicable. |
| [Leipzig Corpora Collection](https://wortschatz.uni-leipzig.de/en/download) | Own terms of use | The download pages sit behind a JavaScript proof-of-work bot challenge, so availability was **not** checked. | Not used. |

Frequency guides the selection, but teaching order also depends on usefulness, sentence dependencies, and beginner difficulty. The corpus is literary and historical (`aliʻi`, `Kamehameha`, `aupuni`, and `Iēhova` all rank highly), so everyday words such as colours, food, and household objects rank lower than a beginner needs them. The deck will describe itself as **curated and frequency-informed**, never as "the 1,500 most common Hawaiian words".

## 3. Vocabulary selection

The full package must contain **exactly 1,500 complete notes and 1,500 cards**.

### Candidate pipeline

1. **Normalise:** convert to NFC, map apostrophes and quote marks used as ʻokina to U+02BB, and lower-case.
2. **Fold:** remove ʻokina and kahakō so that unmarked forms (`olelo`) count together with marked ones (`ʻōlelo`). Folding merges different words (`kau`, `kaʻu`, `kāu`, `Kaʻū`), so the ranking is a signal only and the sense is decided by hand.
3. **Map** each folded type to its marked candidates, check them against the reference headword lists, and record the marked share of the counts.
4. **Filter out** personal and place names, scripture-specific vocabulary (`Iēhova`, `ʻIseraʻela`), English words in the corpus, archaic spellings (`dala`, `buke`, `kauwā`), and contractions that a beginner meets more naturally as separate words (`iloko` is taught as `i loko`).
5. **Add** everyday vocabulary the corpus under-represents: family, home, food, the body, colours, weather, numbers, days and months, school, work, and modern life (Māmaka Kaiao words, verified).
6. **Record** for every entry its folded corpus rank (or "curated addition"), so that corpus rank and teaching position stay separate and can be audited.

Each entry teaches **one primary sense** with one example. Useful secondary senses go in the answer notes. A multi-word expression (such as `no ka mea` or `a hui hou`) can be its own entry when its meaning is not predictable from its parts. All such entries appear in the word list, so the count of 1,500 stays easy to check.

Homographs, meaning different words spelled the same way (`ua`, the perfective marker, and `ua`, rain), may be separate entries only when both are high-value and unrelated. Uniqueness is enforced on headword plus sense, and every homograph pair is listed in the word list. Words that differ only by ʻokina or kahakō are different words, not homographs: `ia` / `iā` / `ʻia`, `pau` / `pāʻū`, `ʻeha` (hurt) / `ʻehā` (four), `mai` / `maʻi`.

### Curriculum progression

| Positions | Teaching emphasis | Example length target |
| --- | --- | --- |
| 1–100 | Foundations: greetings, ʻae/ʻaʻole, pronouns, the articles `ka`/`ke`/`nā`/`he`, `ʻo`, the three basic sentence shapes (`He …`, `ʻO …`, verb first), aspect markers `ua`, `e … ana`, `ke … nei`, core verbs, `i`/`ma`/`me`/`mai`, `kēia`/`kēlā`, `koʻu`/`kou`/`kona`, question words | ≤ 6 words |
| 101–500 | Everyday life: family, home, food, numbers, time, days, body, weather, places, school and work; directionals `mai`/`aku`/`iho`/`aʻe`; `nō`, `hoʻi`, `paha`; the passive `ʻia`; `ai`; a-class and o-class possessives | ≤ 9 words |
| 501–1,000 | Connected meaning: feelings, nature, travel, culture (`hula`, `mele`, `lei`, `ʻāina`, `kuleana`), `hoʻo-` causatives, and clause links (`inā`, `no ka mea`, `akā`, `ʻoiai`) | ≤ 12 words |
| 1,001–1,500 | Reading Hawaiian: story-telling forms (`akula`, `maila`, `ihola`, `aʻela`), vocabulary common in moʻolelo and newspapers, history and government, abstract words, modern terms | ≤ 14 words |

These are teaching stages, not exam levels. Topics are mixed and easily confused words are kept apart where practical. Tags group topics for browsing, but the new-card queue follows teaching order.

### Example sentence rules

- Every entry has one natural Hawaiian example and an English translation of the intended meaning.
- The target is marked in the source data (`{…}`) and highlighted on the card. The marked text must be the headword or one of its declared forms, such as the plural `wāhine` for `wahine` or a sentence-initial capital.
- **Positions 1–100:** an example may contain at most two words that have not been introduced yet, and each must be glossed in that card's notes ("Also here: …").
- **Positions 101–1,500:** at least **90%** (target 100%) of examples must introduce only the target. Every other word must be an earlier entry, a declared form of one, or a name from the names list. Exceptions must be glossed in the notes and are listed in the validation report with the measured rate.
- A form is "introduced" only when an entry declares and explains it. Knowing `au` does not automatically make `iaʻu` familiar.
- Names (Pua, Keola, Honolulu, Hilo, …) come from a fixed, documented list and do not count as vocabulary.
- Every example and translation is written for this deck. None is copied from Pukui-Elbert, Tatoeba, textbooks, or other decks, and an automated check compares examples against the reference dictionary's example sentences.
- Prefer common, reusable constructions. Do not force unnatural Hawaiian just to pass the dependency check.

## 4. Orthography and romanisation

Hawaiian is written in the Latin alphabet, so the deck needs no romanisation or transliteration. The difficulty is orthographic: the 13 letters are `a e i o u h k l m n p w ʻ`, plus the long vowels `ā ē ī ō ū`. The ʻokina is a consonant (a glottal stop) and the kahakō marks vowel length. Both change meaning.

| Rule | Implementation |
| --- | --- |
| ʻokina is **U+02BB MODIFIER LETTER TURNED COMMA** | Every Hawaiian field is scanned. U+0027 `'`, U+2018 `‘`, U+2019 `’`, U+02BC `ʼ`, U+0060 `` ` ``, and U+00B4 `´` are rejected in Hawaiian text. |
| Kahakō vowels are precomposed (NFC): U+0101 ā, U+0113 ē, U+012B ī, U+014D ō, U+016B ū and their capitals | All text must already be NFC. Combining U+0304 is rejected. |
| Only Hawaiian letters appear in Hawaiian fields | Allowed: the 13 letters, the long vowels, their capitals, spaces, and sentence punctuation. Anything else is an error unless explicitly listed as an exception (none planned). |
| Capitalisation goes on the letter after an ʻokina | `ʻAʻole`, `ʻO ia`, `ʻŌlelo`. The ʻokina itself has no case. |
| Modern spelling | Follows Pukui & Elbert (1986) and Māmaka Kaiao. Recognised alternatives (`makuakāne` / `makua kāne`, `wau` / `au`) are named in the notes. |
| Older, unmarked spelling | Hawaiian newspapers and older books usually omit ʻokina and kahakō. The details section shows the unmarked spelling when it differs (`ʻōlelo` → `olelo`), which helps with reading old texts. |
| Fonts | Bundled OFL fonts. The build checks that each one contains U+02BB and every kahakō vowel, so no fallback glyph or tofu appears on a phone. |

Pronunciation help is a short Start Here primer: vowels and long vowels, the ʻokina, `w` sounding like [w] or [v], and every syllable ending in a vowel. Syllable breaks and stress marks are **not** generated automatically. Diphthongs depend on morpheme boundaries (`hoʻoulu` is ho·ʻo·u·lu, not ho·ʻou·lu), so a mechanical guide would sometimes be wrong. Without audio, a wrong guide is worse than none. IPA is left out for the same reason.

## 5. Hawaiian-specific learning support

Help on the answer side is short and immediately useful:

- **Articles:** `ke` goes before words starting with k, e, a, or o, and `ka` before everything else, with listed exceptions (for example `ke ʻano`, `ke pā`). Each noun shows its article next to the part of speech (*ke kumu*, *ka ʻāina*), checked against the reference dictionary's "(preceded by ke)" markings. `nā` is the plural article, `he` the indefinite, `kekahi` means "a certain / some", and `mau` marks plural.
- **Possession:** the a-class/o-class distinction (`kaʻu keiki` but `koʻu makuahine`), and the forms without `k` (`ʻelua aʻu keiki`, `ʻaʻohe oʻu kaʻa`), are explained when they first appear and noted on the entries that need them.
- **Verbs:** verb-first word order; the aspect markers `ua`, `e … ana`, `ke … nei`; imperative `e`; negative imperative `mai`; `ʻaʻole … i` for the past and `ʻaʻole e` for the future; directionals `mai`, `aku`, `iho`, `aʻe`; the passive `ʻia`; `ai`; and the nominaliser `ʻana`.
- **Statives and descriptions:** describing words follow the noun (`hale nui`), and stative verbs can begin a sentence (`Nani ka pua.`).
- **Pronouns:** singular, dual, and plural, with inclusive and exclusive "we" (`kāua` / `māua`, `kākou` / `mākou`).
- **Plurals by vowel lengthening:** `wahine` → `wāhine`, `kanaka` → `kānaka`, `makua` → `mākua`, `kupuna` → `kūpuna`.
- **Minimal pairs** made by an ʻokina or kahakō are cross-referenced in both entries.
- **Culture:** words such as `kapu`, `aloha`, `kuleana`, and `ʻāina` get a concise, respectful explanation, not a one-word gloss.

The review task stays the same throughout: understand the target in context. Possessive class, article, and secondary senses are reference information, not extra answers the learner must produce.

## 6. Card experience and visual design

### Front

1. A large Hawaiian target.
2. The Hawaiian example with the target highlighted (bold and underlined as well as coloured).
3. One prompt: **"What does this mean here?"**

### Answer

1. The primary English meaning, placed for quick feedback, with the part of speech.
2. The example again and its English translation.
3. One concise usage note (article, possessive class, forms, contrasts).
4. A collapsed **More** section: secondary senses, older unmarked spelling, corpus rank, and audio status.
5. Labelled word and sentence replay controls, shown only when a note has a recording, with a "Human recording" label and attribution.

### Visual specification

- Warm sand background, dark ink text, lagoon-teal and muted lehua-red accents.
- Large target text, readable examples, generous spacing, clear answer hierarchy.
- A dark mode with its own palette, contrast-checked by script (WCAG AA, 4.5:1 for body text). It responds to Anki's `nightMode` / `night_mode` classes on desktop, AnkiDroid, and AnkiMobile.
- Meaning never depends on colour alone.
- Comfortable on phones: fluid type, wrapping for long words (`kulanakauhale`, `hoʻomākaukau`), no horizontal overflow at 320 px.
- Bundled, subset WOFF2 fonts (with an `_` prefix so Anki keeps them). Works offline. Uses Anki's `<hr id=answer>` scroll anchor and standard `[sound:]` playback.
- No card JavaScript. The collapsed section uses native `<details>`.

### Review instructions

Try to understand the target before revealing the answer. Press **Again** if you missed the meaning and **Good** if you recalled it. Synonymous English is fine, and translating the whole sentence is not the pass/fail test.

## 7. Audio: feasibility (actually tested) and policy

### What was tested on 2 October 2026

| Source | Test | Result | Decision |
| --- | --- | --- | --- |
| Microsoft Edge neural voices (`edge-tts` 7.2.3) | Listed every voice | 321 voices across 75 language codes. No `haw` voice and no other Polynesian language. | No Edge audio. Another language's voice is never substituted. |
| Wikimedia Commons / Lingua Libre | Category API queries. Downloaded `LL-Q33569 (haw)-Rdgscratch is back-waʻa.wav` (CC0) and decoded it fully with ffprobe/ffmpeg 7.0.2. | 23 Lingua Libre Hawaiian recordings plus one other file. 18 are place names from a speaker who declares "good level" Hawaiian (CC BY-SA 4.0). The 5 ordinary words (`waʻa`, `lāpaki`, `pona`, `pākiʻi`, `ʻakiʻaki`) come from a speaker who declares "beginner" level (CC0). The `waʻa` sample decoded cleanly: 0.864 s, 48 kHz, mono PCM, peak −0.4 dB. | The technical pipeline works, but no recording meets the speaker policy for a vocabulary entry, so none are used. |
| Tatoeba | Per-language export and API (`has_audio`) | 161 Hawaiian sentences, 0 with audio | None available |
| Mozilla Common Voice | Languages API | 444 languages, no `haw` | None available |
| Forvo | Website requests; API documentation | The website returns a Cloudflare 403 challenge. The API is a paid plan, and its terms say "It is not allowed to cache audio pronunciations". The owner's blog counted 586 Hawaiian words with audio. | Cannot be packaged. The owner can still add Forvo audio to individual notes for personal study with his existing Yomitan/Forvo add-on; this repository never downloads or stores Forvo audio. |
| Kaniʻāina (Ulukau) | Read its Conditions of Access | Native-speaker radio interviews (*Ka Leo Hawaiʻi*, 1972–1986). Recordings are CC BY-NC-SA or CC BY-NC-ND, and access is limited to private scholarly or educational use with no onward access for others. They are long interviews, not word clips. | Not used. Possible later, with permission and fluent manual clipping. |
| Ulukau / Wehewehe / Wehi ʻŌlelo | Inspected the sites | No downloadable headword audio found. Dictionary text is copyrighted. | Not used. |
| ʻŌlelo Online | Read its terms | "All Rights Reserved"; audio requires a membership (US$5.99/month); the terms forbid copying or altering content. | Not used. |
| YouTube (for example Hawaiian Goodness) | — | Excluded by the owner | Not used. |
| Hugging Face TTS | Model API search | No `facebook/mms-tts-haw`. Only generic zero-shot voice-cloning models tagged `haw` (such as `k2-fsa/OmniVoice`). | Not used: synthetic, unreviewed for Hawaiian, needs someone's voice to clone, and the owner asked for human recordings or none. |
| espeak-ng | Repository inspection | Has Hawaiian rule files (`dictsource/haw_rules`, `haw_list`). It is a rule-based formant synthesiser. | Not used, for the same reasons. |
| ThomasLeigh/HawaiianAnki | Unpacked the package | 146 clips with no documented source | Not used. |

**Result:** no legally packageable human recording of adequate speaker level exists for the deck's words or sentences. **v1.0.0 ships with no audio: 0 of 1,500 word recordings and 0 of 1,500 sentence recordings.** The README, release notes, and every card's details section say so plainly.

### Policy for future recordings

1. Human recordings only. The speaker must be a native speaker or a self-declared fluent / "good level" speaker, and the recording must match the card text exactly.
2. The licence must permit packaging and private redistribution (CC0, CC BY, CC BY-SA, or explicit written permission). Non-commercial licences are acceptable for this personal deck only if the access terms also allow it.
3. No TTS in any language, and no voice cloning.
4. The note type already has `WordAudio`, `SentenceAudio`, and `AudioCredit` fields, so recordings can be added later without changing the model or losing review history.

### Media pipeline (in place even with zero files)

- The media manifest records, for each file: note key, role (word or sentence), spoken text, speaker and level, licence, source URL or ID, retrieval date, SHA-256, duration, and review status. It also lists rejected candidates and the reason for each.
- Downloads are cached, use timeouts and bounded retries, and run at a polite rate. Filenames are deterministic (`haw_<key>_<role>_<hash>.<ext>`).
- Every referenced file must exist in the package and decode fully with ffprobe and ffmpeg. A test fixture generated at test time proves the check works when there are zero shipped files.

## 8. Data, build, and Anki compatibility

### Canonical data

- `data/entries/*.txt` is the one editable source of truth: pipe-separated text (`|` never occurs in Hawaiian or English prose, so it is safer to hand-edit than tabs), one entry per line, split into ordered batches of 100. Each row holds: stable key, headword, part of speech, primary meaning, forms introduced, example with `{target}`, translation, usage note, secondary senses, glosses for not-yet-introduced words, and tags. Hawaiian words inside English text are written `*like this*`, so the orthography checks can find them.
- `data/names.tsv` is the allowed people and place names, with glosses.
- `data/frequency/` holds the vendored CC0 frequency list, the derived folded ranks, and the Hawaiian Wikipedia counts.
- The word list, previews, and reports are all generated from this data. Unicode is preserved exactly. Lexical identity (key) is kept separate from spelling and position.

### Package builder

- Python, run with `uv` from a locked environment. `genanki` is pinned in `pyproject.toml`.
- A dedicated note type, **Hawaiian From Zero (recognition)**, with fields: `Key`, `Position`, `Hawaiian`, `Meaning`, `PartOfSpeech`, `Example`, `ExampleTranslation`, `Notes`, `Details`, `WordAudio`, `SentenceAudio`, `AudioCredit`. The first nine are required and must not be empty. The three audio fields stay empty until a licensed recording exists.
- Fixed model and deck IDs, unique to this project. Note GUIDs come from the stable key, so corrections keep review history.
- One recognition card per note, and no reverse cards.
- New-card due order equals teaching position.
- A dedicated preset, **Hawaiian From Zero · 3 a day**, is written into the package. Its import is checked with Anki's own backend.
- The 30-card pilot package shares the full deck's IDs, so importing the full deck later adds the remaining 1,470 without disturbing pilot progress.
- Builds are reproducible from the versioned data, the `uv.lock` dependencies, the media manifest, and `SOURCE_DATE_EPOCH` (the same inputs give byte-identical packages).

### Study preset

| Setting | Default |
| --- | --- |
| New cards per day | 3 |
| Maximum reviews per day | 9,999, so a low cap never hides due reviews |
| New-card order | Ascending position (due number) |
| Reviews vs new cards | Reviews first |
| Learning steps | 1 m, 10 m |
| FSRS | Keep the user's global setting; 90% desired retention if FSRS is on |

Anki versions handle imported presets differently, so the guide tells the learner to check the preset after importing.

## 9. Deliverables

| Artifact | Contents |
| --- | --- |
| Full `.apkg` (release asset) | 1,500 notes, templates, and fonts. No audio in v1.0.0. |
| Pilot `.apkg` (release asset) | First 30 entries, IDs shared with the full deck |
| Start Here guide | First session, settings, grading, pronunciation primer, ʻokina and kahakō, pacing |
| Ordered word list | All 1,500 entries in teaching order, with meaning, example, translation, and corpus rank |
| Offline preview (release asset) | Every card as searchable HTML |
| Screenshots | Light and dark, at 320 px, 390 px, and desktop width |
| Media manifest | Shipped recordings (none in v1.0.0) and rejected candidates with reasons |
| Validation report | Automated results, Anki-backend import results, measured example-dependency rate, spot-check findings, and items still pending |
| `SOURCES.md` and `licenses/` | Every source, its licence, how it is used, and attribution |

## 10. Implementation sequence

1. **Pipeline skeleton:** `pyproject.toml` with pinned dependencies, orthography utilities, frequency extraction, validator, templates and CSS, fonts.
2. **Curriculum:** order the 1,500 headwords (frequency-informed and curated), then write meanings, examples, translations, and notes stage by stage, validating dependencies as each batch lands.
3. **Media:** run the audio policy (zero recordings qualify in v1.0.0) and generate the manifest.
4. **Build and validate:** package, run every automated check, import with Anki's backend, render every card, take screenshots, and look at them.
5. **Independent spot check:** a reviewer who did not write the content checks 50 randomly chosen notes for orthography, grammar, translation, and notes. Fix what they find, rebuild, and record the report.
6. **Publish:** documentation, word list, and sources; merge to `main`; release `v1.0.0` with the packages attached.

## 11. Validation and acceptance criteria

### Curriculum and content (automated)

- Exactly 1,500 notes and 1,500 cards in the full package; exactly 30 in the pilot.
- Positions run from 1 to 1,500 with no gaps; keys and GUIDs are unique; headword plus sense is unique; every homograph pair is declared.
- No required field is empty. Audio fields are either empty (with the manifest showing "no licensed recording") or point to a file that exists and decodes.
- Orthography: NFC throughout, ʻokina only as U+02BB, only Hawaiian letters in Hawaiian fields, capitalisation correct after an ʻokina.
- Every headword is in the reference dictionaries, or occurs at least 20 times in exactly that spelling in the CC0 corpus (listed in the validation report).
- Every example contains exactly one highlighted target, and it matches the headword or a declared form.
- The dependency rule holds (section 3), the measured rate is published, and every exception is glossed.
- The licence check passes: no example longer than four words equals a sentence or clause in the reference text (greetings and stock phrases such as *Pehea ʻoe?* inevitably coincide; they are tagged `set-phrase` and listed), and no meaning, translation, note, or example shares a run of six words, at least three of them content words, with the reference text.

### Package and Anki behaviour (automated)

- The `.apkg` passes a zip integrity test and an SQLite `integrity_check`. The media map resolves, and the fonts contain the required glyphs.
- Importing into a throwaway collection with Anki's own backend (`anki` Python package) gives the expected note and card counts, deck name, note type, and new-card order. Every card renders with no template errors. This runs twice: with `anki` 24.11 on the build host (its glibc 2.34 cannot load newer wheels) and with the current `anki` release inside a Debian container.
- Importing the same package again creates no duplicates. A corrected rebuild updates the note in place (same note ID) and keeps scheduling. Importing the full deck over the pilot adds exactly 1,470 notes.
- The preset settings that actually landed after import are recorded.

### Visual (automated plus inspection)

- Every card's front and back render at 320 px in light and dark mode with no horizontal overflow (measured in a headless browser).
- Representative screenshots at 320 px, 390 px, and desktop width, in light and dark, are downscaled to ≤ 1,280 px and actually looked at. Contrast ratios are computed for both palettes.

### Human review

- The independent 50-note spot check (section 10) is recorded, along with its fixes.
- **Native or fluent speaker review** and **real-device AnkiDroid/AnkiMobile testing** are listed as *pending* unless they actually happen. Automated checks are not presented as a substitute for them.

## 12. Licences

| Material | Licence | Treatment |
| --- | --- | --- |
| Code, templates, and original deck text (meanings, examples, translations, notes) | MIT, matching the owner's `awesome-hawaiian-language` | Written for this project |
| dohliam/hawaiian-corpus frequency and n-gram data | CC0 1.0 | Vendored with attribution |
| Hawaiian Wikipedia word counts | CC BY-SA 4.0 | Derived counts only, attributed |
| Pukui-Elbert 1986, Māmaka Kaiao, Place Names (via the Trussel scrape and the owner's CSVs) | © University of Hawaiʻi Press | Reference only: not copied, not committed |
| Andrews 1865 | Public domain | Reference only |
| Fonts (Noto Serif, Noto Sans) | SIL Open Font License 1.1 | Bundled, subset, licence included |
| Audio | — | None shipped in v1.0.0 |

`SOURCES.md` and `licenses/` hold the full list, licence texts, and attributions.

## 13. Completion definition

The deck is complete when the full 1,500-note package and the pilot are built, every automated check in section 11 passes, the independent 50-note spot check is recorded and its fixes are applied, the documentation and complete word list are published, and `v1.0.0` is released with the packages attached. Audio coverage (zero in v1.0.0), native-speaker review, and real-device testing are stated plainly as pending.

## 14. Refinements made during the build

- **Licence check.** "No example equals a dictionary example" could not hold for two- to four-word greetings (*Aloha kākou!*, *Pehea ʻoe?*), which any source phrases the same way. They are tagged `set-phrase` and listed in the validation report; no longer example matches. One ordinary sentence that matched (*ʻOno ka iʻa!*) was rewritten.
- **Headword attestation.** The dictionary CSV exports omit some common spellings (*ʻōlelo*, *kekahi*, *makuakāne*). These 59 headwords are accepted when the exact spelling occurs at least 20 times in the corpus, and they are listed.
- **Spellings.** Review moved two compounds to Pukui-Elbert's form: *kiʻi ʻoniʻoni* (film) and *kau wela* (summer). The weakly attested *lā nei* was replaced with *aia a* (when, future).
- **Authoring workflow.** Batches were written in parallel against a fixed plan (`tools/plan/`), each validated with `haw-deck batch-check`, then reviewed batch by batch by separate reviewer sessions (logs in `docs/review/`), checked with a grammar lint (`src/haw_deck/lint.py`), and finally spot-checked (`docs/SPOT_CHECK.md`).
