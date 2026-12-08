"""setup_database.py forwards adoption and leaves seeding to --seed."""

import setup_database


def test_adopt_existing_is_forwarded(monkeypatch, capsys):
    seen = {}

    def fake_init_db(adopt_existing=False):
        seen["adopt"] = adopt_existing

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), fake_init_db, lambda _db: None),
    )
    setup_database.main(["--adopt-existing"])
    assert seen == {"adopt": True}
    assert "Sample data" not in capsys.readouterr().out


def test_default_setup_does_not_adopt(monkeypatch):
    seen = {}

    def fake_init_db(adopt_existing=False):
        seen["adopt"] = adopt_existing

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), fake_init_db, lambda _db: None),
    )
    setup_database.main([])
    assert seen == {"adopt": False}
