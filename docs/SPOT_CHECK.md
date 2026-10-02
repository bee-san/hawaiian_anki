# Independent 50-note spot check

## Method

- Sample: 50 notes drawn at random with a fixed seed: `random.Random(20261002).sample(range(1, 1501), 50)`, sorted.
  By stage: 1–100: 2, 101–500: 13, 501–1,000: 17, 1,001–1,500: 18.
- Reviewer: a separate AI review session that had not written or edited any entry. It received only the 50 notes,
  read-only access to the reference dictionaries (Pukui-Elbert, Māmaka Kaiao) and the CC0 corpus, and reported
  findings without editing. The fixes were then applied separately and checked against the dictionaries.
- Checked for each note: ʻokina and kahakō in every word, grammar and naturalness of the example, the primary
  meaning, the translation, and the accuracy of the note.
- **This is not a native-speaker review.** Native or fluent speaker review remains pending.

## Result

- Notes checked: 50. OK: 42. With minor issues only: 8. With errors: 0.
- Fixes applied: 9 field changes in 8 notes (all 8 minor findings). After the fixes the full content
  validation, grammar lint, package build, Anki-backend import checks and rendering checks were re-run and pass
  (see [`VALIDATION.md`](VALIDATION.md)).
- Every suggested fix that cited a dictionary was verified there first: *kaupoku* is Pukui-Elbert's main form
  (*kaupaku* is listed as a common variant); *pō-* means "time of, state of" and lists *pōpilikia*; Māmaka Kaiao
  gives *mea hana keaka* for actor; the English–Hawaiian side gives *papa kuhikuhi mea ʻai* for a menu; both
  dictionaries give *kālana kākau* for notebook. For the cold drink, the example was simplified instead of
  introducing a new word.

## Sample

| # | key | Hawaiian | verdict |
| ---: | --- | --- | --- |
| 28 | ke | ke | OK |
| 33 | hele | hele | OK |
| 106 | loaa | loaʻa | OK |
| 155 | nana | nānā | OK |
| 171 | moena | moena | minor — fixed |
| 192 | kope | kope | OK |
| 225 | nawaliwali | nāwaliwali | OK |
| 235 | maalahi | maʻalahi | OK |
| 263 | hoku | hōkū | minor — fixed |
| 290 | pulelehua | pulelehua | OK |
| 294 | limu | limu | OK |
| 330 | kauka | kauka | OK |
| 427 | kala-mai | kala mai | OK |
| 439 | hookomo | hoʻokomo | OK |
| 491 | poohiwi | poʻohiwi | OK |
| 534 | olelo-noeau | ʻōlelo noʻeau | OK |
| 547 | mea-inu | mea inu | minor — fixed |
| 558 | malaki | Malaki | OK |
| 586 | loi | loʻi | OK |
| 649 | makepono | makepono | OK |
| 668 | hoouka | hoʻouka | OK |
| 691 | naha | nahā | OK |
| 724 | kaupaku | kaupaku | minor — fixed |
| 759 | hala | hala | OK |
| 776 | ulua | ulua | OK |
| 802 | kauwela | kau wela | OK |
| 832 | hooilina | hoʻoilina | OK |
| 870 | kalele | kālele | OK |
| 922 | umeke | ʻumeke | OK |
| 930 | kahili | kāhili | OK |
| 977 | kulana | kūlana | OK |
| 990 | olelo-makuahine | ʻōlelo makuahine | OK |
| 1006 | aia-hoi | aia hoʻi | OK |
| 1021 | hoowalewale | hoʻowalewale | OK |
| 1050 | moiwahine | mōʻīwahine | OK |
| 1059 | hookahuli | hoʻokahuli | OK |
| 1109 | popilikia | pōpilikia | minor — fixed |
| 1214 | iliahi | ʻiliahi | OK |
| 1247 | ohia-ai | ʻōhiʻa ʻai | OK |
| 1253 | kapuahi | kapuahi | OK |
| 1277 | keaka | keaka | minor — fixed |
| 1299 | huahana | huahana | OK |
| 1316 | papa-kuhikuhi | papa kuhikuhi | minor — fixed |
| 1333 | kaniuhu | kaniʻuhū | OK |
| 1388 | hakoko | hākōkō | OK |
| 1396 | mahi-kalo | mahi kalo | OK |
| 1410 | puke-kakau | puke kākau | minor — fixed |
| 1425 | hoopili | hoʻopili | OK |
| 1435 | pohihihi | pohihihi | OK |
| 1476 | hamo | hamo | OK |

## Findings (as reported)

| # | key | severity | field | problem | suggested fix |
| --- | --- | --- | --- | --- | --- |
| 171 | moena | MINOR | meaning | The primary sense taught by the example and the note is "mat" (Pukui-Elbert sense 1; "couch, bed" is sense 2), but the meaning field lists "bed" first, so the quick-feedback line contradicts the example. | Meaning: `mat; bed` |
| 263 | hoku | MINOR | note | "Both kahakō are long" is muddled: the kahakō is the length mark, not the thing that is long. | Note: `Both vowels are long: hō-kū. *Hōkūleʻa*, the voyaging canoe, is named after the star Arcturus.` |
| 547 | mea-inu | MINOR | example / translation | *anu* is "cool, cold" chiefly of weather or feeling cold; for a cold drink the dictionaries use *huʻihuʻi* (PE: *ke kīʻaha wai huʻihuʻi* "the cup of cold water"; *mea inu hoʻohuʻihuʻi* "iced drink"). The example is understandable but not the idiomatic phrasing. | Example: `Makemake au i kekahi {mea inu} huʻihuʻi.` (translation unchanged). If *huʻihuʻi* is not yet introduced at position 547, gloss it in the note: `Also here: *huʻihuʻi* = cold, chilled.` |
| 724 | kaupaku | MINOR | note | Pukui-Elbert's main headword is *kaupoku* ("Common variant of kaupoku" is the whole *kaupaku* entry), Māmaka Kaiao uses only *kaupoku*, and the corpus has *kaupoku* 77 vs *kaupaku* 42. The learner will meet *kaupoku* and should be told it is the same word. | Note: `Starts with k, so *ke kaupaku*. Also spelled *kaupoku*, the form used in the dictionaries. Originally the ridgepole of a thatched house.` |
| 1109 | popilikia | MINOR | note | Etymology is imprecise: the first element is the prefix *pō-* "time of, state of" (PE lists *pōpilikia* under *pō-* alongside *pōʻino*, *pōmaikaʻi*), not the noun *pō*; and "a far greater trouble" overstates the contrast, since *pilikia* itself covers "tragedy, adversity, affliction". | Note: `*pō-* (state of) + *pilikia* (trouble): serious trouble, calamity; stronger than everyday *pilikia*. Compare *pōʻino* (misfortune). Takes *ka*: *ka pōpilikia*.` |
| 1277 | keaka | MINOR | note | "*mea keaka* = actor" is not attested. Pukui-Elbert and Māmaka Kaiao both give *mea hana keaka* (actor), *hana keaka* (to act; a play), and the corpus bigrams show *hana keaka* but no *mea keaka*. | Note: `From English "theatre". *hale keaka* = theatre building; *hana keaka* = to act, a play; *mea hana keaka* = actor.` |
| 1316 | papa-kuhikuhi | MINOR | note / meaning | On its own, *papa kuhikuhi* is "table of contents, index, schedule, directory, program, timetable" (PE); the restaurant menu is *papa kuhikuhi meaʻai* in Pukui-Elbert, and bare *papa kuhikuhi* = menu is Māmaka Kaiao's computer-menu sense. The example still works, but the note should give the full term. | Note: `*papa* = list, board; *kuhikuhi* = to point out. In a book, the table of contents; in a restaurant, the menu, in full *papa kuhikuhi meaʻai*; on a computer, a menu.` |
| 1410 | puke-kakau | MINOR | headword / note | *puke kākau* is not a headword in Pukui-Elbert or Māmaka Kaiao (both give *kālana kākau* for notebook, tablet) and occurs once in the corpus bigrams. It is a transparent, usable compound, but the note should name the dictionary term so the entry is auditable and the learner recognises it. | Note: `*kākau* = to write. The dictionaries also give *kālana kākau* (writing tablet, notebook). Books are a-class: *kaʻu puke kākau*.` |

## Changes applied

| key | field | before | after |
| --- | --- | --- | --- |
| moena | meaning | bed; mat | mat; bed |
| hoku | note | Both kahakō are long. *Hōkūleʻa*, the voyaging canoe, is named after the star Arcturus. | Both vowels are long: *hō-kū*. *Hōkūleʻa*, the voyaging canoe, is named after the star Arcturus. |
| mea-inu | example | Makemake au i kekahi {mea inu} anu. | Makemake au i kekahi {mea inu}. |
| mea-inu | translation | I want a cold drink. | I want something to drink. |
| kaupaku | note | Starts with k, so *ke kaupaku*. Originally the ridgepole of a thatched house. | Starts with k, so *ke kaupaku*. Also spelled *kaupoku*, the main dictionary form. Its first sense is the ridgepole of a house. |
| popilikia | note | *pō* + *pilikia* (trouble): a far greater trouble than *pilikia*. Takes *ka*: *ka pōpilikia*. | *pō-* (time of, state of) + *pilikia* (trouble): serious trouble, a calamity; stronger than everyday *pilikia*. Compare *pōʻino* (misfortune). |
| keaka | note | From English "theatre". *hale keaka* = theatre building, *keaka* = a play; *mea keaka* = actor. | From English "theatre". *hale keaka* = theatre building; *hana keaka* = to act; *mea hana keaka* = actor. |
| papa-kuhikuhi | note | *papa* = list, board; *kuhikuhi* = to point out. In a restaurant it is the menu; in a book, the table of contents. | *papa* = list, board; *kuhikuhi* = to point out. In a book, the table of contents; at a restaurant, the menu (in full *papa kuhikuhi meaʻai*); on a computer, a menu. |
| puke-kakau | note | *kākau* = to write. Books are a-class: *kaʻu puke kākau*. | *kākau* = to write. The dictionaries give *kālana kākau* (notebook, tablet) for the same thing. Books are a-class: *kaʻu puke kākau*. |
