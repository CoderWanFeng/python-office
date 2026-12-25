import os
from pathlib import Path
import xlrd, xlwt
import openpyxl
import datetime
from tqdm import tqdm


#

# Excel 对 sheet 名的限制：最长 31 个字符，且不能包含 : \ / ? * [ ]
_SHEET_NAME_MAX_LEN = 31
_SHEET_NAME_INVALID_CHARS = ':\\/?*[]'


def _to_valid_sheet_name(value, used_names: set) -> str:
    """把分组值转换成合法的 sheet 名。

    拆分依据的列内容可能包含 Excel 不允许的字符（例如日期 2026/10/22、
    文件路径、网址），也可能超过 31 个字符，直接用作 sheet 名会抛异常，
    导致整个拆分失败。这里统一替换非法字符并截断。

    Args:
        value: 分组依据的单元格内容
        used_names (set): 已被占用的 sheet 名，用于避免截断后重名

    Returns:
        str: 合法的 sheet 名
    """
    name = str(value)
    for char in _SHEET_NAME_INVALID_CHARS:
        name = name.replace(char, '_')
    name = name.strip()[:_SHEET_NAME_MAX_LEN] or 'Sheet'
    candidate = name
    index = 1
    while candidate in used_names:
        suffix = '_{}'.format(index)
        candidate = name[:_SHEET_NAME_MAX_LEN - len(suffix)] + suffix
        index += 1
    used_names.add(candidate)
    return candidate


def _build_split_output_path(filepath: str, datetime_str: str) -> str:
    """基于原始文件路径生成拆分输出路径，仅修改文件名后缀避免误伤父目录名。"""
    src = Path(filepath)
    return str(src.with_name(f"{src.stem}_Split_{datetime_str}{src.suffix}"))


def generate_xls(filepath: str, worksheet_data: dict) -> str:
    """生成XLS格式的拆分文件。
    
    Args:
        filepath (str): 原始文件路径
        worksheet_data (dict): 工作表数据字典
    
    Returns:
        str: 新生成的文件路径
    """
    datetime_str = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    new_filepath = _build_split_output_path(filepath, datetime_str)
    new_workbook = xlwt.Workbook(encoding='utf-8')
    used_names = set()
    for worksheet_name, row_data_list in worksheet_data.items():
        title = _to_valid_sheet_name(worksheet_name, used_names)
        new_worksheet = new_workbook.add_sheet(title)
        for row_index, row_data in enumerate(row_data_list):
            for column_index, data in enumerate(row_data):
                new_worksheet.write(row_index, column_index, data)
    new_workbook.save(new_filepath)
    return new_filepath


def process_xls(filepath: str, column: int, worksheet_name: str = None) -> str:
    """处理XLS格式的Excel文件拆分。
    
    Args:
        filepath (str): Excel文件路径
        column (int): 拆分依据的列号
        worksheet_name (str, optional): 工作表名称，默认为None
    
    Returns:
        str: 处理结果信息
    """
    try:
        workbook = xlrd.open_workbook(filepath, formatting_info=True)
    except Exception as e:
        return "文件读取异常：{}，错误信息：{}".format(filepath, str(e))
    if worksheet_name:
        worksheet = workbook.sheet_by_name(worksheet_name)
    else:
        worksheet = workbook.sheet_by_index(0)
    rows = worksheet.nrows
    cols = worksheet.ncols
    if column < 1 or column > cols:
        return "列号 {} 超出范围，有效范围为 1 到 {}".format(column, cols)
    split_data_dict = {}
    for r in tqdm(range(rows)):
        row_data = [worksheet.cell(r, c).value if worksheet.cell(r, c).value != '' else ' ' for c in range(cols)]
        temp_data = row_data[column - 1]
        temp_data_list = split_data_dict.get(temp_data, [])
        temp_data_list.append(row_data)
        split_data_dict[temp_data] = temp_data_list
    new_filepath = generate_xls(filepath, split_data_dict)
    return "数据保存在新文件中，文件名：{}".format(new_filepath)


def generate_xlsx(filepath: str, worksheet_data: dict) -> str:
    """生成XLSX格式的拆分文件。
    
    Args:
        filepath (str): 原始文件路径
        worksheet_data (dict): 工作表数据字典
    
    Returns:
        str: 新生成的文件路径
    """
    datetime_str = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    new_filepath = _build_split_output_path(filepath, datetime_str)
    new_workbook = openpyxl.Workbook()
    # openpyxl 新建工作簿时会自带一个空白 sheet，这里直接复用给第一个分组，
    # 避免拆分结果里多出一个没有内容的 Sheet
    default_worksheet = new_workbook.active
    used_names = set()
    for index, (worksheet_name, row_data_list) in enumerate(worksheet_data.items()):
        title = _to_valid_sheet_name(worksheet_name, used_names)
        if index == 0:
            new_worksheet = default_worksheet
            new_worksheet.title = title
        else:
            new_worksheet = new_workbook.create_sheet(title)
        for row_data in row_data_list:
            new_worksheet.append(row_data)
    new_workbook.save(new_filepath)
    return new_filepath


def process_xlsx(filepath: str, column: int, worksheet_name: str = None) -> str:
    """处理XLSX格式的Excel文件拆分。
    
    Args:
        filepath (str): Excel文件路径
        column (int): 拆分依据的列号
        worksheet_name (str, optional): 工作表名称，默认为None
    
    Returns:
        str: 处理结果信息
    """
    try:
        workbook = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
        try:
            if worksheet_name:
                worksheet = workbook[worksheet_name]
            else:
                worksheet = workbook.active
            worksheet.reset_dimensions()
            rows = list(worksheet.iter_rows())
            max_column = max((len(row) for row in rows), default=0)
            if column < 1 or max_column < column:
                return "最大列数是{}，取不到第{}列（列号从1开始）".format(max_column, column)

            split_data_dict = {}
            for row in rows:
                row_data = [cell.value if cell.value is not None else ' ' for cell in row]
                if len(row_data) < max_column:
                    row_data.extend([' '] * (max_column - len(row_data)))
                temp_data = row_data[column - 1]
                temp_data_list = split_data_dict.get(temp_data, [])
                temp_data_list.append(row_data)
                split_data_dict[temp_data] = temp_data_list
        finally:
            workbook.close()
    except Exception as e:
        return "处理异常：{}，错误信息：{}".format(filepath, str(e))
    
    new_filepath = generate_xlsx(filepath, split_data_dict)
    return "数据保存在新文件中，文件名：{}".format(new_filepath)


def split_excel_by_column(filepath: str, column: int, worksheet_name: str = None) -> str:
    """根据指定列拆分Excel文件。
    
    Args:
        filepath (str): Excel文件路径
        column (int): 拆分依据的列号
        worksheet_name (str, optional): 工作表名称，默认为None
    
    Returns:
        str: 处理结果信息
    """
    if filepath.endswith('.xlsx'):
        result = process_xlsx(filepath, column, worksheet_name)
    elif filepath.endswith('.xls'):
        result = process_xls(filepath, column, worksheet_name)
    else:
        print("文件格式不对，不进行处理")
        return "文件格式不对，不进行处理"
    print(result)
    return result


if __name__ == "__main__":
    filename = 'sedemo.xls'
    # filename = 'SEdemo.xlsx'
    result = split_excel_by_column(filename, 6)  # 处理文件，表格的第六列，worksheet_name指定工作表，不指定则读取文件默认工作表
    print(result)
