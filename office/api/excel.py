# -*- coding: UTF-8 -*-
"""Excel processing functionality module.

Excel处理功能模块。

This module provides rich Excel file processing capabilities including data simulation,
file merging/splitting, format conversion, and more.

该模块提供了丰富的Excel文件处理功能，包括数据模拟、文件合并拆分、格式转换等。

Main Features:
- fake2excel: Automatically create Excel files with mock data
- merge2excel: Merge multiple Excel files into different sheets
- sheet2excel: Split different sheets from one Excel into separate files
- merge2sheet: Merge multiple sheets from multiple Excel files
- find_excel_data: Search for specific content in Excel files
- split_excel_by_column: Split Excel by specified column values
- excel2pdf: Convert Excel to PDF format

主要功能：
- fake2excel: 自动创建Excel并模拟数据
- merge2excel: 多个Excel合并到一个文件的不同sheet中
- sheet2excel: 同一个Excel的不同sheet拆分为不同文件
- merge2sheet: 多个Excel的多个sheet自动合并
- find_excel_data: 搜索Excel中指定内容
- split_excel_by_column: 按指定列拆分Excel
- excel2pdf: Excel转PDF格式

Author:
    程序员晚枫

Project:
    https://www.python-office.com
"""

import os

import poexcel


def fake2excel(columns=None, rows=1, path='./fake2excel.xlsx', language='zh_CN'):
    """Automatically create Excel file with mock data.

    自动创建Excel文件并模拟数据。

    Video tutorial: https://www.bilibili.com/video/BV1wr4y1b7uk/

    Args:
        columns (list): column names to generate / 需要生成的列名。Default / 默认值: ['name']。Available columns / 可以模拟的列：https://www.python4office.cn/python-office/fake2excel/
        rows (int): number of rows to generate / 生成的行数。Default / 默认值: 1
        path (str): output file path and name / 生成的Excel文件路径和名称
        language (str): language for generated data / 数据语言。Default / 默认: 'zh_CN' (Chinese / 中文), can be 'english' / 可以填 'english'

    Returns:
        None
    """
    # 避免使用可变默认参数，防止多次调用之间共享同一个列表
    if columns is None:
        columns = ['name']
    poexcel.fake2excel(columns=columns, rows=rows, path=path, language=language)


def merge2excel(dir_path, output_file='merge2excel.xlsx'):
    """Merge multiple Excel files into different sheets of one Excel file.
    
    将多个Excel文件合并到一个Excel的不同sheet中。
    
    Documentation: https://mp.weixin.qq.com/s/3ZhZZfGlpNhszCWnOBeklg
    Video tutorial: https://www.bilibili.com/video/BV1Th4y1Y7kd/
    
    Args:
        dir_path (str): directory path containing multiple Excel files / 包含多个Excel文件的目录路径
        output_file (str): output merged Excel file path / 合并后的Excel文件路径。Default / 默认: 'merge2excel.xlsx'
    
    Returns:
        None
    """
    poexcel.merge2excel(dir_path=dir_path, output_file=output_file)


def sheet2excel(file_path, output_path='./'):
    """Split different sheets from one Excel file into separate Excel files.
    
    将同一个Excel里的不同sheet拆分为不同的Excel文件。
    
    Video tutorial: https://www.bilibili.com/video/BV1714y147Ao/
    
    Args:
        file_path (str): path to the Excel file to be split / 需要拆分的Excel文件路径
        output_path (str): output directory for split files / 拆分后文件的输出目录。Default / 默认: current directory / 当前目录
    
    Returns:
        None
    """
    if output_path:
        os.makedirs(output_path, exist_ok=True)
    poexcel.sheet2excel(file_path=file_path, output_path=output_path)


def merge2sheet(dir_path, output_sheet_name: str = None, output_excel_name: str = 'merge2sheet'):
    """Automatically merge multiple sheets from multiple Excel files.
    
    自动合并多个Excel文件的多个sheet。
    
    Documentation: https://mp.weixin.qq.com/s/qQxIsSPHfILTCxZ8PBv6QA
    
    Args:
        dir_path (str): directory path containing multiple Excel files / 包含多个Excel文件的目录路径
        output_sheet_name (str, optional): name of the sheet to merge / 需要合并的sheet名称。Default / 默认: None，表示按各文件里已有的sheet名称分别合并；如果指定名称，则输入文件必须包含同名sheet
        output_excel_name (str): name of the merged Excel file / 合并后的Excel文件名。Default / 默认: 'merge2sheet'
        output_excel_name (str): name of the merged Excel file / 合并后的Excel文件名。Default / 默认: 'merge2sheet'
    
    Returns:
        None
    """
    poexcel.merge2sheet(dir_path=dir_path, output_sheet_name=output_sheet_name, output_excel_name=output_excel_name)


# PR内容 & 作者：https://gitee.com/CoderWanFeng/python-office/pulls/10
def find_excel_data(search_key: str, target_dir: str):
    """Search for specific content in Excel files including file name, row number, and details.
    
    搜索Excel中指定内容的文件、行数、内容详情。
    
    Video tutorial: https://www.bilibili.com/video/BV1Bd4y1B7yr/
    
    Args:
        search_key (str): keyword to search for / 需要搜索的关键词
        target_dir (str): directory path to search in / 搜索的目录路径
    
    Returns:
        None
    """
    poexcel.find_excel_data(search_key=search_key, target_dir=target_dir)


# PR内容 & 作者：：https://gitee.com/CoderWanFeng/python-office/pulls/11

def split_excel_by_column(filepath: str, column: int, worksheet_name: str = None):
    """Split Excel file based on the content of a specified column.
    
    按指定列的内容拆分Excel文件。
    
    Args:
        filepath (str): path to the Excel file to be split / 需要拆分的Excel文件路径
        column (int): column index to split by / 按哪一列的内容进行拆分
        worksheet_name (str, optional): worksheet name to process / 指定工作表名称。Default / 默认: None (first worksheet / 第一个工作表)
    
    Returns:
        None
    """
    split_excel = getattr(poexcel, "split_excel_by_column", None)
    if split_excel is None:
        from office.lib.excel.SplitExcel import split_excel_by_column as split_excel

    split_excel(filepath=filepath, column=column, worksheet_name=worksheet_name)


def excel2pdf(excel_path, pdf_path, sheet_id: int = 0):
    """Convert specified worksheet from Excel file to PDF format.
    
    将Excel文件的指定工作表转换为PDF格式。
    
    Video tutorial: https://www.bilibili.com/video/BV1A84y1N7or/
    
    Args:
        excel_path (str): path to the Excel file / Excel文件的路径
        pdf_path (str): path for the output PDF file / 转换后生成的PDF文件的路径
        sheet_id (int): worksheet index / 工作表的索引。Default / 默认: 0 (first worksheet / 第一个工作表)
    
    Returns:
        None
    """
    poexcel.excel2pdf(excel_path=excel_path, pdf_path=pdf_path, sheet_id=sheet_id)


# ---------------------------------------------------------------------------
# 以下方法由社区贡献并已合并进正式代码，实现位于 office/lib/excel/。
# 统一在函数内部延迟导入，避免模块加载时强制依赖 openpyxl / python-docx。
# ---------------------------------------------------------------------------

def excel2csv(excel_path: str, output_dir: str = None, sheet_name: str = None,
              encoding: str = 'utf-8-sig', delimiter: str = ',') -> dict:
    """Export Excel worksheet(s) to CSV files.

    把 Excel 工作表导出为 CSV 文件。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        output_dir (str, optional): output directory / 输出目录
        sheet_name (str, optional): worksheet name / 工作表名称，默认第一个工作表
        encoding (str, optional): CSV encoding / CSV 编码。Default: 'utf-8-sig'
        delimiter (str, optional): CSV delimiter / 分隔符。Default: ','

    Returns:
        dict: export result / 导出结果
    """
    from office.lib.excel.excel2csv import excel2csv as _impl
    return _impl(excel_path=excel_path, output_dir=output_dir, sheet_name=sheet_name,
                 encoding=encoding, delimiter=delimiter)


def excel2json(excel_path: str, sheet_name: str = None, orient: str = 'records',
               output_path: str = None, indent: int = 2, ensure_ascii: bool = False):
    """Convert an Excel worksheet to JSON-friendly data, optionally writing to a file.

    把 Excel 工作表转换成 JSON，可选写入文件。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        sheet_name (str, optional): worksheet name / 工作表名称，默认第一个工作表
        orient (str, optional): output structure: 'records' / 'columns' / 'values'
        output_path (str, optional): output JSON file / 输出 JSON 文件路径
        indent (int, optional): JSON indent / 缩进。Default: 2
        ensure_ascii (bool, optional): escape non-ASCII / 是否转义非 ASCII。Default: False

    Returns:
        object: JSON-compatible data / JSON 兼容的数据结构
    """
    from office.lib.excel.excel2json import excel2json as _impl
    return _impl(excel_path=excel_path, sheet_name=sheet_name, orient=orient,
                 output_path=output_path, indent=indent, ensure_ascii=ensure_ascii)


def excel_column_stats(excel_path: str, sheet_name: str = None, top_n: int = 5) -> dict:
    """Summarize each column: fill rate, types, unique count and value distribution.

    统计 Excel 每一列的填充率、类型、唯一值数量与数值分布。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        sheet_name (str, optional): worksheet name / 工作表名称，默认第一个工作表
        top_n (int, optional): top N frequent values for text columns / 文本列高频值数量

    Returns:
        dict: column statistics / 列级统计结果
    """
    from office.lib.excel.excel_column_stats import excel_column_stats as _impl
    return _impl(excel_path=excel_path, sheet_name=sheet_name, top_n=top_n)


def excel_dedupe(excel_path: str, key_columns=None, sheet_name: str = None,
                 keep: str = 'first', case_sensitive: bool = True,
                 output_path: str = None) -> dict:
    """Deduplicate Excel rows by specified columns and report duplicate details.

    按指定列给 Excel 去重，并给出重复明细。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        key_columns (list, optional): columns used to detect duplicates / 判重列
        sheet_name (str, optional): worksheet name / 工作表名称
        keep (str, optional): which duplicate to keep: 'first' or 'last' / 保留策略
        case_sensitive (bool, optional): case sensitive comparison / 是否区分大小写
        output_path (str, optional): output Excel file / 去重结果输出路径

    Returns:
        dict: deduplication result / 去重结果
    """
    from office.lib.excel.excel_dedupe import excel_dedupe as _impl
    return _impl(excel_path=excel_path, key_columns=key_columns, sheet_name=sheet_name,
                 keep=keep, case_sensitive=case_sensitive, output_path=output_path)


def excel_diff(before_path: str, after_path: str, sheet_name: str = None,
               key_column: str = None, ignore_case: bool = False,
               output_path: str = None) -> dict:
    """Compare two Excel workbooks and report cell/row differences.

    比对两份 Excel 表格的差异，可导出为差异表。

    Args:
        before_path (str): original Excel file / 变更前文件
        after_path (str): updated Excel file / 变更后文件
        sheet_name (str, optional): worksheet name / 工作表名称
        key_column (str, optional): key column for row matching / 行匹配主键列
        ignore_case (bool, optional): ignore case when comparing / 是否忽略大小写
        output_path (str, optional): output Excel file / 差异表输出路径

    Returns:
        dict: difference details / 差异明细
    """
    from office.lib.excel.excel_diff import excel_diff as _impl
    return _impl(before_path=before_path, after_path=after_path, sheet_name=sheet_name,
                 key_column=key_column, ignore_case=ignore_case, output_path=output_path)


def excel_filter(excel_path: str, conditions, sheet_name: str = None,
                 match_all: bool = True, output_path: str = None,
                 preview_limit: int = 10) -> dict:
    """Filter Excel rows by one or more conditions, optionally exporting matched rows.

    按条件筛选 Excel 数据行，可把命中的行导出成新表。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        conditions (list): filter conditions / 筛选条件列表
        sheet_name (str, optional): worksheet name / 工作表名称
        match_all (bool, optional): require all conditions / 是否全部满足。Default: True
        output_path (str, optional): output Excel file / 筛选结果输出路径
        preview_limit (int, optional): preview row count / 预览返回行数

    Returns:
        dict: filtering result / 筛选结果
    """
    from office.lib.excel.excel_filter import excel_filter as _impl
    return _impl(excel_path=excel_path, conditions=conditions, sheet_name=sheet_name,
                 match_all=match_all, output_path=output_path, preview_limit=preview_limit)


def excel_find_replace(excel_path: str, find: str, replace: str = '',
                       sheet_name=None, use_regex: bool = False,
                       case_sensitive: bool = True, whole_cell: bool = False,
                       include_formulas: bool = False,
                       output_path: str = None) -> dict:
    """Find and replace text in Excel cells with per-cell details.

    在 Excel 单元格中批量查找并替换文本，并给出逐格替换明细。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        find (str): text to find / 要查找的文本
        replace (str, optional): replacement text / 替换后的文本
        sheet_name (str, optional): worksheet name / 工作表名称
        use_regex (bool, optional): treat find as regex / 是否使用正则
        case_sensitive (bool, optional): case sensitive / 是否区分大小写
        whole_cell (bool, optional): match whole cell only / 是否整格匹配
        include_formulas (bool, optional): also replace in formulas / 是否处理公式
        output_path (str, optional): output Excel file / 替换结果输出路径

    Returns:
        dict: replacement details / 替换明细
    """
    from office.lib.excel.excel_find_replace import excel_find_replace as _impl
    return _impl(excel_path=excel_path, find=find, replace=replace, sheet_name=sheet_name,
                 use_regex=use_regex, case_sensitive=case_sensitive,
                 whole_cell=whole_cell, include_formulas=include_formulas,
                 output_path=output_path)


def excel_sort(excel_path: str, sort_columns, ascending=True, sheet_name: str = None,
               output_path: str = None, preview_limit: int = 10) -> dict:
    """Sort Excel rows by one or more columns, optionally saving the result.

    按一个或多个列给 Excel 数据行排序，可把排序结果另存为新文件。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        sort_columns (list): columns to sort by / 排序列
        ascending (bool | list, optional): sort direction / 排序方向。Default: True
        sheet_name (str, optional): worksheet name / 工作表名称
        output_path (str, optional): output Excel file / 排序结果输出路径
        preview_limit (int, optional): preview row count / 预览返回行数

    Returns:
        dict: sorting result / 排序结果
    """
    from office.lib.excel.excel_sort import excel_sort as _impl
    return _impl(excel_path=excel_path, sort_columns=sort_columns, ascending=ascending,
                 sheet_name=sheet_name, output_path=output_path,
                 preview_limit=preview_limit)


def excel2word(excel_path: str, output_path: str = './', sheet_names=None,
               header: bool = True, table_style: str = 'Table Grid') -> dict:
    """Convert Excel worksheets to Word table documents.

    把 Excel 工作表转换为 Word 表格文档，每个工作表对应一个章节。

    Args:
        excel_path (str): input Excel file / Excel 文件路径
        output_path (str, optional): output directory or .docx path / 输出目录或文件
        sheet_names (list, optional): worksheets to convert / 需要转换的工作表
        header (bool, optional): bold the header row / 首行是否加粗。Default: True
        table_style (str, optional): Word table style / 表格样式。Default: 'Table Grid'

    Returns:
        dict: conversion result / 转换结果
    """
    from office.lib.excel.excel2word import excel2word as _impl
    return _impl(excel_path=excel_path, output_path=output_path, sheet_names=sheet_names,
                 header=header, table_style=table_style)
