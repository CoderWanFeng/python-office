---
name: excel_find_replace
description: 在 Excel 单元格中批量查找并替换文本，支持多工作表、正则表达式、区分大小写和整格匹配，返回每个被修改单元格的旧值、新值与次数，可另存为新文件。当用户提到 Excel 批量替换、查找替换、统一改错别字、批量修改单元格内容时使用。
---

# excel_find_replace Skill

> 在 Excel 里批量查找并替换文本，并告诉你具体改了哪些格子

## 功能描述

在一张或多张工作表中查找所有文本单元格，把命中的内容替换成新文本，并返回逐格明细：
哪个工作表、哪个单元格、原来是什么、改成了什么、一格命中了几次。

- 默认处理工作簿的**全部工作表**，也可以用 `sheet_name` 只处理指定工作表；
- 支持普通文本查找、正则表达式查找、区分/忽略大小写、整格匹配；
- 只处理文本单元格，数字、日期、布尔值保持不变；默认跳过公式单元格；
- 默认不改原文件，指定 `output_path` 后把结果另存为新文件。

## 所属分类

`skills/excel/excel_find_replace/`

## 调用方式

```python
from skills.excel import excel_find_replace

excel_find_replace(
    excel_path='客户名单.xlsx',
    find='旧公司名',
    replace='新公司名',
    output_path='客户名单_已替换.xlsx',
)
```

也可以单独导入子模块：

```python
from skills.excel.excel_find_replace import excel_find_replace
```

## 参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `excel_path` | str | 是 | - | 需要处理的 Excel 路径，支持 .xlsx |
| `find` | str | 是 | - | 要查找的内容，不能为空字符串 |
| `replace` | str | 否 | `''` | 替换成的内容，默认空字符串表示删除 |
| `sheet_name` | str \| list | 否 | `None` | 工作表名称或名称列表；默认 `None` 表示全部工作表 |
| `use_regex` | bool | 否 | `False` | 为 `True` 时把 `find` 当作正则表达式 |
| `case_sensitive` | bool | 否 | `True` | 是否区分大小写 |
| `whole_cell` | bool | 否 | `False` | 为 `True` 时仅整格完全匹配才替换 |
| `include_formulas` | bool | 否 | `False` | 为 `True` 时公式单元格也参与替换 |
| `output_path` | str | 否 | `None` | 结果输出路径；默认不写文件 |

## 返回值

`dict`，包含 `file`、`sheets`、`find`、`replace`、`scanned_cells`、`replaced_cells`、
`replacements`、`details`、`output_path`。

`details` 每项含 `sheet`、`cell`（如 `'B3'`）、`row`、`column`、`old`、`new`、`count`。

## 使用示例

```python
from skills.excel import excel_find_replace

# 1. 普通文本替换，忽略大小写，结果另存为新文件
result = excel_find_replace(
    '公告.xlsx',
    find='python-office',
    replace='Python-Office',
    case_sensitive=False,
    output_path='公告_修正.xlsx',
)
print('共修改 {} 个单元格，替换 {} 次'.format(result['replaced_cells'], result['replacements']))
for item in result['details']:
    print('{}!{} 第 {} 行：{!r} -> {!r}'.format(
        item['sheet'], item['cell'], item['row'], item['old'], item['new']))

# 2. 正则替换：把 11 位手机号中间四位打码（正则模式支持 \1 反向引用）
excel_find_replace(
    '名单.xlsx',
    find=r'1(3\d)(\d{4})(\d{4})',
    replace=r'1\1****\3',
    use_regex=True,
    output_path='名单_脱敏.xlsx',
)

# 3. 整格替换：只把内容恰好是「待定」的格子改成「已确认」
excel_find_replace('排期.xlsx', find='待定', replace='已确认', whole_cell=True)
```

## 原始函数

`contributors/15985799932/excel_find_replace.py`