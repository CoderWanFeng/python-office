# -*- coding: UTF-8 -*-
"""按条件筛选 Excel 数据行，可把命中的行导出成新表。

适用场景：从一张明细表里挑出「金额大于 1000 的华东订单」「状态为已完成或已发货的客户」
这类满足条件的记录，并把结果另存为新文件；不想手工开筛选器、复制粘贴时使用。

与既有方法的区别：
    - office.api.excel.find_excel_data 是按关键词在多个文件里「找内容」；
    - contributors.my12yyds.excel_dedupe 负责去重、excel_sort 负责排序；
    - 本方法只负责按多列条件筛选，并给出命中行号与预览，可与去重、排序组合使用。

说明：
    - 默认把第一行当作表头，表头行不参与筛选，导出的新文件会保留表头。
    - 比较运算符（>、>=、<、<=、between）按「数值 → 日期 → 文本」的优先级比较：
      能转成数字的按数字比（如 2 < 10），能识别成日期的按时间比，其余文本按字典序比。
    - 文本类运算符（contains、startswith、endswith 等）把单元格转成字符串后匹配，区分大小写。

Author:
    15985799932

Project:
    https://www.python-office.com
"""

import datetime
import math
import os

import openpyxl


# 支持的运算符及其简写别名
_OP_ALIASES = {
    '=': '==',
    'eq': '==',
    'ne': '!=',
    'gt': '>',
    'ge': '>=',
    'lt': '<',
    'le': '<=',
}

_TEXT_OPS = ('contains', 'not_contains', 'startswith', 'endswith')
_ORDER_OPS = ('>', '>=', '<', '<=')
_EQUAL_OPS = ('==', '!=')
_MEMBER_OPS = ('in', 'not_in')
_ALL_OPS = _EQUAL_OPS + _ORDER_OPS + _TEXT_OPS + _MEMBER_OPS + ('between', 'is_empty', 'not_empty')


def excel_filter(
    excel_path: str,
    conditions,
    sheet_name: str = None,
    match_all: bool = True,
    output_path: str = None,
    preview_limit: int = 10,
) -> dict:
    """按一个或多个条件筛选 Excel 数据行。

    Args:
        excel_path (str): 需要筛选的 Excel 文件路径，支持 .xlsx。
        conditions (dict | list): 筛选条件。可以是一个条件 dict，也可以是条件 dict 的列表。
            每个条件 dict 包含：
                - column (str): 条件所在的列名（必须在表头中存在）。
                - op (str): 运算符，支持：
                  '=='、'!='（相等/不等）、'>'、'>='、'<'、'<='（比较）、
                  'contains'、'not_contains'、'startswith'、'endswith'（文本包含/前后缀）、
                  'in'、'not_in'（在/不在列表中）、'between'（闭区间，需配合两个值的列表）、
                  'is_empty'、'not_empty'（为空/不为空）。
                  另外支持简写：'=' 等价于 '=='，'eq'、'ne'、'gt'、'ge'、'lt'、'le' 同理。
                - value: 条件的比较值。is_empty、not_empty 不需要该键；
                  in、not_in 需要列表/元组/集合；between 需要长度为 2 的列表/元组（[下限, 上限]）。
        sheet_name (str, optional): 工作表名称。默认 None，表示第一个工作表。
        match_all (bool, optional): 为 True 时所有条件都要满足（AND）；为 False 时满足任意
            一个条件即可（OR）。默认 True。
        output_path (str, optional): 筛选结果输出路径。指定后写出一个只含命中行的
            .xlsx 文件，表头保持不变。默认 None，不写文件。
        preview_limit (int, optional): 返回值 rows 中最多预览多少条命中记录。
            默认 10；设为 0 表示不返回预览。

    Returns:
        dict: 筛选结果，包含以下键：
            - sheet (str): 工作表名称。
            - header (list): 表头列表。
            - total (int): 数据行总数（不含表头）。
            - matched (int): 命中的行数。
            - matched_rows (list): 命中行在原表中的 Excel 行号（表头为第 1 行）。
            - rows (list): 前 preview_limit 条命中记录，每项为 {列名: 值} 的 dict。
            - output_path (str): 筛选结果文件绝对路径；未导出时为 None。

    Raises:
        FileNotFoundError: Excel 文件不存在。
        ValueError: 工作表不存在、表格为空、条件格式不合法、列名不存在、运算符不支持，
            或 preview_limit 为负数。
        OSError: output_path 所在目录不存在。
    """
    if not os.path.isfile(excel_path):
        raise FileNotFoundError('文件不存在：{}'.format(excel_path))
    if isinstance(preview_limit, bool) or not isinstance(preview_limit, int) or preview_limit < 0:
        raise ValueError('preview_limit 必须是大于等于 0 的整数，收到：{!r}'.format(preview_limit))
    if output_path:
        directory = os.path.dirname(os.path.abspath(output_path))
        if not os.path.isdir(directory):
            raise OSError('输出目录不存在：{}'.format(directory))

    header, rows, title = _load_sheet(excel_path, sheet_name)
    if not header:
        raise ValueError('表格为空，至少需要一行表头：{}'.format(excel_path))

    parsed_conditions = _normalize_conditions(conditions, header)

    matched_indices = []
    for offset, row in enumerate(rows):
        if _row_matches(row, parsed_conditions, match_all):
            matched_indices.append(offset)

    preview = []
    for index in matched_indices[:preview_limit]:
        preview.append(_row_to_dict(header, rows[index]))

    result = {
        'sheet': title,
        'header': header,
        'total': len(rows),
        'matched': len(matched_indices),
        'matched_rows': [index + 2 for index in matched_indices],
        'rows': preview,
        'output_path': None,
    }

    if output_path:
        _write_filtered(header, rows, matched_indices, output_path)
        result['output_path'] = os.path.abspath(output_path)
    return result


def _load_sheet(path, sheet_name):
    """读取工作表，返回（表头列表，数据行列表，工作表名）。

    Args:
        path (str): Excel 文件路径。
        sheet_name (str): 工作表名称，None 表示第一个工作表。

    Returns:
        tuple: (header, rows, title)。rows 已去掉末尾的空行。

    Raises:
        ValueError: 指定的工作表不存在。
    """
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        if sheet_name is None:
            worksheet = workbook.worksheets[0]
        else:
            if sheet_name not in workbook.sheetnames:
                raise ValueError('工作表不存在：{}，可选：{}'.format(sheet_name, workbook.sheetnames))
            worksheet = workbook[sheet_name]
        title = worksheet.title
        raw_rows = [list(row) for row in worksheet.iter_rows(values_only=True)]
    finally:
        workbook.close()

    while raw_rows and all(cell is None or cell == '' for cell in raw_rows[-1]):
        raw_rows.pop()
    if not raw_rows:
        return [], [], title

    header = []
    for index, cell in enumerate(raw_rows[0]):
        text = str(cell).strip() if cell is not None else ''
        header.append(text or '列{}'.format(index + 1))
    return header, raw_rows[1:], title


def _normalize_conditions(conditions, header):
    """校验并规范化筛选条件。

    Args:
        conditions (dict | list): 用户传入的筛选条件。
        header (list): 表头列表，用于校验列名并定位列下标。

    Returns:
        list: 规范化后的条件列表，每项为
            {'column': 列名, 'column_index': 列下标, 'op': 运算符, 'value': 比较值}。

    Raises:
        ValueError: 条件为空、格式不合法、列名不存在、运算符不支持或缺少比较值。
    """
    if isinstance(conditions, dict):
        conditions = [conditions]
    if not isinstance(conditions, (list, tuple)) or len(conditions) == 0:
        raise ValueError('conditions 必须是非空的筛选条件 dict 或 dict 列表')

    parsed = []
    for position, condition in enumerate(conditions):
        if not isinstance(condition, dict):
            raise ValueError('第 {} 个条件必须是 dict，收到：{!r}'.format(position + 1, condition))
        column = condition.get('column')
        if not isinstance(column, str) or column == '':
            raise ValueError('第 {} 个条件缺少 column（列名）'.format(position + 1))
        if column not in header:
            raise ValueError('筛选列不存在：{}，可选列：{}'.format(column, '、'.join(header)))
        raw_op = condition.get('op')
        if not isinstance(raw_op, str) or raw_op == '':
            raise ValueError('第 {} 个条件缺少 op（运算符）'.format(position + 1))
        op = _OP_ALIASES.get(raw_op.strip().lower(), raw_op.strip().lower())
        if op not in _ALL_OPS:
            raise ValueError('不支持的筛选运算符：{}，可选：{}'.format(raw_op, '、'.join(_ALL_OPS)))
        if op in ('is_empty', 'not_empty'):
            value = None
        else:
            if 'value' not in condition:
                raise ValueError('运算符 {} 需要提供 value'.format(op))
            value = condition['value']
            _validate_value(op, value)

        parsed.append({
            'column': column,
            'column_index': header.index(column),
            'op': op,
            'value': value,
        })
    return parsed


def _validate_value(op, value):
    """校验某个运算符对应的比较值是否合法。

    Args:
        op (str): 规范化后的运算符。
        value: 用户提供的比较值。

    Raises:
        ValueError: 比较值类型或内容不符合该运算符的要求。
    """
    if op in _TEXT_OPS:
        if not isinstance(value, str) or value == '':
            raise ValueError('运算符 {} 的 value 必须是非空字符串，收到：{!r}'.format(op, value))
    elif op == 'between':
        if not isinstance(value, (list, tuple)) or len(value) != 2:
            raise ValueError('运算符 between 的 value 必须是长度为 2 的列表或元组，如 [100, 200]')
        if _compare(value[0], value[1]) is None or _compare(value[0], value[1]) > 0:
            raise ValueError('between 的下限必须小于等于上限，收到：{!r}'.format(value))
    elif op in _MEMBER_OPS:
        if not isinstance(value, (list, tuple, set)):
            raise ValueError('运算符 {} 的 value 必须是列表、元组或集合，收到：{!r}'.format(op, value))


def _row_matches(row, conditions, match_all):
    """判断一行数据是否满足筛选条件。

    Args:
        row (list): 一行单元格的值。
        conditions (list): 规范化后的条件列表。
        match_all (bool): True 为全部满足，False 为任一满足。

    Returns:
        bool: 是否命中。
    """
    if match_all:
        for condition in conditions:
            if not _match_condition(row, condition):
                return False
        return True
    for condition in conditions:
        if _match_condition(row, condition):
            return True
    return False


def _match_condition(row, condition):
    """判断单个条件是否被该行满足。

    Args:
        row (list): 一行单元格的值。
        condition (dict): 规范化后的单个条件。

    Returns:
        bool: 是否满足。
    """
    index = condition['column_index']
    cell = row[index] if index < len(row) else None
    op = condition['op']
    target = condition['value']

    if op == 'is_empty':
        return _is_blank(cell)
    if op == 'not_empty':
        return not _is_blank(cell)

    if op in _TEXT_OPS:
        text = '' if cell is None else str(cell)
        if op == 'contains':
            return target in text
        if op == 'not_contains':
            return target not in text
        if op == 'startswith':
            return text.startswith(target)
        return text.endswith(target)

    if op in _EQUAL_OPS:
        equal = _values_equal(cell, target)
        return equal if op == '==' else not equal

    if op in _MEMBER_OPS:
        found = any(_values_equal(cell, item) for item in target)
        return found if op == 'in' else not found

    if op == 'between':
        low = _compare(cell, target[0])
        high = _compare(cell, target[1])
        return low is not None and high is not None and low >= 0 and high <= 0

    difference = _compare(cell, target)
    if difference is None:
        return False
    if op == '>':
        return difference > 0
    if op == '>=':
        return difference >= 0
    if op == '<':
        return difference < 0
    return difference <= 0


def _is_blank(value):
    """判断单元格是否为空。

    Args:
        value: 单元格的值。

    Returns:
        bool: None、空字符串或只包含空白字符的字符串视为空。
    """
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == '':
        return True
    return False


def _to_number(value):
    """尝试把值转换为浮点数。

    Args:
        value: 待转换的值。

    Returns:
        float | None: 可转换为有限数值时返回浮点数，否则返回 None。
        布尔值不视为数字。
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        text = value.strip()
        if text == '':
            return None
        try:
            number = float(text)
        except ValueError:
            return None
    else:
        return None
    if not math.isfinite(number):
        return None
    return number


def _to_date(value):
    """尝试把值转换为日期时间。

    Args:
        value: 待转换的值。

    Returns:
        datetime.datetime | None: datetime、date 或常见日期格式字符串转成的 datetime，
        无法识别时返回 None。
    """
    if isinstance(value, datetime.datetime):
        return value
    if isinstance(value, datetime.date):
        return datetime.datetime(value.year, value.month, value.day)
    if isinstance(value, str):
        text = value.strip()
        for date_format in ('%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d',
                            '%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M:%S'):
            try:
                return datetime.datetime.strptime(text, date_format)
            except ValueError:
                continue
    return None


def _values_equal(cell, target):
    """判断单元格值与目标值是否相等。

    Args:
        cell: 单元格的值。
        target: 目标值。

    Returns:
        bool: 两个空值视为相等；布尔值按布尔或字符串比较；数字按数值比较（100 与 '100' 相等）；
        日期按时间比较（日期与 '2026-01-01' 形式的字符串可互相比对）；其余按字符串精确比较。
    """
    if _is_blank(cell):
        return target is None or (isinstance(target, str) and target.strip() == '')
    if isinstance(cell, bool) or isinstance(target, bool):
        if isinstance(cell, bool) and isinstance(target, bool):
            return cell == target
        return str(cell).strip().lower() == str(target).strip().lower()
    cell_number = _to_number(cell)
    target_number = _to_number(target)
    if cell_number is not None and target_number is not None:
        return cell_number == target_number
    cell_date = _to_date(cell)
    target_date = _to_date(target)
    if cell_date is not None and target_date is not None:
        return cell_date == target_date
    return str(cell) == str(target)


def _compare(left, right):
    """比较两个值的大小。

    Args:
        left: 单元格的值。
        right: 目标值。

    Returns:
        int | None: 小于返回 -1，等于返回 0，大于返回 1；两者无法按同一类型比较时返回 None。
        比较顺序为：先尝试数值，再尝试日期，最后两者都是字符串时按字典序比较。
    """
    if _is_blank(left) or right is None:
        return None
    left_number = _to_number(left)
    right_number = _to_number(right)
    if left_number is not None and right_number is not None:
        return _sign(left_number - right_number)
    left_date = _to_date(left)
    right_date = _to_date(right)
    if left_date is not None and right_date is not None:
        try:
            return _sign((left_date - right_date).total_seconds())
        except TypeError:
            return None
    if isinstance(left, str) and isinstance(right, str):
        return _sign_compare(left, right)
    return None


def _sign(number):
    """返回数值的符号。

    Args:
        number (float): 待判断的数值。

    Returns:
        int: 大于 0 返回 1，小于 0 返回 -1，等于 0 返回 0。
    """
    if number > 0:
        return 1
    if number < 0:
        return -1
    return 0


def _sign_compare(left, right):
    """按字典序比较两个字符串。

    Args:
        left (str): 左侧字符串。
        right (str): 右侧字符串。

    Returns:
        int: 比较结果 -1、0 或 1。
    """
    if left < right:
        return -1
    if left > right:
        return 1
    return 0


def _row_to_dict(header, row):
    """把一行数据转换为 {列名: 值} 的字典。

    Args:
        header (list): 表头列表。
        row (list): 一行单元格的值，长度可能小于表头。

    Returns:
        dict: 列名到单元格值的映射，缺失的单元格填 None。
    """
    result = {}
    for index, name in enumerate(header):
        result[name] = row[index] if index < len(row) else None
    return result


def _write_filtered(header, rows, matched_indices, output_path):
    """把命中的行写成新的 Excel 文件。

    Args:
        header (list): 表头列表。
        rows (list): 原始数据行。
        matched_indices (list): 命中行的下标。
        output_path (str): 输出文件路径。

    Raises:
        OSError: 输出文件无法写入。
    """
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = '筛选结果'
    worksheet.append(header)
    width = len(header)
    for index in matched_indices:
        values = list(rows[index][:width])
        if len(values) < width:
            values.extend([None] * (width - len(values)))
        worksheet.append(values)
    workbook.save(output_path)