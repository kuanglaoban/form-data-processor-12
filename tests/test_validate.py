import datetime

from formprocessor.models import FieldRule, FieldType
from formprocessor.validate import validate_value


def test_required_field_rejects_none():
    rule = FieldRule(name="email", type=FieldType.EMAIL, required=True)
    assert validate_value(None, rule) == ["value is required"]


def test_optional_field_accepts_none():
    rule = FieldRule(name="email", type=FieldType.EMAIL, required=False)
    assert validate_value(None, rule) == []


def test_email_validation():
    rule = FieldRule(name="email", type=FieldType.EMAIL)
    assert validate_value("jane@example.com", rule) == []
    assert validate_value("not-an-email", rule) == ["not a valid email address"]


def test_phone_validation():
    rule = FieldRule(name="phone", type=FieldType.PHONE)
    assert validate_value("1234567890", rule) == []
    assert validate_value("12", rule) == ["not a valid phone number"]


def test_integer_validation():
    rule = FieldRule(name="age", type=FieldType.INTEGER)
    assert validate_value(30, rule) == []
    assert validate_value("thirty", rule) == ["not a valid integer"]


def test_number_range_validation():
    rule = FieldRule(name="age", type=FieldType.NUMBER, min_value=0, max_value=150)
    assert validate_value(34.5, rule) == []
    assert validate_value(200, rule) == ["above maximum value 150"]


def test_enum_validation():
    rule = FieldRule(name="plan", type=FieldType.ENUM, choices=("basic", "pro"))
    assert validate_value("pro", rule) == []
    assert validate_value("free", rule) == ["must be one of: basic, pro"]


def test_boolean_validation():
    rule = FieldRule(name="flag", type=FieldType.BOOLEAN)
    assert validate_value(True, rule) == []
    assert validate_value("maybe", rule) == ["not a valid boolean (yes/no, true/false)"]


def test_date_validation():
    rule = FieldRule(name="d", type=FieldType.DATE, date_format="%Y-%m-%d")
    assert validate_value(datetime.date(2024, 3, 1), rule) == []
    assert validate_value("not-a-date", rule) == ["not a valid date (expected %Y-%m-%d)"]


def test_text_length_and_pattern():
    rule = FieldRule(name="code", type=FieldType.TEXT, min_length=2, max_length=4, pattern=r"[A-Z]+")
    assert validate_value("AB", rule) == []
    assert validate_value("A", rule) == ["shorter than minimum length 2"]
    assert validate_value("ABCDE", rule) == ["longer than maximum length 4"]
    assert validate_value("ab", rule) == ["does not match pattern '[A-Z]+'"]
