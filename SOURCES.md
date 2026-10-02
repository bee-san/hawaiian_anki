# Sources and licences

Every source consulted for this deck, its licence, and exactly how it is used in v1.0.0. Licence
texts and notices are in [`licenses/`](licenses/README.md).

## Redistributed in this repository or the package

| Source | Licence | Use | Attribution |
| --- | --- | --- | --- |
| [dohliam/hawaiian-corpus](https://github.com/dohliam/hawaiian-corpus) `data/freqlist_haw.txt` (commit `a157cbc`, text from [Ulukau](https://ulukau.org/)) | CC0 1.0 | Vendored as `data/frequency/freqlist_haw.txt` (SHA-256 `aae3b34c…6fefd4`); folded ranks in `folded_ranks.tsv`; candidate ranking and the corpus rank on each card | "Hawaiian corpus frequency data by dohliam (CC0), derived from texts on Ulukau, the Hawaiian Electronic Library." |
| [Hawaiian Wikipedia](https://haw.wikipedia.org/) dump `hawwiki-20261001-pages-articles` | CC BY-SA 4.0 | Word counts for the deck's spellings only (`data/frequency/hawiki_counts.tsv`), a modern-orthography cross-check; no article text is stored | "Counts derived from Hawaiian Wikipedia, by its contributors, CC BY-SA 4.0." |
| Original deck text: meanings, examples, translations, notes, guide | MIT (this repository) | Written for this project | — |
| Code and card templates | MIT (this repository) | Written for this project | — |
| Fonts: [Noto Serif, Noto Sans](https://github.com/notofonts/notofonts.github.io) | SIL Open Font License 1.1 | Subset WOFF2 files bundled in the package | Copyright the Noto Project Authors; `licenses/OFL-1.1-Noto.txt` |

## Used for verification only (not copied, not committed)

| Source | Licence | Use |
| --- | --- | --- |
| Pukui & Elbert, *Hawaiian Dictionary* (1986), via the owner's [awesome-hawaiian-language](https://github.com/bee-san/awesome-hawaiian-language) CSVs | © University of Hawaiʻi Press | Build-time checks: headword existence and spelling, "(preceded by ke)" article markings, and the anti-copying checks (no six-word run shared with any definition; no example equal to a sentence in the dictionary text). Reviewers also consulted it to verify notes. |
| Hale Kuamoʻo & ʻAha Pūnana Leo, *Māmaka Kaiao* (2003) | © University of Hawaiʻi Press | Existence and spelling of modern vocabulary (*kamepiula*, *kelepona*, *pūnaewele* …) |
| Combined Hawaiian Dictionary (Trussel), via [Hawaiian-Word-List](https://github.com/bee-san/Hawaiian-Word-List) | Scraper: Unlicense; data: the dictionaries' own copyrights | Additional headword existence check |
| Pukui, Elbert & Mookini, *Place Names of Hawaiʻi* (1974) | © University of Hawaiʻi Press | Spelling of the place names in `data/names.tsv` |
| dohliam bigram/trigram lists | CC0 1.0 | Checking that multi-word expressions are attested (read only, not vendored) |
| [gbisaga/hawaiian-word-frequency](https://github.com/gbisaga/hawaiian-word-frequency) | No licence stated | Read for comparison only |

The owner's `Hawaiian-Word-List` repository applies the Unlicense to its scraper code, and its
`LICENSE` file names the dictionaries' own copyrights. The scraped dictionary text is therefore
treated as the publishers' copyrighted material.

59 headwords are spelled in a way that the dictionary exports do not list (for example *ʻōlelo*,
*kekahi*, *makuakāne*); each occurs at least 20 times in exactly that spelling in the CC0 corpus.
They are listed in [`docs/VALIDATION.md`](docs/VALIDATION.md).

## Reviewed and not used

| Source | Reason |
| --- | --- |
| Owner's `hawaiian_top_1500.apkg` | Inspected for comparison (581 of 1,500 notes have no definition) |
| [ThomasLeigh/HawaiianAnki](https://github.com/ThomasLeigh/HawaiianAnki) | Audio and content come from Duolingo and a commercial book; the clips' origin is not documented |
| [jonthysell/HawCards](https://github.com/jonthysell/HawCards) | Lists copied from commercial products; no licence |
| [Tatoeba](https://tatoeba.org/) Hawaiian sentences | CC BY 2.0 FR, but many are ungrammatical and none has audio; all examples are written for this deck |
| AnkiWeb decks (Spoken Hawaiian, Duolingo Hawaiian) | Textbook or course content; no audio |

## Audio sources checked

None of these is used in v1.0.0. The reasons are in README section 7, and each candidate is listed
in [`media/manifest.json`](media/manifest.json).

| Source | Licence or terms |
| --- | --- |
| Lingua Libre on Wikimedia Commons (23 Hawaiian files) and `Haw-oumuamua.oga` | CC0 / CC BY-SA 4.0; rejected because of speaker level (*waʻa* is the only deck word, from a self-declared beginner) or content (place names) |
| Forvo | API terms forbid caching audio; the website blocked automated access |
| Kaniʻāina (Ulukau) | CC BY-NC-SA / CC BY-NC-ND, with access limited to private scholarly or educational use and no onward access |
| ʻŌlelo Online | All rights reserved; paid membership |
| Tatoeba, Mozilla Common Voice | No Hawaiian audio |
| Microsoft Edge TTS, Hugging Face models, espeak-ng | Synthetic. Edge has no Hawaiian voice. |
| YouTube | Excluded by the owner |
