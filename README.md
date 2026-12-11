# formprocessor

*简体中文 · [English](README.en.md)*

一个用于**处理表单提交数据**的命令行小工具：读取 CSV / JSON / Excel 中的原始表单数据，自动完成**清洗、校验、去重、导出**，并生成一份处理摘要。零第三方依赖（Excel 为可选）。

适合把后台导出的杂乱表单数据（大小写混用、空格、手机号格式不统一、重复提交、缺字段、非法邮箱……）快速整理成干净、可信的数据。

---

## 功能

- **清洗**：去除首尾空格、合并多余空白、邮箱统一小写、手机号只保留数字和 `+`、布尔值归一化（`yes/on/1` → `true`）、枚举大小写归一化、日期解析等。
- **校验**：按字段类型校验（邮箱 / 手机号 / 整数 / 数字 / 布尔 / 日期 / 枚举 / 文本长度 / 正则），并标注必填项。
- **去重**：按可配置的键（通常是邮箱）去重，清洗后再比较，`" jane@x.com "` 与 `"JANE@X.COM"` 会被判定为同一条。
- **导出**：干净数据导出为 CSV / JSON，校验错误可单独导出为 CSV。
- **摘要报告**：总条数、保留、拒绝、去重数一目了然。

## 安装

要求 Python 3.9+。克隆后即可使用（核心功能无第三方依赖）：

```bash
git clone https://github.com/kuanglaoban/form-data-processor-12.git
cd form-data-processor-12
pip install -e .          # 安装 `formprocessor` 命令（开发模式）
```

如需读取 Excel（`.xlsx`）：

```bash
pip install -e ".[excel]"
```

## 快速开始

`examples/` 目录下已经准备好了示例数据和配置，可以直接跑通：

```bash
formprocessor examples/submissions.csv \
  -c examples/config.json \
  -o clean.csv \
  --errors errors.csv
```

输出示例：

```
Input records:      5
Kept (valid):       3
Rejected (invalid): 1
Duplicates removed: 1
Cleaned data ->     clean.csv
```

不安装也可直接用模块方式运行：

```bash
python -m formprocessor examples/submissions.csv -c examples/config.json -o clean.csv
```

## 配置文件

配置文件用 JSON 声明**有哪些字段**以及**每个字段怎么清洗和校验**（`examples/config.json`）：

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

### 字段类型（`type`）

| 类型      | 说明                                                     |
| --------- | -------------------------------------------------------- |
| `text`    | 普通文本，可配 `min_length` / `max_length` / `pattern`   |
| `email`   | 邮箱格式校验，自动转小写                                 |
| `phone`   | 手机号 / 电话，只保留数字与开头的 `+`                    |
| `integer` | 整数，自动去掉千分位逗号                                 |
| `number`  | 数字，可配 `min_value` / `max_value`                     |
| `boolean` | 布尔，`yes/no`、`true/false`、`1/0`、`on/off` 均可识别   |
| `date`    | 日期，用 `date_format` 指定格式（Python `strftime` 语法）|
| `enum`    | 枚举，`choices` 列出合法值，大小写不敏感归一化           |

### 通用规则

| 键            | 含义                                          |
| ------------- | --------------------------------------------- |
| `required`    | 是否必填（默认 `false`）                      |
| `dedupe_key`  | 是否作为去重键（通常设为邮箱，默认 `false`）  |
| `pattern`     | 额外正则校验（Python 正则，`fullmatch`）      |
| `min_length` / `max_length` | 文本长度范围                     |
| `min_value` / `max_value`   | 数字取值范围                      |
| `date_format` | 日期格式（仅 `date` 类型）                    |

## 命令行参数

```
formprocessor INPUT -c CONFIG [选项]

位置参数：
  INPUT                 输入文件（.csv / .json / .xlsx）

必需参数：
  -c, --config CONFIG   字段与规则的 JSON 配置文件

可选参数：
  -o, --output PATH     干净数据输出文件（默认 clean.csv）
  --errors PATH         校验错误输出 CSV（可选）
  --report PATH         摘要报告输出 JSON（可选）
  --quiet               不打印命令行摘要
```

## 作为库使用

核心流水线被拆成纯函数，可以直接 import 复用：

```python
from formprocessor import Config, FieldRule, FieldType
from formprocessor.pipeline import run

config = Config(fields=[
    FieldRule(name="email", type=FieldType.EMAIL, required=True, dedupe_key=True),
])

records = [{"email": " a@b.com "}, {"email": "a@b.com"}, {"email": "bad"}]
result = run(records, config)

print(result.records)             # 清洗并去重后的数据
print(result.report.to_dict())    # 摘要统计
```

## 项目结构

```
form-data-processor/
├── src/formprocessor/          # 源码（src 布局，便于安装与测试）
│   ├── models.py               # 数据模型：字段规则、记录、报告
│   ├── clean.py                # 清洗 / 归一化
│   ├── validate.py             # 校验
│   ├── dedupe.py               # 去重
│   ├── loader.py               # 读取 CSV / JSON / Excel
│   ├── export.py               # 写出 CSV / JSON
│   ├── pipeline.py             # 编排：清洗 → 校验 → 去重
│   ├── config.py               # 加载 JSON 配置
│   ├── cli.py                  # 命令行入口
│   └── __main__.py             # python -m formprocessor
├── tests/                      # pytest 测试
├── examples/                   # 示例数据与配置
├── pyproject.toml              # 打包与依赖配置
├── LICENSE
├── README.md                   # 中文说明
└── README.en.md                # English README
```

## 测试

```bash
pip install -e ".[dev]"
pytest
```

## License

[MIT](LICENSE)
