from formprocessor.models import Config, FieldRule, FieldType
from formprocessor.pipeline import run


def _config() -> Config:
    return Config(
        fields=[
            FieldRule(name="email", type=FieldType.EMAIL, required=True, dedupe_key=True),
            FieldRule(name="name", type=FieldType.TEXT, required=True),
            FieldRule(name="plan", type=FieldType.ENUM, choices=("basic", "pro")),
        ]
    )


def test_pipeline_end_to_end():
    records = [
        {"email": " jane@example.com ", "name": " Jane Doe ", "plan": "PRO"},
        {"email": "JANE@EXAMPLE.COM", "name": "Jane Doe", "plan": "Pro"},
        {"email": "not-an-email", "name": "Bob", "plan": "free"},
    ]
    result = run(records, _config())

    assert result.report.total == 3
    assert result.report.kept == 1
    assert result.report.rejected == 1
    assert result.report.duplicates_removed == 1

    kept = result.records[0]
    assert kept["email"] == "jane@example.com"
    assert kept["plan"] == "pro"


def test_pipeline_issues_point_at_source_row():
    records = [{"email": "bad", "name": "", "plan": "basic"}]
    result = run(records, _config())

    assert result.report.rejected == 1
    fields = {(i.field, i.message) for i in result.report.issues}
    assert ("email", "not a valid email address") in fields
    assert ("name", "value is required") in fields


def test_pipeline_empty_input():
    result = run([], _config())
    assert result.report.total == 0
    assert result.records == []
