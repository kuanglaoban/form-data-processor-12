import json

from formprocessor.loader import load_records, records_to_jsonable


def test_load_csv(tmp_path):
    path = tmp_path / "subs.csv"
    path.write_text("email,name\n a@b.com ,Alice\nc@d.com,Bob\n", encoding="utf-8")
    records = load_records(path)
    assert records == [
        {"email": " a@b.com ", "name": "Alice"},
        {"email": "c@d.com", "name": "Bob"},
    ]


def test_load_json(tmp_path):
    path = tmp_path / "subs.json"
    path.write_text(json.dumps([{"email": "a@b.com"}]), encoding="utf-8")
    assert load_records(path) == [{"email": "a@b.com"}]


def test_load_missing_file_raises(tmp_path):
    import pytest

    with pytest.raises(FileNotFoundError):
        load_records(tmp_path / "nope.csv")


def test_load_unsupported_extension(tmp_path):
    import pytest

    path = tmp_path / "data.txt"
    path.write_text("hi", encoding="utf-8")
    with pytest.raises(ValueError):
        load_records(path)


def test_records_to_jsonable_converts_booleans_and_none():
    records = [{"flag": True, "empty": None, "n": 3}]
    assert records_to_jsonable(records) == [
        {"flag": "yes", "empty": "", "n": "3"}
    ]
