# -*- coding: UTF-8 -*-
"""把 Excel 工作表转换为 Word 表格文档。

适用场景：整理好的 Excel 数据需要放进 Word 报告、通知、说明材料里。
手工复制粘贴到 Word 后，表格边框、加粗表头都要重新调整，工作表多时更是繁琐。
本方法把每个工作表转换成 Word 里的一个章节：工作表名称作为标题，
数据变成带边框的表格，首行默认加粗作为表头，一次转换整本工作簿。

与 office.api.excel.excel2pdf 的区别：excel2pdf 输出 PDF，适合打印定稿；
本方法输出 .docx，转换后还能在 Word 里继续编辑（改字体、加说明文字等）。

Author:
    Levango7

Project:
    https://www.python-office.com
"""

import datetime
import os

import openpyxl
from docx import Document


def excel2word(
    excel_path: str,
    output_path: str = './',
    sheet_names=None,
    header: bool = True,
    table_style: str = 'Table Grid',
) -> dict:
    """把 Excel 工作表转换为 Word 表格文档，每个工作表对应一个章节。

    工作表名称生成 Word 一级标题，数据转换为带边框的表格，
    首行默认加粗作为表头；默认转换全部可见工作表。

    Args:
        excel_path (str): 需要转换的 Excel 文件路径，支持 .xlsx / .xlsm。
            .xls 是老格式，openpyxl 不支持，请先用 Excel 另存为 .xlsx 后再转换。
        output_path (str): 输出位置，可以是目录或完整的 .docx 文件路径。
            为目录时自动命名为 <Excel文件名>.docx。默认当前目录。
        sheet_names (str | list, optional): 要转换的工作表名称。
            默认 None，表示全部可见工作表；也可以是单个名称或名称列表。
            名称必须是可见工作表（隐藏表在 Excel 界面上不可见，点名它按不存在处理）。
        header (bool, optional): True 时把每个工作表的第一行当作表头，加粗显示。
            默认 True。
        table_style (str, optional): Word 表格样式名称。默认 'Table Grid'（细边框网格）。

    Returns:
        dict: 转换结果，包含以下键：
            - output_file (str): 生成的 Word 文件路径。
            - sheets (list): 实际转换的工作表名称，保持工作簿中的顺序。
            - skipped_sheets (list): 因隐藏而跳过的工作表名称。
            - table_rows (int): 所有表格的数据行总数（不含表头行）。

    Raises:
        FileNotFoundError: Excel 文件不存在。
        ValueError: 文件扩展名不支持、工作表名称不存在、工作簿没有可见工作表，
            或 table_style 不是当前 python-docx 模板里的样式名。

    Note:
        - 合并单元格：openpyxl 只在合并区域左上角读到值，其余位置转换为空单元格；
        - 公式单元格：取 Excel 上次保存时的计算结果，而不是公式本身。
    """
    if not os.path.isfile(excel_path):
        raise FileNotFoundError('文件不存在：{}'.format(excel_path))

    ext = os.path.splitext(excel_path)[1].lower()
    if ext not in ('.xlsx', '.xlsm'):
        raise ValueError(
            '仅支持 .xlsx / .xlsm 文件，收到 {0}。'
            '老格式 .xls 请先用 Excel 另存为 .xlsx 后再转换。'.format(ext or '无扩展名'))

    # data_only=True：公式单元格取 Excel 上次保存时的计算结果
    workbook = openpyxl.load_workbook(excel_path, data_only=True)
    try:
        visible = [ws for ws in workbook.worksheets if ws.sheet_state == 'visible']
        skipped_sheets = [ws.title for ws in workbook.worksheets if ws.sheet_state != 'visible']

        if sheet_names is None:
            chosen = visible
        else:
            wanted = [sheet_names] if isinstance(sheet_names, str) else list(sheet_names)
            available = {ws.title for ws in visible}
            missing = [name for name in wanted if name not in available]
            if missing:
                raise ValueError(
                    '工作簿中没有这些工作表：{0}，可用工作表：{1}'.format(
                        '、'.join(missing),
                        '、'.join(ws.title for ws in visible) or '（无）'))
            # 转换顺序跟随工作簿，而不是调用参数
            chosen = [ws for ws in visible if ws.title in available and ws.title in set(wanted)]

        if not chosen:
            raise ValueError('工作簿中没有可见工作表，无法转换：{}'.format(excel_path))

        document = Document()
        table_rows = 0

        for ws in chosen:
            document.add_heading(ws.title, level=1)
            rows = _read_sheet(ws)
            if not rows:
                document.add_paragraph('（空工作表）')
                continue
            table_rows += len(rows) - 1 if header else len(rows)
            _fill_table(document, rows, header, table_style)

        output_file = _resolve_output(excel_path, output_path)
        document.save(output_file)

        return {
            'output_file': output_file,
            'sheets': [ws.title for ws in chosen],
            'skipped_sheets': skipped_sheets,
            'table_rows': table_rows,
        }
    finally:
        workbook.close()


def _read_sheet(worksheet):
    """读取工作表数据，去掉表尾整行为空的行。

    Args:
        worksheet (openpyxl.worksheet.worksheet.Worksheet): 工作表对象。

    Returns:
        list[list]: 单元格原始值的二维列表；整表为空时返回空列表。
    """
    rows = [list(row) for row in worksheet.iter_rows(values_only=True)]
    # 复制粘贴常在表尾留下整行空值，先去掉再判断是否为空表
    while rows and all(cell is None or cell == '' for cell in rows[-1]):
        rows.pop()
    if all(cell is None or cell == '' for row in rows for cell in row):
        return []
    return rows


def _fill_table(document, rows, header, table_style):
    """把二维数据写入 Word 表格，首行按需加粗。

    Args:
        document (docx.document.Document): Word 文档对象。
        rows (list[list]): 二维数据，行内列数可以不齐，不足的列补空。
        header (bool): 第一行是否作为表头加粗。
        table_style (str): Word 表格样式名称。

    Returns:
        None

    Raises:
        ValueError: 表格样式名在当前 python-docx 模板中不存在。
    """
    width = max(len(row) for row in rows)
    table = document.add_table(rows=len(rows), cols=width)
    try:
        table.style = table_style
    except KeyError as exc:
        raise ValueError(
            "表格样式 {0!r} 不存在，可先用 Word 查看可用样式名，"
            "例如 'Table Grid'、'Light Grid Accent 1'。".format(table_style)) from exc

    for row_idx, row in enumerate(rows):
        for col_idx in range(width):
            cell = table.cell(row_idx, col_idx)
            cell.text = _cell_text(row[col_idx]) if col_idx < len(row) else ''
            if header and row_idx == 0:
                for run in cell.paragraphs[0].runs:
                    run.bold = True


def _cell_text(value):
    """把单元格值转换为适合展示的文本。

    Args:
        value: openpyxl 读到的单元格值，可能是 None、数字、文本、日期时间等。

    Returns:
        str: 空值返回空字符串，日期时间按常见格式输出，其余转为 str。
    """
    if value is None:
        return ''
    if isinstance(value, datetime.datetime):
        return value.strftime('%Y-%m-%d %H:%M:%S') if (
            value.hour or value.minute or value.second) else value.strftime('%Y-%m-%d')
    if isinstance(value, datetime.date):
        return value.strftime('%Y-%m-%d')
    if isinstance(value, datetime.time):
        return value.strftime('%H:%M:%S')
    return str(value)


def _resolve_output(excel_path, output_path):
    """根据输出参数计算 Word 文件路径，并创建缺失的目录。

    Args:
        excel_path (str): 输入的 Excel 文件路径，用于推导默认文件名。
        output_path (str): 输出目录或完整的 .docx 文件路径。

    Returns:
        str: Word 输出文件的路径。
    """
    if str(output_path).lower().endswith('.docx'):
        output_file = output_path
    else:
        stem = os.path.splitext(os.path.basename(excel_path))[0]
        output_file = os.path.join(output_path, stem + '.docx')
    folder = os.path.dirname(os.path.abspath(output_file))
    os.makedirs(folder, exist_ok=True)
    return output_file
