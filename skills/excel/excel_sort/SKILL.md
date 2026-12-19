---
name: excel_sort
description: 按一个或多个列给 Excel 数据行排序，支持每列分别指定升序/降序，数字按数值、日期按时间、文本不区分大小写排序，空值始终排最后，整行数据一起移动不错列，可另存为新文件。当用户提到 Excel 排序、按列排、升序降序、多列排序、成绩排名时使用。
---

# excel_sort Skill

> 按指定列给整张 Excel 表排序，行数据一起移动，不会把列排乱

## 功能描述

把第一行当作表头，按 `sort_columns` 指定的列（可多列，按优先级从高到低）对数据行排序：

- 数值类型的单元格按数值大小排序（`2` 排在 `10` 前面，不按文本比较）；
  以文本形式保存的数字（如 `"100"`）按文本排，与 Excel 对文本数字的处理一致；
- 日期、时间按时间先后排序；
- 文本按不区分大小写的字典序排序；
- 同一列混有多种类型时按「数字 → 日期 → 文本」排序，降序时顺序相反；
- **空单元格无论升序还是降序都排在最后**；
- 取值相同的行保持原来的先后顺序（稳定排序）；
- 支持每列分别指定升序或降序。

## 所属分类

`skills/excel/excel_sort/`

## 调用方式

```python
from skills.excel import excel_sort

excel_sort(
    excel_path='成绩单.xlsx',
    sort_columns=['总分', '姓名'],
    ascending=[False, True],
    output_path='成绩单_已排序.xlsx',
)
```

也可以单独导入子模块：

```python
from skills.excel.excel_sort import excel_sort
```

## 参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `excel_path` | str | 是 | - | 待排序的 Excel 路径，支持 .xlsx |
| `sort_columns` | str \| list | 是 | - | 排序列名，或列名列表（按优先级从高到低） |
| `ascending` | bool \| list | 否 | `True` | 升序/降序；可传与 `sort_columns` 等长的 bool 列表 |
| `sheet_name` | str | 否 | `None` | 工作表名，默认第一个工作表 |
| `output_path` | str | 否 | `None` | 排序结果导出路径；默认不写文件 |
| `preview_limit` | int | 否 | `10` | 返回预览的最大条数，0 表示不返回预览 |

## 返回值

`dict`，包含 `sheet`、`header`、`sort_columns`、`ascending`、`total`、
`rows`（排序后前 `preview_limit` 条记录，`{列名: 值}` 形式）、`output_path`。

## 使用示例

```python
from skills.excel import excel_sort

# 1. 单列降序：按总分从高到低
result = excel_sort('成绩单.xlsx', sort_columns='总分', ascending=False)
for row in result['rows']:
    print(row['姓名'], row['总分'])

# 2. 多列排序：先按部门升序，同部门再按入职日期从早到晚
excel_sort(
    '员工台账.xlsx',
    sort_columns=['部门', '入职日期'],
    ascending=[True, True],
    output_path='员工台账_已排序.xlsx',
)

# 3. 和筛选组合：先筛出华东订单，再按金额降序导出
from skills.excel import excel_filter
excel_filter('订单.xlsx',
             [{'column': '地区', 'op': '==', 'value': '华东'}],
             output_path='华东订单.xlsx')
excel_sort('华东订单.xlsx', '金额', ascending=False, output_path='华东订单_按金额.xlsx')
```

## 原始函数

`contributors/15985799932/excel_sort.py`