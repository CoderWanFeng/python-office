# -*- coding: UTF-8 -*-
"""按一个或多个列给 Excel 数据行排序，可把排序结果另存为新文件。

适用场景：成绩表按总分从高到低排、台账先按部门再按入职日期排，
而手工点 Excel 的排序按钮容易只排了当前列、把整行数据弄乱。

与既有方法的关系：
    - contributors.my12yyds.excel_dedupe 负责去重、excel_diff 负责比对；
    - contributors.15985799932.excel_filter 负责筛选，本方法负责排序；
    - 三者都只读写本地文件，可按「筛选 → 排序 → 去重 → 导出」串起来用。

排序规则：
    - 默认把第一行当作表头，表头行不参与排序，导出的新文件会保留表头。
    - 数值类型的单元格按大小排（2 在 10 前面）；以文本形式保存的数字（如 '100'）按文本排，
      与 Excel 对文本数字的处理一致；
    - 日期和时间按时间先后排；文本按不区分大小写的字典序排。
    - 同一列混有多种类型时，按「数字 → 日期 → 文本」排序，降序时顺序相反。
    - 空单元格（None 或空字符串）无论升序还是降序，始终排在最后。
    - 多列排序时按 sort_columns 的顺序决定优先级，前面的列优先；
      排序列取值相同的行保持它们原来的先后顺序（稳定排序）。

Author:
    15985799932

Project:
    https://www.python-office.com
"""

import datetime
import math
import os

import openpyxl


def excel_sort(
    excel_path: str,
    sort_columns,
    ascending=True,
    sheet_name: str = None,
    output_path: str = None,
    preview_limit: int = 10,
) -> dict:
    """按指定列给 Excel 数据行排序。

    Args:
        excel_path (str): 需要排序的 Excel 文件路径，支持 .xlsx。
        sort_columns (str | list): 排序所依据的列名。可以是单个列名字符串，
            也可以是列名列表（按优先级从高到低排列，如 ['部门', '入职日期']）。
        ascending (bool | list, optional): 排序方向。默认 True 表示升序；
            设为 False 表示降序；也可以传与 sort_columns 等长的 bool 列表，
            为每一列分别指定方向（True 升序，False 降序）。
        sheet_name (str, optional): 工作表名称。默认 None，表示第一个工作表。
        output_path (str, optional): 排序结果输出路径。指定后写出一个按新顺序排列的
            .xlsx 文件，表头保持不变。默认 None，不写文件。
        preview_limit (int, optional): 返回值 rows 中最多预览多少条排序后的记录。
            默认 10；设为 0 表示不返回预览。

    Returns:
        dict: 排序结果，包含以下键：
            - sheet (str): 工作表名称。
            - header (list): 表头列表。
            - sort_columns (list): 实际使用的排序列名（按优先级从高到低）。
            - ascending (list): 每一列对应的排序方向，True 为升序，False 为降序。
            - total (int): 数据行总数（不含表头）。
            - rows (list): 排序后前 preview_limit 条记录，每项为 {列名: 值} 的 dict。
            - output_path (str): 排序结果文件绝对路径；未导出时为 None。

    Raises:
        FileNotFoundError: Excel 文件不存在。
        ValueError: 工作表不存在、表格为空、排序列为空/重复/不存在、ascending 长度
            与 sort_columns 不匹配，或 preview_limit 为负数。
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

    names = _normalize_columns(sort_columns, header)
    positions = [header.index(name) for name in names]
    flags = _normalize_directions(ascending, len(names))

    ordered_indices = _sort_row_indices(rows, positions, flags)

    preview = []
    for index in ordered_indices[:preview_limit]:
        preview.append(_row_to_dict(header, rows[index]))

    result = {
        'sheet': title,
        'header': header,
        'sort_columns': names,
        'ascending': flags,
        'total': len(rows),
        'rows': preview,
        'output_path': None,
    }

    if output_path:
        _write_sorted(header, rows, ordered_indices, output_path)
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


def _normalize_columns(sort_columns, header):
    """校验排序列名并返回列名列表。

    Args:
        sort_columns (str | list | tuple): 用户传入的排序列。
        header (list): 表头列表。

    Returns:
        list: 排序列名列表（按优先级从高到低）。

    Raises:
        ValueError: 排序列为空、类型不合法、有重复列名或列名不存在。
    """
    if isinstance(sort_columns, str):
        names = [sort_columns]
    elif isinstance(sort_columns, (list, tuple)):
        names = list(sort_columns)
    else:
        raise ValueError('sort_columns 只支持列名字符串或列名列表，收到：{!r}'.format(sort_columns))

    if not names:
        raise ValueError('sort_columns 不能为空')
    for name in names:
        if not isinstance(name, str) or name == '':
            raise ValueError('排序列名必须是非空字符串，收到：{!r}'.format(name))
    if len(set(names)) != len(names):
        raise ValueError('排序列不能重复：{}'.format('、'.join(names)))

    missing = [name for name in names if name not in header]
    if missing:
        raise ValueError('排序列不存在：{}，可选列：{}'.format('、'.join(missing), '、'.join(header)))
    return names


def _normalize_directions(ascending, column_count):
    """把 ascending 参数规范化为与排序列等长的 bool 列表。

    Args:
        ascending (bool | list | tuple): 排序方向设置。
        column_count (int): 排序列的数量。

    Returns:
        list: 每一列的排序方向，True 为升序，False 为降序。

    Raises:
        ValueError: ascending 类型不合法，或列表长度与排序列数量不一致。
    """
    if isinstance(ascending, bool):
        return [ascending] * column_count
    if isinstance(ascending, (list, tuple)):
        if len(ascending) != column_count:
            raise ValueError('ascending 列表长度（{}）必须与 sort_columns 数量（{}）一致'.format(
                len(ascending), column_count))
        return [bool(item) for item in ascending]
    raise ValueError('ascending 只支持 bool，或与 sort_columns 等长的 bool 列表，收到：{!r}'.format(ascending))


def _sort_row_indices(rows, positions, flags):
    """计算排序后的行下标顺序。

    从优先级最低的列开始，依次对每一列做稳定排序：把该列为空的行单独放到最后，
    非空行按值排序。这样处理完所有列后，高优先级列的排序结果不会被低优先级列打乱，
    且每一列的空值都稳定地排在最后。

    Args:
        rows (list): 数据行列表。
        positions (list): 排序列的下标列表，按优先级从高到低。
        flags (list): 每一列的排序方向，True 为升序，False 为降序。

    Returns:
        list: 排序后的行下标列表。
    """
    ordered = list(range(len(rows)))
    for position, is_ascending in reversed(list(zip(positions, flags))):
        non_blank = []
        blank = []
        for index in ordered:
            row = rows[index]
            cell = row[position] if position < len(row) else None
            key = _normalize_sort_value(cell)
            if key is None:
                blank.append(index)
            else:
                non_blank.append((key, index))
        non_blank.sort(key=lambda item: item[0], reverse=not is_ascending)
        ordered = [index for _key, index in non_blank] + blank
    return ordered


def _normalize_sort_value(value):
    """把单元格的值转换成可比较的排序键。

    Args:
        value: 单元格的值。

    Returns:
        tuple | None: (类型序号, 可比较的值)。None 或空字符串返回 None（视为空值）；
        数字（含布尔值）为 (0, float)；日期时间为 (1, 时间戳 float)；
        文本及其他类型为 (2, 字符串)，文本不区分大小写。文本形式的数字按文本处理。
    """
    if value is None or value == '':
        return None
    if isinstance(value, bool):
        return (0, float(value))
    if isinstance(value, (int, float)):
        number = float(value)
        if not math.isfinite(number):
            return None
        return (0, number)
    if isinstance(value, datetime.datetime):
        return (1, _datetime_to_timestamp(value))
    if isinstance(value, datetime.date):
        return (1, _datetime_to_timestamp(datetime.datetime(value.year, value.month, value.day)))
    if isinstance(value, str):
        return (2, value.casefold())
    return (2, str(value).casefold())


def _datetime_to_timestamp(value):
    """把日期时间转换为可比较的时间戳。

    Args:
        value (datetime.datetime): 待转换的日期时间。

    Returns:
        float: 时间戳。Unix 时间范围之外的日期退化为按元组比较的数值，保证仍可排序。
    """
    try:
        return value.timestamp()
    except (OverflowError, OSError, ValueError):
        # 极早或极晚的日期超出平台时间戳范围时，退化为整数形式的日期时间键。
        return value.toordinal() * 86400.0 + value.hour * 3600.0 + value.minute * 60.0 + value.second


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


def _write_sorted(header, rows, ordered_indices, output_path):
    """把排序后的行写成新的 Excel 文件。

    Args:
        header (list): 表头列表。
        rows (list): 原始数据行。
        ordered_indices (list): 排序后的行下标。
        output_path (str): 输出文件路径。

    Raises:
        OSError: 输出文件无法写入。
    """
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = '排序结果'
    worksheet.append(header)
    width = len(header)
    for index in ordered_indices:
        values = list(rows[index][:width])
        if len(values) < width:
            values.extend([None] * (width - len(values)))
        worksheet.append(values)
    workbook.save(output_path)