---
name: excel2word
description: 把 Excel 工作表转换为 Word 表格文档，每个工作表一个章节，表头加粗、表格带边框，支持指定工作表与输出路径。当用户提到 Excel 转 Word、表格放进 Word、Excel 数据生成 Word 文档时使用。
---

# excel2word Skill

> 把 Excel 工作表转换成 Word 里的表格文档

## 功能描述

把每个工作表转换成 Word 里的一个章节：工作表名称作为标题，
数据变成带边框的表格，首行默认加粗作为表头。
默认转换全部可见工作表，隐藏工作表自动跳过。
转换结果是 .docx，还可以在 Word 里继续编辑——
这是和 `excel2pdf`（输出 PDF，适合打印定稿）的主要区别。

## 所属分类

`skills/excel/excel2word/`

## 调用方式

```python
from skills.excel import excel2word

excel2word(
    excel_path='客户名单.xlsx',
    output_path='客户名单.docx',
)
```

## 参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `excel_path` | str | 是 | - | 需要转换的 Excel 路径，支持 .xlsx / .xlsm |
| `output_path` | str | 否 | `'./'` | 输出目录或完整 .docx 文件路径；为目录时自动命名为 `<Excel文件名>.docx` |
| `sheet_names` | str \| list | 否 | `None` | 要转换的工作表，单个名称或名称列表；默认全部可见工作表 |
| `header` | bool | 否 | `True` | 第一行是否作为表头加粗 |
| `table_style` | str | 否 | `'Table Grid'` | Word 表格样式名 |

## 返回值

`dict`，包含 `output_file`（生成的 Word 文件路径）、`sheets`（实际转换的工作表）、
`skipped_sheets`（因隐藏而跳过的工作表）、`table_rows`（数据行总数，不含表头）。

## 使用示例

```python
from skills.excel import excel2word

# 整本工作簿 → 一个 Word 文档
result = excel2word('季度数据.xlsx')
print('已生成：{}'.format(result['output_file']))
print('转换了工作表：{}'.format('、'.join(result['sheets'])))

# 只转换指定的两个工作表，输出到指定文件
result = excel2word('季度数据.xlsx',
                    output_path='报告/上半年.docx',
                    sheet_names=['1月', '2月'])
```

## 注意事项

- `.xls` 老格式不支持，请先用 Excel 另存为 `.xlsx` 再转换；
- 合并单元格只在左上角保留值，其余位置转换为空单元格；
- 公式单元格取 Excel 上次保存时的计算结果，不输出公式本身。

## 原始函数

`contributors/Levango7/excel2word.py`
