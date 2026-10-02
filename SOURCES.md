# Sources and licences

Every source consulted for this deck, its licence, and exactly how it is used. Full licence texts are in `licenses/`.

## Redistributed in this repository or the package

| Source | Licence | Use | Attribution |
| --- | --- | --- | --- |
| [dohliam/hawaiian-corpus](https://github.com/dohliam/hawaiian-corpus) `data/freqlist_haw.txt` (text from [Ulukau](https://ulukau.org/)) | CC0 1.0 | Vendored in `data/frequency/`; candidate ranking and the corpus rank shown on each card | "Hawaiian corpus frequency data by dohliam (CC0), derived from texts on Ulukau, the Hawaiian Electronic Library." |
| Original deck text: meanings, examples, translations, notes, guide | MIT (this repository) | Written for this project | — |
| Code and card templates | MIT (this repository) | Written for this project | — |
| Fonts: Noto Serif, Noto Sans | SIL Open Font License 1.1 | Subset WOFF2 files bundled in the package | Copyright the Noto Project Authors; `licenses/OFL-1.1.txt` |

## Used for verification only (not copied, not committed)

| Source | Licence | Use |
| --- | --- | --- |
| Pukui & Elbert, *Hawaiian Dictionary* (1986), via the owner's [awesome-hawaiian-language](https://github.com/bee-san/awesome-hawaiian-language) CSVs and [Hawaiian-Word-List](https://github.com/bee-san/Hawaiian-Word-List) | © University of Hawaiʻi Press | Build-time checks of spelling, headword existence, and `ke`-article markings. Also used for the anti-copying check, which compares this deck's text with dictionary examples and definitions. |
| Hale Kuamoʻo & ʻAha Pūnana Leo, *Māmaka Kaiao* (2003) | © University of Hawaiʻi Press | Existence and spelling checks for modern vocabulary |
| Pukui, Elbert & Mookini, *Place Names of Hawaiʻi* (1974) | © University of Hawaiʻi Press | Spelling of the place names in `data/names.tsv` |
| Andrews, *A Dictionary of the Hawaiian Language* (1865) | Public domain | Not needed for v1.0.0 |
| [gbisaga/hawaiian-word-frequency](https://github.com/gbisaga/hawaiian-word-frequency) | No licence stated | Read for comparison only |

The owner's `Hawaiian-Word-List` repository applies the Unlicense to its scraper code, and its `LICENSE` file names the dictionaries' own copyrights. The scraped dictionary text is therefore treated as the publishers' copyrighted material.

## Reviewed and not used

| Source | Reason |
| --- | --- |
| Owner's `hawaiian_top_1500.apkg` | Inspected for comparison (581 of 1,500 notes have no definition) |
| [ThomasLeigh/HawaiianAnki](https://github.com/ThomasLeigh/HawaiianAnki) | Audio and content come from Duolingo and a commercial book; the clips' origin is not documented |
| [jonthysell/HawCards](https://github.com/jonthysell/HawCards) | Lists copied from commercial products; no licence |
| [Tatoeba](https://tatoeba.org/) Hawaiian sentences | CC BY 2.0 FR, but many are ungrammatical and none has audio; all examples are written for this deck |
| AnkiWeb decks (Spoken Hawaiian, Duolingo Hawaiian) | Textbook or course content; no audio |

## Audio sources checked

None of these is used in v1.0.0. The reasons are in README section 7.

| Source | Licence or terms |
| --- | --- |
| Lingua Libre on Wikimedia Commons (23 Hawaiian files) | CC0 / CC BY-SA 4.0; rejected because of speaker level and content (place names) |
| Forvo | API terms forbid caching audio; website blocked automated access |
| Kaniʻāina (Ulukau) | CC BY-NC-SA / CC BY-NC-ND, with access limited to private scholarly or educational use and no onward access |
| ʻŌlelo Online | All rights reserved; paid membership |
| Tatoeba, Mozilla Common Voice | No Hawaiian audio |
| Microsoft Edge TTS, Hugging Face models, espeak-ng | Synthetic. Also, Edge has no Hawaiian voice. |
