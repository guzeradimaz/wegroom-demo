from wegroom_bot import pricing


def test_breed_search(raw):
    f = lambda t: pricing.find_breeds(raw, t)
    assert f("Сколько стоит стрижка моего шпица?") == ["spitz"]
    assert f("той-пудель") == ["toypoodle"]
    assert f("той пудель")[0] == "toypoodle"
    assert f("пудель") == ["poodle"]
    assert f("йорк") == ["yorkie"]
    assert f("Ши-тцу") == ["shihtzu"]
    assert f("цвергшнауцер")[0] == "minischnauzer"
    assert f("метис") == ["other"]
    assert f("абырвалг") == []


def test_quote_spitz(raw):
    q = pricing.quote(raw, "complex", "spitz")
    assert (q["size"], q["coat"], q["min"], q["max"], q["weeks"]) == ("xs", "double", 65, 80, 6)
    q = pricing.quote(raw, "complex", "spitz", extras=["mats", "parasites"])
    assert (q["min"], q["max"]) == (85, 115) and len(q["lines"]) == 3


def test_quote_rules(raw):
    assert pricing.quote(raw, "nails", "newfoundland")["min"] == 25  # когти без коэффициента шерсти
    assert pricing.quote(raw, "haircut", "pug")["applicable"] is False  # короткую шерсть не стригут
    q = pricing.quote(raw, "complex", "other", size="m", coat="wire")
    assert (q["min"], q["max"]) == (100, 130)
    assert pricing.fmt_range(15, 15) == "15 BYN" and pricing.fmt_range(65, 80) == "65-80 BYN"


def test_every_combination_has_a_price(raw):
    for s in raw["services"]:
        for b in raw["breeds"]:
            for size in [x["id"] for x in raw["sizes"]]:
                q = pricing.quote(raw, s["id"], b["id"], size=size)
                assert 0 < q["min"] <= q["max"], (s["id"], b["id"], size)
