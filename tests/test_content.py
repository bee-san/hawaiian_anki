from haw_deck import entries as E
from haw_deck import ortho, validate


def test_okina_lookalikes_are_rejected():
    for bad in ["Hawai'i", "Hawai‘i", "Hawai’i", "Hawaiʼi", "Hawai`i"]:
        assert ortho.check_hawaiian(bad), bad
    assert ortho.check_hawaiian("Hawaiʻi") == []


def test_combining_macron_and_nfc():
    decomposed = "ka\u0304ne"  # k a + combining macron n e
    problems = ortho.check_hawaiian(decomposed)
    assert any("NFC" in p or "U+0304" in p for p in problems)
    assert ortho.check_hawaiian("kāne") == []


def test_non_hawaiian_letters_rejected():
    assert ortho.check_hawaiian("Hele au i Tahiti.", sentence=True)
    assert ortho.check_hawaiian("Hele au i Kahiki.", sentence=True) == []


def test_capitalisation_after_okina():
    assert ortho.check_hawaiian("ʻaʻole.", sentence=True)
    assert ortho.check_hawaiian("ʻAʻole.", sentence=True) == []
    assert ortho.check_hawaiian("ʻaʻOle.")


def test_fold_and_article_rule():
    assert ortho.fold("ʻŌlelo") == "olelo"
    assert ortho.ke_article("kumu") == "ke"
    assert ortho.ke_article("ʻāina") == "ka"  # the ʻokina is a consonant
    assert ortho.ke_article("hale") == "ka"


def _entry(key, headword, example, note="Note.", forms="", pos="n", tags="x"):
    return E.parse_line(
        f"{key}|{headword}|{pos}|meaning {key}|{forms}|{example}|Translation.|{note}||{tags}", "t.txt:1"
    )


def test_dependency_rule_and_targets():
    items = [_entry("hale", "hale", "{Hale}.")]
    items += [_entry(f"f{i}", f"hale", "{Hale}.", tags="homograph") for i in range(0)]
    items.append(_entry("nui", "nui", "{Nui} ka hale.", note="Also here: *ka* = the.", pos="vs"))
    for i, e in enumerate(items, 1):
        e.position = i
    r = validate.validate(items, [], partial=True)
    assert not [m for m in r.errors if "not-yet" in m or "gloss" in m], r.errors

    bad_target = [_entry("hale", "hale", "{Nui} ka hale.", note="Also here: *nui* = big, *ka* = the.")]
    bad_target[0].position = 1
    r = validate.validate(bad_target, [], partial=True)
    assert any("not the headword" in m for m in r.errors)


def test_homographs_must_be_tagged():
    items = [_entry("wai-a", "wai", "{Wai}."), _entry("wai-b", "wai", "{Wai}.")]
    for i, e in enumerate(items, 1):
        e.position = i
    r = validate.validate(items, [], partial=True)
    assert any("homograph" in m for m in r.errors)


def test_real_curriculum_is_valid():
    r = validate.run()
    assert r.ok, r.errors[:10]
    assert r.stats["entries"] == 1500
    assert r.stats["single_new_rate"] >= 0.9
