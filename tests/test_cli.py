import csv
import json

from formprocessor.cli import main


def _write_config(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "fields": [
                    {"name": "email", "type": "email", "required": True, "dedupe_key": True},
                    {"name": "name", "type": "text", "required": True},
                ]
            }
        ),
        encoding="utf-8",
    )
    return path


def test_cli_end_to_end(tmp_path, capsys):
    input_path = tmp_path / "in.csv"
    input_path.write_text(
        "email,name\n a@b.com ,Alice\na@b.com,Alice\nbad,Bob\n", encoding="utf-8"
    )
    config_path = _write_config(tmp_path)
    output_path = tmp_path / "clean.csv"
    errors_path = tmp_path / "errors.csv"

    code = main([str(input_path), "-c", str(config_path), "-o", str(output_path), "--errors", str(errors_path)])
    assert code == 0

    with open(output_path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["email"] == "a@b.com"

    with open(errors_path, encoding="utf-8", newline="") as f:
        errors = list(csv.DictReader(f))
    assert any(e["field"] == "email" for e in errors)

    captured = capsys.readouterr().out
    assert "Kept (valid):       1" in captured
    assert "Rejected (invalid): 1" in captured
    assert "Duplicates removed: 1" in captured


def test_cli_missing_input_returns_error(tmp_path, capsys):
    config_path = _write_config(tmp_path)
    code = main(["does-not-exist.csv", "-c", str(config_path)])
    assert code == 1
    assert "not found" in capsys.readouterr().err
