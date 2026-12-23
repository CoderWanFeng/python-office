# -*- coding: UTF-8 -*-
"""在 Excel 单元格中批量查找并替换文本，并给出逐格替换明细。

适用场景：一张或多张工作表里，某个公司名、产品名、错别字需要统一替换；
或者导入系统前把某类占位文字改成规范写法。

与 office.api.excel.find_excel_data 的区别：find_excel_data 只在目录中定位哪些文件
包含关键词，不做修改；本方法负责替换并返回每一个被修改单元格的旧值、新值与次数。
与 office.api.file.replace4filename 的区别：那个替换的是文件名，本方法替换的是单元格内容。

说明：
    - 只处理文本类型的单元格；数字、日期、布尔值等非文本单元格保持不变。
    - 默认跳过公式单元格（以 = 开头的内容），避免把公式改坏；如确需处理可设置
      include_formulas=True。
    - 默认不修改原文件；指定 output_path 后写出一个新文件，原文件保持不变。

Author:
    15985799932

Project:
    https://www.python-office.com
"""

import os
import re

import openpyxl


def excel_find_replace(
    excel_path: str,
    find: str,
    replace: str = '',
    sheet_name=None,
    use_regex: bool = False,
    case_sensitive: bool = True,
    whole_cell: bool = False,
    include_formulas: bool = False,
    output_path: str = None,
) -> dict:
    """在工作簿的文本单元格中查找并替换内容。

    Args:
        excel_path (str): 需要处理的 Excel 文件路径，支持 .xlsx。
        find (str): 要查找的内容，不能为空字符串。
        replace (str, optional): 替换成的内容。默认 ''，表示删除查找到的内容。
        sheet_name (str | list, optional): 要处理的工作表名称，可以是一个名称或名称列表；
            默认 None，表示处理工作簿中的全部工作表。
        use_regex (bool, optional): 为 True 时把 find 当作正则表达式处理。默认 False，
            即按普通文本查找。正则模式下，非整格替换时 replace 支持 \\1、\\g<name>
            等反向引用；整格替换（whole_cell=True）时 replace 按字面写入。
        case_sensitive (bool, optional): 为 True 时区分大小写。默认 True；
            设为 False 时「ABC」与「abc」视为匹配，替换后统一写成 replace 的形式。
        whole_cell (bool, optional): 为 True 时只有整个单元格内容与 find 完全匹配才替换
            （整格替换为 replace）；默认 False，表示替换单元格内所有匹配到的片段。
        include_formulas (bool, optional): 为 True 时公式单元格（以 = 开头的内容）也参与
            查找替换。默认 False，跳过公式单元格。
        output_path (str, optional): 替换结果输出路径。指定后写出新的 .xlsx 文件，
            原文件不会被修改。默认 None，不写文件，只返回查找替换结果。

    Returns:
        dict: 替换结果，包含以下键：
            - file (str): 输入文件的绝对路径。
            - sheets (list): 实际扫描的工作表名称列表。
            - find (str): 查找内容。
            - replace (str): 替换内容。
            - scanned_cells (int): 参与匹配的文本单元格数量（不含空单元格，默认不含公式）。
            - replaced_cells (int): 发生了替换的单元格数量。
            - replacements (int): 替换总次数（一个单元格内可能命中多次）。
            - details (list): 替换明细，每项为 dict，含 sheet（工作表名）、cell（单元格坐标，
              如 'B3'）、row（Excel 行号）、column（列字母）、old（替换前内容）、
              new（替换后内容）、count（该单元格的替换次数）。
            - output_path (str): 结果文件绝对路径；未导出时为 None。

    Raises:
        FileNotFoundError: Excel 文件不存在。
        ValueError: find 为空、replace 不是字符串、正则表达式无效、工作表不存在。
        OSError: output_path 所在目录不存在。
    """
    if not os.path.isfile(excel_path):
        raise FileNotFoundError('文件不存在：{}'.format(excel_path))
    if not isinstance(find, str) or find == '':
        raise ValueError('查找内容 find 必须是非空字符串')
    if not isinstance(replace, str):
        raise ValueError('替换内容 replace 必须是字符串，收到：{!r}'.format(replace))
    if output_path:
        directory = os.path.dirname(os.path.abspath(output_path))
        if not os.path.isdir(directory):
            raise OSError('输出目录不存在：{}'.format(directory))

    pattern = _build_pattern(find, use_regex, case_sensitive)

    workbook = openpyxl.load_workbook(excel_path)
    try:
        worksheets = _resolve_sheets(workbook, sheet_name)
        details = []
        scanned_cells = 0
        replacements = 0
        for worksheet in worksheets:
            for row in worksheet.iter_rows():
                for cell in row:
                    value = cell.value
                    if not isinstance(value, str) or value == '':
                        continue
                    if not include_formulas and value.startswith('='):
                        continue
                    scanned_cells += 1
                    new_value, count = _replace_in_text(
                        value, find, replace, pattern, use_regex, case_sensitive, whole_cell
                    )
                    if count == 0:
                        continue
                    cell.value = new_value
                    replacements += count
                    details.append({
                        'sheet': worksheet.title,
                        'cell': cell.coordinate,
                        'row': cell.row,
                        'column': cell.column_letter,
                        'old': value,
                        'new': new_value,
                        'count': count,
                    })
        result = {
            'file': os.path.abspath(excel_path),
            'sheets': [worksheet.title for worksheet in worksheets],
            'find': find,
            'replace': replace,
            'scanned_cells': scanned_cells,
            'replaced_cells': len(details),
            'replacements': replacements,
            'details': details,
            'output_path': None,
        }
        if output_path:
            workbook.save(output_path)
            result['output_path'] = os.path.abspath(output_path)
        return result
    finally:
        workbook.close()


def _build_pattern(find, use_regex, case_sensitive):
    """把查找内容编译成正则表达式对象。

    Args:
        find (str): 查找内容。
        use_regex (bool): 是否按正则表达式解释 find。
        case_sensitive (bool): 是否区分大小写。

    Returns:
        re.Pattern: 编译后的正则对象。普通文本模式下 find 已被 re.escape 转义。

    Raises:
        ValueError: find 不是合法的正则表达式。
    """
    flags = 0 if case_sensitive else re.IGNORECASE
    expression = find if use_regex else re.escape(find)
    try:
        return re.compile(expression, flags)
    except re.error as error:
        raise ValueError('正则表达式无效：{}（{}）'.format(find, error))


def _resolve_sheets(workbook, sheet_name):
    """根据参数确定需要扫描的工作表列表。

    Args:
        workbook (openpyxl.Workbook): 已打开的工作簿。
        sheet_name (str | list | None): 工作表名称、名称列表，或 None（表示全部工作表）。

    Returns:
        list: 按参数顺序去重后的 worksheet 对象列表。

    Raises:
        ValueError: sheet_name 类型不合法，或包含不存在的工作表名称。
    """
    if sheet_name is None:
        return list(workbook.worksheets)
    if isinstance(sheet_name, str):
        names = [sheet_name]
    elif isinstance(sheet_name, (list, tuple, set)):
        names = list(sheet_name)
    else:
        raise ValueError('sheet_name 只支持字符串、列表或 None，收到：{!r}'.format(sheet_name))
    if not names:
        raise ValueError('sheet_name 不能为空列表')

    missing = [name for name in names if name not in workbook.sheetnames]
    if missing:
        raise ValueError('工作表不存在：{}，可选：{}'.format('、'.join(str(name) for name in missing),
                                                '、'.join(workbook.sheetnames)))

    worksheets = []
    seen = set()
    for name in names:
        if name in seen:
            continue
        seen.add(name)
        worksheets.append(workbook[name])
    return worksheets


def _replace_in_text(value, find, replace, pattern, use_regex, case_sensitive, whole_cell):
    """对单个文本值执行查找替换。

    Args:
        value (str): 单元格原始文本。
        find (str): 查找内容。
        replace (str): 替换内容。
        pattern (re.Pattern): 由 _build_pattern 编译好的正则对象。
        use_regex (bool): 是否按正则表达式解释 find。
        case_sensitive (bool): 是否区分大小写。
        whole_cell (bool): 是否只在整格完全匹配时替换。

    Returns:
        tuple: (替换后的文本, 替换次数)。未命中时返回 (原文本, 0)。
    """
    # 普通文本且区分大小写时走字符串原生方法，语义最直观。
    if not use_regex and case_sensitive:
        if whole_cell:
            if value == find:
                return replace, 1
            return value, 0
        count = value.count(find)
        if count == 0:
            return value, 0
        return value.replace(find, replace), count

    if whole_cell:
        if pattern.fullmatch(value):
            return replace, 1
        return value, 0

    if use_regex:
        new_value, count = pattern.subn(replace, value)
        return new_value, count

    # 忽略大小写的普通文本查找：用函数式替换，避免 replace 中的反斜杠被当成转义。
    new_value, count = pattern.subn(lambda _match: replace, value)
    return new_value, count