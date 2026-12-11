from formprocessor.dedupe import deduplicate


def test_deduplicate_by_single_key_keeps_first():
    records = [
        {"email": "jane@example.com"},
        {"email": "jane@example.com"},
        {"email": "bob@example.com"},
    ]
    unique, removed = deduplicate(records, ["email"])
    assert removed == 1
    assert [r["email"] for r in unique] == ["jane@example.com", "bob@example.com"]


def test_deduplicate_case_insensitive_after_cleaning():
    records = [
        {"email": "JANE@EXAMPLE.COM"},
        {"email": " jane@example.com "},
    ]
    unique, removed = deduplicate(records, ["email"])
    assert removed == 1
    assert len(unique) == 1


def test_no_keys_returns_everything():
    records = [{"a": 1}, {"a": 1}]
    unique, removed = deduplicate(records, [])
    assert removed == 0
    assert len(unique) == 2


def test_compound_key():
    records = [
        {"first": "a", "last": "b"},
        {"first": "a", "last": "c"},
        {"first": "a", "last": "b"},
    ]
    unique, removed = deduplicate(records, ["first", "last"])
    assert removed == 1
    assert len(unique) == 2
