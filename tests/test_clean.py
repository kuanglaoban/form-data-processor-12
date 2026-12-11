from formprocessor.clean import clean_record, clean_value
from formprocessor.models import FieldRule, FieldType


def test_text_collapses_whitespace():
    rule = FieldRule(name="name", type=FieldType.TEXT)
    assert clean_value("  Jane   Doe  ", rule) == "Jane Doe"


def test_email_is_lowercased_and_trimmed():
    rule = FieldRule(name="email", type=FieldType.EMAIL)
    assert clean_value("  Jane@Example.COM ", rule) == "jane@example.com"


def test_phone_keeps_digits_and_leading_plus():
    rule = FieldRule(name="phone", type=FieldType.PHONE)
    assert clean_value("123-456-7890", rule) == "1234567890"
    assert clean_value("+86 138 0013 8000", rule) == "+8613800138000"


def test_integer_strips_thousands_separators():
    rule = FieldRule(name="age", type=FieldType.INTEGER)
    assert clean_value("1,234", rule) == 1234


def test_boolean_normalises_common_spellings():
    rule = FieldRule(name="flag", type=FieldType.BOOLEAN)
    assert clean_value("YES", rule) is True
    assert clean_value("off", rule) is False


def test_enum_normalises_case():
    rule = FieldRule(name="plan", type=FieldType.ENUM, choices=("Basic", "Pro"))
    assert clean_value("PRO", rule) == "Pro"


def test_empty_value_becomes_none():
    rule = FieldRule(name="x", type=FieldType.TEXT)
    assert clean_value("   ", rule) is None
    assert clean_value(None, rule) is None


def test_clean_record_preserves_unknown_fields():
    rules = {"name": FieldRule(name="name", type=FieldType.TEXT)}
    record = {"name": "  Bob  ", "extra": " keep "}
    assert clean_record(record, rules) == {"name": "Bob", "extra": " keep "}
