"""Message catalogs: same keys, Polish fallback."""

from app.ui.catalog import CATALOGS, translate


def test_polish_and_english_have_the_same_keys():
    assert set(CATALOGS) == {"pl", "en"}
    assert set(CATALOGS["pl"]) == set(CATALOGS["en"])
    assert CATALOGS["pl"].keys() != []
    for key, value in CATALOGS["pl"].items():
        assert value.strip()
        assert CATALOGS["en"][key].strip()


def test_required_phrases_are_in_the_catalogs():
    assert CATALOGS["pl"]["missing"] == "brak danych"
    assert CATALOGS["en"]["missing"] == "no data"
    assert CATALOGS["pl"]["badge.synthetic"] == "dane syntetyczne"
    assert CATALOGS["en"]["badge.synthetic"] == "synthetic data"
    assert "disclaimer" not in CATALOGS["pl"]
    assert "disclaimer" not in CATALOGS["en"]
    assert CATALOGS["pl"]["filter.type"] == "Typ"
    assert CATALOGS["en"]["filter.type"] == "Type"
    assert CATALOGS["pl"]["type.stock"] == "akcja"
    assert CATALOGS["en"]["type.stock"] == "stock"
    assert CATALOGS["pl"]["type.etf"] == "ETF"
    assert CATALOGS["en"]["type.etf"] == "ETF"
    assert CATALOGS["pl"]["type.etc"] == "ETC"
    assert CATALOGS["en"]["type.etc"] == "ETC"
    assert CATALOGS["pl"]["error.instrument_type"].startswith("Typ musi")
    assert CATALOGS["en"]["error.instrument_type"].startswith("Type must")
    assert CATALOGS["pl"]["nav.skip"] == "Przejdź do treści"
    assert CATALOGS["en"]["nav.skip"] == "Skip to main content"
    assert CATALOGS["pl"]["nav.primary"] == "Główna nawigacja"
    assert CATALOGS["en"]["nav.primary"] == "Main navigation"
    assert CATALOGS["pl"]["nav.import"] == "Import Yahoo"
    assert CATALOGS["en"]["nav.import"] == "Yahoo Import"
    assert CATALOGS["pl"]["search.placeholder"] == "Ticker, ISIN lub nazwa"
    assert CATALOGS["en"]["search.placeholder"] == "Ticker, ISIN, or name"
    assert CATALOGS["pl"]["detail.facts"] == "Dane instrumentu"
    assert CATALOGS["en"]["detail.facts"] == "Instrument facts"


def test_size_sentence_fills_currencies_from_the_score_constant():
    """Both catalogs name the scored currencies through one placeholder."""
    from app.scoring import SIZE_CURRENCIES

    joined = ", ".join(SIZE_CURRENCIES)
    base, quote = SIZE_CURRENCIES
    for language in ("pl", "en"):
        template = CATALOGS[language]["score.size_fx"]
        assert "{currencies}" in template
        assert "{base}" in template
        assert "{quote}" in template
        assert "1 EUR" not in template
        assert "1 USD" not in template
        filled = template.format(currencies=joined, base=base, quote=quote)
        assert joined in filled
        assert f"1 {base}" in filled
        assert f"1 {quote}" in filled
        assert "{base}" not in filled
        assert "{quote}" not in filled


def test_missing_key_falls_back_to_polish_then_to_the_key():
    catalogs = {
        "pl": {"only_pl": "polski", "both": "po polsku"},
        "en": {"both": "in english"},
    }
    assert translate("en", "both", catalogs) == "in english"
    assert translate("en", "only_pl", catalogs) == "polski"
    assert translate("fr", "both", catalogs) == "po polsku"
    assert translate("en", "missing", catalogs) == "missing"
    assert translate("pl", "missing") == CATALOGS["pl"]["missing"]
    assert translate("en", "missing") == CATALOGS["en"]["missing"]
