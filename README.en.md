# formprocessor

*[简体中文](README.md) · English*

A small command-line tool for **processing form submission data**: it reads raw form data from CSV / JSON / Excel, then **cleans, validates, deduplicates and exports** it, with a one-line summary. Zero third-party dependencies (Excel support is optional).

It turns messy exports from a form backend — mixed casing, stray whitespace, inconsistent phone formats, duplicate submissions, missing fields, invalid emails — into clean, trustworthy data.

---

## Features

- **Cleaning**: trims whitespace, collapses repeated spaces, lowercases emails, keeps only digits (and a leading `+`) in phone numbers, normalises booleans (`yes/on/1` → `true`), normalises enum case, parses dates, and more.
- **Validation**: validates per field type (email / phone / integer / number / boolean / date / enum / text length / regex) and flags required fields.
- **Deduplication**: removes duplicates keyed on a configurable field (usually the email), comparing *after* cleaning so `" jane@x.com "` and `"JANE@X.COM"` count as the same submission.
- **Export**: writes clean data to CSV / JSON, and can write validation errors to a separate CSV.
- **Summary report**: total, kept, rejected and deduplicated counts at a glance.

## Installation

Requires Python 3.9+. Clone and use (the core has no third-party dependencies):

```bash
git clone https://github.com/kuanglaoban/form-data-processor-12.git
cd form-data-processor-12
pip install -e .          # installs the `formprocessor` command (editable mode)
```

To read Excel (`.xlsx`) files:

```bash
pip install -e ".[excel]"
```

## Quick start

The `examples/` directory ships with sample data and a config you can run straight away:

```bash
formprocessor examples/submissions.csv \
  -c examples/config.json \
  -o clean.csv \
  --errors errors.csv
```

Sample output:

```
Input records:      5
Kept (valid):       3
Rejected (invalid): 1
Duplicates removed: 1
Cleaned data ->     clean.csv
```

You can also run it without installing, as a module:

```bash
python -m formprocessor examples/submissions.csv -c examples/config.json -o clean.csv
```

## Configuration

The config declares **which fields exist** and **how each one is cleaned and validated** (see `examples/config.json`):

```json
{
  "fields": [
    { "name": "email", "type": "email", "required": true, "dedupe_key": true },
    { "name": "name",  "type": "text", "required": true, "max_length": 100 },
    { "name": "phone", "type": "phone" },
    { "name": "age",   "type": "integer", "min_value": 0, "max_value": 150 },
    { "name": "plan",  "type": "enum", "required": true, "choices": ["basic", "pro", "enterprise"] },
    { "name": "newsletter", "type": "boolean" },
    { "name": "signed_up_on", "type": "date", "date_format": "%Y-%m-%d" }
  ]
}
```

### Field types (`type`)

| Type      | Description                                                     |
| --------- | --------------------------------------------------------------- |
| `text`    | Plain text; supports `min_length` / `max_length` / `pattern`    |
| `email`   | Validates email format, lowercases automatically                |
| `phone`   | Phone number; keeps only digits and a leading `+`               |
| `integer` | Integer; strips thousands separators automatically              |
| `number`  | Number; supports `min_value` / `max_value`                      |
| `boolean` | Boolean; recognises `yes/no`, `true/false`, `1/0`, `on/off`     |
| `date`    | Date; `date_format` sets the format (Python `strftime` syntax)  |
| `enum`    | Enum; `choices` lists allowed values, matched case-insensitively|

### Common rules

| Key                       | Meaning                                        |
| ------------------------- | ---------------------------------------------- |
| `required`                | Is the field required? (default `false`)       |
| `dedupe_key`              | Use as the deduplication key (default `false`) |
| `pattern`                 | Extra regex check (Python regex, `fullmatch`)  |
| `min_length` / `max_length` | Text length range                            |
| `min_value` / `max_value`   | Numeric value range                          |
| `date_format`             | Date format (`date` type only)                 |

## Command-line options

```
formprocessor INPUT -c CONFIG [options]

positional arguments:
  INPUT                 Input file (.csv / .json / .xlsx)

required arguments:
  -c, --config CONFIG   JSON config describing fields and rules

optional arguments:
  -o, --output PATH     Output file for clean records (default: clean.csv)
  --errors PATH         CSV file for validation errors (optional)
  --report PATH         JSON file for the summary report (optional)
  --quiet               Suppress the human-readable summary on stdout
```

## Use as a library

The pipeline is split into pure functions you can import and reuse directly:

```python
from formprocessor import Config, FieldRule, FieldType
from formprocessor.pipeline import run

config = Config(fields=[
    FieldRule(name="email", type=FieldType.EMAIL, required=True, dedupe_key=True),
])

records = [{"email": " a@b.com "}, {"email": "a@b.com"}, {"email": "bad"}]
result = run(records, config)

print(result.records)             # cleaned and deduplicated records
print(result.report.to_dict())    # summary statistics
```

## Project structure

```
form-data-processor-12/
├── src/formprocessor/          # source (src layout, easy to install and test)
│   ├── models.py               # data models: field rules, records, report
│   ├── clean.py                # cleaning / normalisation
│   ├── validate.py             # validation
│   ├── dedupe.py               # deduplication
│   ├── loader.py               # read CSV / JSON / Excel
│   ├── export.py               # write CSV / JSON
│   ├── pipeline.py             # orchestration: clean → validate → dedupe
│   ├── config.py               # load JSON config
│   ├── cli.py                  # command-line entry point
│   └── __main__.py             # python -m formprocessor
├── tests/                      # pytest tests
├── examples/                   # sample data and config
├── pyproject.toml              # packaging and dependency config
├── LICENSE
├── README.md                   # 简体中文 README
└── README.en.md                # English README
```

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## License

[MIT](LICENSE)
