---
name: word2excel
description: 从单个或多个 Word (.docx) 文档批量提取并汇总表格到 Excel，支持列表汇总、表单键值汇总（可传空白模板自动识别字段与取值方向）和分表导出。当用户提到 Word 表格转 Excel、批量汇总 Word 表单/登记表/问卷、从多个 docx 提取表格数据时使用。
---

# word2excel Skill

> 批量提取并汇总 Word (.docx) 文档中的表格到 Excel (.xlsx)

## 功能描述

从单个 `.docx` 或整个文件夹的 `.docx` 文档中提取表格并汇总到 Excel，只依赖 `python-docx` 和 `openpyxl`，Windows / macOS / Linux 均可直接运行，无需安装 Microsoft Word。

支持三种模式：

- **`rows`（列表型汇总，未传模板时默认）**：把单个或多个文档的数据表按表头对齐合并到同一张工作表，兼容不同文件列顺序变化、缺列/多列、合并单元格与通栏标题行。
- **`kv`（表单键值汇总，传入 `template_file` 时默认）**：面向报名表、登记表、简历、审批单等「标签 | 值」类表格，每份文档汇总为 Excel 中的一行；传入空白模板文档后，程序自动识别模板中的非空字段标签及其右侧/下方填空位，即使填写者擅自增删表格行，仍能按标签名准确提取。
- **`sheets`（分表导出）**：将每个 Word 表格导出为独立的 Excel 工作表，自动处理工作表名非法字符、31 字符截断与重名去重。

## 所属分类

`skills/word/word2excel/`

## 调用方式

```python
from skills.word import word2excel

# 1. 列表型表格汇总：把整个文件夹里的 Word 明细表合并到一张 Excel
result = word2excel('月度报表/', output_path='汇总.xlsx')

# 2. 表单型键值汇总（配合空白模板，自动适配横/竖表头与增删行）
result = word2excel(
    input_path='报名表目录/',
    output_path='报名汇总.xlsx',
    template_file='空白报名表.docx',
)

# 3. 表单型键值汇总（无模板，自动识别键值对）
result = word2excel('登记表目录/', output_path='登记汇总.xlsx', mode='kv')

# 4. 分表导出：单个或多个文档的每个表格导出到独立 Sheet
result = word2excel('报告.docx', output_path='报告表格.xlsx', mode='sheets')
```

也可以通过 `office.word.word2excel(...)` 调用。

## 参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `input_path` | str | 是 | - | 输入 `.docx` 文件或文件夹路径（自动忽略 `~$` 临时文件） |
| `output_path` | str | 否 | `'./'` | 输出目录或完整 `.xlsx` 路径，目录不存在自动创建 |
| `mode` | str | 否 | `None` | `'rows'` / `'kv'` / `'sheets'`；不传时有模板默认 `'kv'`，否则 `'rows'` |
| `template_file` | str | 否 | `None` | 空白 `.docx` 模板路径（仅 `'kv'` 模式使用） |
| `table_index` | int / list | 否 | `None` | 仅提取指定序号的表格（从 0 开始），不传则提取全部 |
| `header` | bool | 否 | `True` | `'rows'` 模式首行是否作表头对齐；`'sheets'` 模式首行是否加粗 |
| `include_source` | bool | 否 | `True` | `'rows'` / `'kv'` 模式是否附带 `来源文件`（及 `表格序号`）列 |
| `recursive` | bool | 否 | `True` | 输入为目录时是否递归扫描子目录 |

## 返回值

`dict`，包含：

- `output_file` (`str`)：生成的 `.xlsx` 文件绝对路径
- `mode` (`str`)：实际使用的模式
- `files` (`list[str]`)：成功提取的 Word 文件列表
- `skipped_files` (`list[dict]`)：跳过的文件及原因
- `tables_extracted` (`int`)：提取的表格总数
- `rows_written` (`int`)：写入的数据行数（不含表头）
- `columns` (`list[str]`)：汇总表列名（`sheets` 模式为空列表）
- `sheets` (`list[str]`)：生成的工作表名称列表

## 依赖

```bash
pip install python-docx openpyxl
```

## 原始函数

`office/lib/word/word2excel.py`
