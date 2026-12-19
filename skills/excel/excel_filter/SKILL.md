---
name: excel_filter
description: 按一个或多个条件筛选 Excel 数据行，支持等于、不等、大小比较、包含、前后缀、在列表中、区间和判空，可导出命中行到新表并返回 Excel 行号与预览。当用户提到 Excel 筛选、按条件取数、提取符合条件的行、多条件查询表格时使用。
---

# excel_filter Skill

> 按条件从 Excel 里挑出需要的数据行，并可另存为新表

## 功能描述

把第一行当作表头，对每一行数据依次判断条件是否成立，返回命中行数、命中行在原表中的
Excel 行号、前几条记录的预览，指定 `output_path` 时把命中行写出成新的 `.xlsx` 文件。

支持的运算符：

| 类别 | 运算符 | 说明 |
|------|--------|------|
| 相等 | `==`、`!=`（简写 `=`、`eq`、`ne`） | 数字按数值比，日期按时间比，其余按文本精确比 |
| 比较 | `>`、`>=`、`<`、`<=`（简写 `gt`、`ge`、`lt`、`le`） | 按「数值 → 日期 → 文本」的优先级比较 |
| 文本 | `contains`、`not_contains`、`startswith`、`endswith` | 转成字符串后匹配，区分大小写 |
| 列表 | `in`、`not_in` | value 为列表/元组/集合 |
| 区间 | `between` | value 为 `[下限, 上限]`，闭区间 |
| 判空 | `is_empty`、`not_empty` | 不需要 value |

## 所属分类

`skills/excel/excel_filter/`

## 调用方式

```python
from skills.excel import excel_filter

excel_filter(
    excel_path='订单明细.xlsx',
    conditions=[
        {'column': '地区', 'op': '==', 'value': '华东'},
        {'column': '金额', 'op': '>', 'value': 1000},
    ],
    output_path='华东大额订单.xlsx',
)
```

也可以单独导入子模块：

```python
from skills.excel.excel_filter import excel_filter
```

## 参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `excel_path` | str | 是 | - | 待筛选的 Excel 路径，支持 .xlsx |
| `conditions` | dict \| list | 是 | - | 筛选条件，单个条件 dict 或条件列表 |
| `sheet_name` | str | 否 | `None` | 工作表名，默认第一个工作表 |
| `match_all` | bool | 否 | `True` | `True` 为全部满足（AND），`False` 为任一满足（OR） |
| `output_path` | str | 否 | `None` | 命中行导出路径；默认不写文件 |
| `preview_limit` | int | 否 | `10` | 返回预览的最大条数，0 表示不返回预览 |

## 返回值

`dict`，包含 `sheet`、`header`、`total`、`matched`、`matched_rows`（命中行的 Excel 行号）、
`rows`（前 `preview_limit` 条命中记录，`{列名: 值}` 形式）、`output_path`。

## 使用示例

```python
from skills.excel import excel_filter

# 1. 多条件 AND：华东地区、金额大于 1000 且状态不是「已取消」
result = excel_filter(
    '订单明细.xlsx',
    conditions=[
        {'column': '地区', 'op': '==', 'value': '华东'},
        {'column': '金额', 'op': '>', 'value': 1000},
        {'column': '状态', 'op': '!=', 'value': '已取消'},
    ],
    output_path='华东大额订单.xlsx',
)
print('共 {} 行，命中 {} 行：{}'.format(result['total'], result['matched'], result['matched_rows']))

# 2. 单条件 OR：包含「加急」或备注为空
excel_filter(
    '工单.xlsx',
    conditions=[
        {'column': '备注', 'op': 'contains', 'value': '加急'},
        {'column': '备注', 'op': 'is_empty'},
    ],
    match_all=False,
)

# 3. 区间与列表
excel_filter(
    '成绩单.xlsx',
    conditions=[
        {'column': '总分', 'op': 'between', 'value': [500, 600]},
        {'column': '班级', 'op': 'in', 'value': ['一班', '二班']},
    ],
)
```

## 原始函数

`contributors/15985799932/excel_filter.py`