"""setup_database.py forwards adoption and leaves seeding to --seed."""

import setup_database


def test_adopt_existing_is_forwarded(monkeypatch, capsys):
    seen = {}

    def fake_init_db(adopt_existing=False):
        seen["adopt"] = adopt_existing

    monkeypatch.setattr(setup_database, "init_db", fake_init_db)
    monkeypatch.setattr("sys.argv", ["setup_database.py", "--adopt-existing"])
    setup_database.main()
    assert seen == {"adopt": True}
    assert "Sample data" not in capsys.readouterr().out


def test_default_setup_does_not_adopt(monkeypatch):
    seen = {}

    def fake_init_db(adopt_existing=False):
        seen["adopt"] = adopt_existing

    monkeypatch.setattr(setup_database, "init_db", fake_init_db)
    monkeypatch.setattr("sys.argv", ["setup_database.py"])
    setup_database.main()
    assert seen == {"adopt": False}
