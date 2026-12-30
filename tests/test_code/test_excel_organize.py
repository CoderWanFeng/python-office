# -*- coding: UTF-8 -*-
"""excel_find_replace / excel_filter / excel_sort 的单元测试。

"""

import datetime
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest

import openpyxl


from office.lib.excel.excel_find_replace import excel_find_replace
from office.lib.excel.excel_filter import excel_filter
from office.lib.excel.excel_sort import excel_sort


def _make_excel(path, rows, header=None, sheet_name='Sheet1'):
    """生成一个用于测试的 Excel 文件。

    Args:
        path (str): 输出文件路径。
        rows (list): 二维数据行。
        header (list): 表头，None 表示不写表头。
        sheet_name (str): 工作表名称。

    Returns:
        str: 文件路径。
    """
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = sheet_name
    if header is not None:
        worksheet.append(list(header))
    for row in rows:
        worksheet.append(list(row))
    workbook.save(path)
    workbook.close()
    return path


def _read_rows(path, sheet_name=None):
    """读取 Excel 文件的所有行值。

    Args:
        path (str): Excel 文件路径。
        sheet_name (str): 工作表名称，None 表示第一个工作表。

    Returns:
        list: 二维列表，每行为单元格值组成的列表。
    """
    workbook = openpyxl.load_workbook(path, data_only=False)
    try:
        worksheet = workbook[sheet_name] if sheet_name else workbook.worksheets[0]
        return [list(row) for row in worksheet.iter_rows(values_only=True)]
    finally:
        workbook.close()


class _TempDirCase(unittest.TestCase):
    """提供临时目录的测试基类。"""

    def setUp(self):
        """创建临时目录。"""
        self._temp_dir = tempfile.TemporaryDirectory()
        self.temp_dir = self._temp_dir.name

    def tearDown(self):
        """清理临时目录。"""
        self._temp_dir.cleanup()

    def path(self, name):
        """拼接临时目录下的文件路径。

        Args:
            name (str): 文件名。

        Returns:
            str: 绝对路径。
        """
        return os.path.join(self.temp_dir, name)


class TestExcelFindReplace(_TempDirCase):
    """excel_find_replace 的单元测试。"""

    def _make_multi_sheet(self):
        """生成包含两个工作表、数字、公式和空单元格的测试文件。

        Returns:
            str: 文件路径。
        """
        path = self.path('multi.xlsx')
        workbook = openpyxl.Workbook()
        first = workbook.active
        first.title = 'Sheet1'
        first['A1'] = '旧公司'
        first['B1'] = 100
        first['C1'] = '=A1&"旧公司"'
        first['A2'] = '旧公司分部旧公司'
        first['D2'] = ''
        first['A3'] = datetime.date(2025, 1, 1)
        first['B3'] = True
        second = workbook.create_sheet('Sheet2')
        second['A1'] = '旧公司'
        second['B1'] = '别的内容'
        workbook.save(path)
        workbook.close()
        return path

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            excel_find_replace(self.path('nope.xlsx'), 'a', 'b')

    def test_empty_find_rejected(self):
        path = _make_excel(self.path('a.xlsx'), [['x']], header=['列1'])
        with self.assertRaises(ValueError):
            excel_find_replace(path, '', 'b')

    def test_invalid_regex_rejected(self):
        path = _make_excel(self.path('a.xlsx'), [['x']], header=['列1'])
        with self.assertRaises(ValueError):
            excel_find_replace(path, '(', 'b', use_regex=True)

    def test_missing_sheet_rejected(self):
        path = _make_excel(self.path('a.xlsx'), [['x']], header=['列1'])
        with self.assertRaises(ValueError):
            excel_find_replace(path, 'x', 'y', sheet_name='不存在')

    def test_output_directory_missing(self):
        path = _make_excel(self.path('a.xlsx'), [['x']], header=['列1'])
        with self.assertRaises(OSError):
            excel_find_replace(path, 'x', 'y', output_path=self.path('no_such_dir/out.xlsx'))

    def test_default_all_sheets_and_skip_formula(self):
        path = self._make_multi_sheet()
        result = excel_find_replace(path, '旧公司', '新公司')

        self.assertEqual(result['sheets'], ['Sheet1', 'Sheet2'])
        # Sheet1 中参与匹配的文本：A1、A2（C1 是公式被跳过）；Sheet2：A1、B1
        self.assertEqual(result['scanned_cells'], 4)
        self.assertEqual(result['replaced_cells'], 3)
        self.assertEqual(result['replacements'], 4)  # A1(1) + A2(2) + Sheet2!A1(1)
        self.assertIsNone(result['output_path'])

        first = [item for item in result['details'] if item['cell'] == 'A1' and item['sheet'] == 'Sheet1'][0]
        self.assertEqual(first['row'], 1)
        self.assertEqual(first['column'], 'A')
        self.assertEqual(first['old'], '旧公司')
        self.assertEqual(first['new'], '新公司')
        self.assertEqual(first['count'], 1)

        multi = [item for item in result['details'] if item['cell'] == 'A2'][0]
        self.assertEqual(multi['count'], 2)
        self.assertEqual(multi['new'], '新公司分部新公司')

        # 未指定 output_path 时不修改原文件
        rows = _read_rows(path)
        self.assertEqual(rows[0][0], '旧公司')

    def test_single_sheet_only(self):
        path = self._make_multi_sheet()
        result = excel_find_replace(path, '旧公司', '新公司', sheet_name='Sheet2', output_path=self.path('out.xlsx'))

        self.assertEqual(result['sheets'], ['Sheet2'])
        self.assertEqual(result['replaced_cells'], 1)
        self.assertEqual(result['details'][0]['sheet'], 'Sheet2')
        out = _read_rows(self.path('out.xlsx'))
        # Sheet1 未处理（原样保留）
        self.assertEqual(out[0][0], '旧公司')
        self.assertEqual(out[1][0], '旧公司分部旧公司')
        # Sheet2 已替换
        self.assertEqual(_read_rows(self.path('out.xlsx'), 'Sheet2')[0][0], '新公司')

    def test_sheet_list_and_duplicate_names(self):
        path = self._make_multi_sheet()
        result = excel_find_replace(path, '旧公司', '新公司', sheet_name=['Sheet2', 'Sheet1', 'Sheet2'])
        self.assertEqual(result['sheets'], ['Sheet2', 'Sheet1'])
        self.assertEqual(result['replaced_cells'], 3)

    def test_replace_default_is_delete(self):
        path = _make_excel(self.path('a.xlsx'), [['abc123'], ['xyz']], header=['内容'])
        result = excel_find_replace(path, '123')
        self.assertEqual(result['details'][0]['new'], 'abc')
        self.assertEqual(result['replacements'], 1)

    def test_case_sensitive_by_default(self):
        path = _make_excel(self.path('a.xlsx'), [['Python'], ['python'], ['PYTHON']], header=['内容'])
        sensitive = excel_find_replace(path, 'python', 'X')
        self.assertEqual(sensitive['replaced_cells'], 1)
        self.assertEqual(sensitive['details'][0]['old'], 'python')

        insensitive = excel_find_replace(path, 'python', 'X', case_sensitive=False)
        self.assertEqual(insensitive['replaced_cells'], 3)

    def test_case_insensitive_literal_replace_backslash_is_literal(self):
        path = _make_excel(self.path('a.xlsx'), [['Python']], header=['内容'])
        result = excel_find_replace(path, 'python', 'P\\1', case_sensitive=False)
        self.assertEqual(result['details'][0]['new'], 'P\\1')

    def test_whole_cell(self):
        path = _make_excel(self.path('a.xlsx'), [['猫'], ['猫猫'], ['猫咪']], header=['内容'])
        result = excel_find_replace(path, '猫', '狗', whole_cell=True)
        self.assertEqual(result['replaced_cells'], 1)
        self.assertEqual(result['details'][0]['new'], '狗')
        self.assertEqual(result['details'][0]['cell'], 'A2')

    def test_whole_cell_case_insensitive(self):
        path = _make_excel(self.path('a.xlsx'), [['ABC'], ['ABCD']], header=['内容'])
        result = excel_find_replace(path, 'abc', 'x', case_sensitive=False, whole_cell=True)
        self.assertEqual(result['replaced_cells'], 1)
        self.assertEqual(result['details'][0]['new'], 'x')

    def test_regex_with_backreference(self):
        path = _make_excel(self.path('a.xlsx'), [['订单A-001'], ['订单B-002'], ['无编号']], header=['编号'])
        result = excel_find_replace(path, r'([A-Z])-(\d+)', r'\1_\2', use_regex=True)
        self.assertEqual(result['replaced_cells'], 2)
        self.assertEqual(result['details'][0]['new'], '订单A_001')
        self.assertEqual(result['details'][1]['new'], '订单B_002')

    def test_regex_whole_cell_writes_literal_replacement(self):
        path = _make_excel(self.path('a.xlsx'), [['123'], ['1234']], header=['编号'])
        result = excel_find_replace(path, r'\d{3}', '\\1', use_regex=True, whole_cell=True)
        self.assertEqual(result['replaced_cells'], 1)
        self.assertEqual(result['details'][0]['new'], '\\1')

    def test_regex_case_insensitive(self):
        path = _make_excel(self.path('a.xlsx'), [['ABC-1'], ['abc-2']], header=['编号'])
        result = excel_find_replace(path, r'[a-z]{3}', 'x', use_regex=True, case_sensitive=False)
        self.assertEqual(result['replaced_cells'], 2)

    def test_include_formulas(self):
        path = self._make_multi_sheet()
        skipped = excel_find_replace(path, 'A1', 'B1')
        self.assertEqual(skipped['replaced_cells'], 0)

        included = excel_find_replace(path, 'A1', 'B1', include_formulas=True)
        self.assertEqual(included['replaced_cells'], 1)
        self.assertEqual(included['details'][0]['cell'], 'C1')
        self.assertEqual(included['details'][0]['new'], '=B1&"旧公司"')

    def test_non_text_cells_are_not_scanned(self):
        path = self._make_multi_sheet()
        result = excel_find_replace(path, '100', '200')
        self.assertEqual(result['replaced_cells'], 0)
        # B1 是数字 100，不参与文本匹配；A3 日期、B3 布尔值同样不参与
        cells = [item['cell'] for item in result['details']]
        self.assertNotIn('B1', cells)
        self.assertEqual(result['scanned_cells'], 4)

    def test_output_file_written_and_original_kept(self):
        path = self._make_multi_sheet()
        out_path = self.path('out.xlsx')
        result = excel_find_replace(path, '旧公司', '新公司', output_path=out_path)

        self.assertEqual(result['output_path'], os.path.abspath(out_path))
        out = _read_rows(out_path)
        self.assertEqual(out[0][0], '新公司')
        self.assertEqual(out[1][0], '新公司分部新公司')
        # 公式单元格原样保留
        self.assertEqual(out[0][2], '=A1&"旧公司"')
        self.assertEqual(out[0][1], 100)
        self.assertEqual(_read_rows(out_path, 'Sheet2')[0][0], '新公司')
        # 原文件未被修改
        self.assertEqual(_read_rows(path)[0][0], '旧公司')


class TestExcelFilter(_TempDirCase):
    """excel_filter 的单元测试。"""

    HEADER = ['姓名', '地区', '金额', '状态', '备注', '入职日期']

    def _make_orders(self):
        """生成筛选测试用的订单表。

        Returns:
            str: 文件路径。
        """
        rows = [
            ['张三', '华东', 1200, '已完成', '', datetime.date(2025, 1, 10)],
            ['李四', '华北', 800, '待发货', '加急', datetime.date(2024, 12, 1)],
            ['王五', '华东', 500, '已取消', '老客户', datetime.date(2025, 3, 5)],
            ['赵六', '华南', '1200', '已完成', None, datetime.date(2025, 2, 1)],
            ['钱七', '华东', None, '待审核', '加急', None],
        ]
        return _make_excel(self.path('orders.xlsx'), rows, header=self.HEADER)

    def _names(self, result):
        """取出预览里的姓名列表。

        Args:
            result (dict): excel_filter 的返回值。

        Returns:
            list: 姓名列表。
        """
        return [row['姓名'] for row in result['rows']]

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            excel_filter(self.path('nope.xlsx'), {'column': 'a', 'op': 'is_empty'})

    def test_missing_sheet(self):
        path = self._make_orders()
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': '==', 'value': '华东'}, sheet_name='不存在')

    def test_equals_numeric_matches_number_and_numeric_text(self):
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': '==', 'value': 1200})
        self.assertEqual(result['matched'], 2)
        self.assertEqual(result['matched_rows'], [2, 5])
        self.assertEqual(self._names(result), ['张三', '赵六'])

    def test_equals_text_exact(self):
        result = excel_filter(self._make_orders(), {'column': '地区', 'op': '==', 'value': '华东'})
        self.assertEqual(result['matched'], 3)
        self.assertEqual(self._names(result), ['张三', '王五', '钱七'])

    def test_not_equal(self):
        result = excel_filter(self._make_orders(), {'column': '状态', 'op': '!=', 'value': '已完成'})
        self.assertEqual(self._names(result), ['李四', '王五', '钱七'])

    def test_greater_than_uses_numeric_order(self):
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': '>', 'value': 1000})
        self.assertEqual(self._names(result), ['张三', '赵六'])
        # 文本比较时 '800' > '1000'，但数值比较 800 不大于 1000
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': '>=', 'value': 800})
        self.assertEqual(self._names(result), ['张三', '李四', '赵六'])

    def test_less_and_less_equal(self):
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': '<', 'value': 800})
        self.assertEqual(self._names(result), ['王五'])
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': '<=', 'value': 500})
        self.assertEqual(self._names(result), ['王五'])

    def test_between_is_inclusive(self):
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': 'between', 'value': [500, 800]})
        self.assertEqual(self._names(result), ['李四', '王五'])

    def test_contains_and_not_contains(self):
        result = excel_filter(self._make_orders(), {'column': '备注', 'op': 'contains', 'value': '加急'})
        self.assertEqual(self._names(result), ['李四', '钱七'])

        result = excel_filter(self._make_orders(), {'column': '备注', 'op': 'not_contains', 'value': '加急'})
        self.assertEqual(self._names(result), ['张三', '王五', '赵六'])

    def test_startswith_and_endswith(self):
        result = excel_filter(self._make_orders(), {'column': '姓名', 'op': 'startswith', 'value': '张'})
        self.assertEqual(self._names(result), ['张三'])
        result = excel_filter(self._make_orders(), {'column': '状态', 'op': 'endswith', 'value': '发货'})
        self.assertEqual(self._names(result), ['李四'])

    def test_in_and_not_in(self):
        result = excel_filter(self._make_orders(), {'column': '地区', 'op': 'in', 'value': ['华北', '华南']})
        self.assertEqual(self._names(result), ['李四', '赵六'])
        result = excel_filter(self._make_orders(), {'column': '地区', 'op': 'not_in', 'value': ['华北', '华南']})
        self.assertEqual(self._names(result), ['张三', '王五', '钱七'])

    def test_is_empty_and_not_empty(self):
        result = excel_filter(self._make_orders(), {'column': '备注', 'op': 'is_empty'})
        self.assertEqual(self._names(result), ['张三', '赵六'])
        result = excel_filter(self._make_orders(), {'column': '备注', 'op': 'not_empty'})
        self.assertEqual(self._names(result), ['李四', '王五', '钱七'])
        result = excel_filter(self._make_orders(), {'column': '金额', 'op': 'is_empty'})
        self.assertEqual(self._names(result), ['钱七'])

    def test_whitespace_only_text_counts_as_empty(self):
        path = _make_excel(self.path('blank.xlsx'), [['   ', 1], [None, 2], ['x', 3]], header=['备注', '编号'])
        result = excel_filter(path, {'column': '备注', 'op': 'is_empty'})
        self.assertEqual(result['matched_rows'], [2, 3])

    def test_match_all_and_or(self):
        path = self._make_orders()
        both = [
            {'column': '地区', 'op': '==', 'value': '华东'},
            {'column': '金额', 'op': '>', 'value': 1000},
        ]
        result = excel_filter(path, both, match_all=True)
        self.assertEqual(self._names(result), ['张三'])

        either = [
            {'column': '地区', 'op': '==', 'value': '华北'},
            {'column': '金额', 'op': '<', 'value': 600},
        ]
        result = excel_filter(path, either, match_all=False)
        self.assertEqual(self._names(result), ['李四', '王五'])

    def test_operator_aliases(self):
        path = self._make_orders()
        result = excel_filter(path, [
            {'column': '金额', 'op': 'ge', 'value': 1200},
            {'column': '地区', 'op': '=', 'value': '华东'},
        ], match_all=False)
        # 金额 >= 1200：张三、赵六；地区 = 华东：张三、王五、钱七；去重后 4 行
        self.assertEqual(result['matched'], 4)

    def test_date_compare_and_equals_string(self):
        path = self._make_orders()
        result = excel_filter(path, {'column': '入职日期', 'op': '>=', 'value': '2025-01-01'})
        self.assertEqual(self._names(result), ['张三', '王五', '赵六'])
        result = excel_filter(path, {'column': '入职日期', 'op': '==', 'value': '2025-01-10'})
        self.assertEqual(self._names(result), ['张三'])
        empty_dates = excel_filter(path, {'column': '入职日期', 'op': 'is_empty'})
        self.assertEqual(self._names(empty_dates), ['钱七'])

    def test_incomparable_types_do_not_match_order_ops(self):
        path = _make_excel(self.path('mix.xlsx'), [['abc', 1], [None, 2]], header=['文本', '数字'])
        result = excel_filter(path, {'column': '文本', 'op': '>', 'value': 5})
        self.assertEqual(result['matched'], 0)

    def test_preview_limit(self):
        path = self._make_orders()
        condition = {'column': '地区', 'op': '==', 'value': '华东'}
        result = excel_filter(path, condition, preview_limit=2)
        self.assertEqual(result['matched'], 3)
        self.assertEqual(len(result['rows']), 2)
        self.assertEqual(result['rows'][0]['金额'], 1200)
        self.assertEqual(result['rows'][0]['地区'], '华东')

        result = excel_filter(path, condition, preview_limit=0)
        self.assertEqual(result['rows'], [])
        self.assertEqual(result['matched'], 3)

    def test_output_file_written(self):
        path = self._make_orders()
        out_path = self.path('result.xlsx')
        result = excel_filter(path, {'column': '地区', 'op': '==', 'value': '华东'}, output_path=out_path)

        self.assertEqual(result['output_path'], os.path.abspath(out_path))
        out = _read_rows(out_path)
        self.assertEqual(out[0], self.HEADER)
        self.assertEqual([row[0] for row in out[1:]], ['张三', '王五', '钱七'])
        self.assertEqual(out[1][2], 1200)
        self.assertIsNone(out[3][2])

    def test_excel_row_numbers_skip_header_and_trim_trailing_blanks(self):
        path = self.path('blank_rows.xlsx')
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.append(['编号', '姓名'])
        worksheet.append([1, '甲'])
        worksheet.append([2, '乙'])
        worksheet.append([None, None])
        worksheet.append([4, '丁'])
        worksheet.append([None, None])
        workbook.save(path)
        workbook.close()

        result = excel_filter(path, {'column': '编号', 'op': 'not_empty'})
        self.assertEqual(result['total'], 4)
        self.assertEqual(result['matched_rows'], [2, 3, 5])

    def test_second_sheet(self):
        path = self.path('two_sheets.xlsx')
        workbook = openpyxl.Workbook()
        first = workbook.active
        first.title = '第一页'
        first.append(['名称'])
        first.append(['旧'])
        second = workbook.create_sheet('第二页')
        second.append(['名称'])
        second.append(['新'])
        workbook.save(path)
        workbook.close()

        result = excel_filter(path, {'column': '名称', 'op': '==', 'value': '新'}, sheet_name='第二页')
        self.assertEqual(result['sheet'], '第二页')
        self.assertEqual(result['matched_rows'], [2])

    def test_invalid_conditions(self):
        path = self._make_orders()
        with self.assertRaises(ValueError):
            excel_filter(path, [])
        with self.assertRaises(ValueError):
            excel_filter(path, ['不是dict'])
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '不存在', 'op': '==', 'value': 1})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': 'like', 'value': '华'})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': '=='})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': 'contains', 'value': ''})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': 'contains', 'value': 1})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '金额', 'op': 'between', 'value': [1]})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '金额', 'op': 'between', 'value': [200, 100]})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': 'in', 'value': '华东'})
        with self.assertRaises(ValueError):
            excel_filter(path, {'op': '==', 'value': 1})
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'value': '华东'})

    def test_invalid_preview_limit(self):
        path = self._make_orders()
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': '地区', 'op': 'is_empty'}, preview_limit=-1)

    def test_output_directory_missing(self):
        path = self._make_orders()
        with self.assertRaises(OSError):
            excel_filter(path, {'column': '地区', 'op': 'is_empty'},
                         output_path=self.path('no_such_dir/out.xlsx'))

    def test_empty_workbook_rejected(self):
        path = self.path('empty.xlsx')
        workbook = openpyxl.Workbook()
        workbook.save(path)
        workbook.close()
        with self.assertRaises(ValueError):
            excel_filter(path, {'column': 'a', 'op': 'is_empty'})


class TestExcelSort(_TempDirCase):
    """excel_sort 的单元测试。"""

    HEADER = ['姓名', '部门', '分数', '入职日期']

    def _make_scores(self):
        """生成排序测试用的成绩表。

        Returns:
            str: 文件路径。
        """
        rows = [
            ['张三', 'B', 90, datetime.date(2024, 5, 1)],
            ['李四', 'A', 100, datetime.date(2023, 1, 15)],
            ['王五', 'A', None, datetime.date(2024, 1, 1)],
            ['赵六', 'B', 90, datetime.date(2022, 7, 9)],
            ['钱七', 'A', 85, None],
            ['孙八', 'B', '100', datetime.date(2024, 5, 1)],
        ]
        return _make_excel(self.path('scores.xlsx'), rows, header=self.HEADER)

    def _names(self, result):
        """取出预览里的姓名列表。

        Args:
            result (dict): excel_sort 的返回值。

        Returns:
            list: 姓名列表。
        """
        return [row['姓名'] for row in result['rows']]

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            excel_sort(self.path('nope.xlsx'), 'a')

    def test_missing_sheet(self):
        with self.assertRaises(ValueError):
            excel_sort(self._make_scores(), '分数', sheet_name='不存在')

    def test_single_column_numeric_desc_and_stable(self):
        result = excel_sort(self._make_scores(), '分数', ascending=False)
        # 数字 100（李四）→ 90（张三、赵六，保持原顺序）→ 85（钱七）→ 空值（王五）；
        # 文本形式的 '100'（孙八）按文本排在数字之前（与 Excel 对文本数字的处理一致）
        self.assertEqual(self._names(result), ['孙八', '李四', '张三', '赵六', '钱七', '王五'])

    def test_single_column_numeric_asc_and_blank_last(self):
        result = excel_sort(self._make_scores(), '分数')
        self.assertEqual(self._names(result), ['钱七', '张三', '赵六', '李四', '孙八', '王五'])

    def test_blank_last_regardless_of_direction(self):
        for ascending in (True, False):
            result = excel_sort(self._make_scores(), '分数', ascending=ascending)
            self.assertEqual(self._names(result)[-1], '王五')

        result = excel_sort(self._make_scores(), '入职日期', ascending=False)
        self.assertEqual(self._names(result)[-1], '钱七')

    def test_multi_column_sort(self):
        result = excel_sort(self._make_scores(), ['部门', '分数'], ascending=[True, False])
        self.assertEqual(self._names(result), ['李四', '钱七', '王五', '孙八', '张三', '赵六'])
        self.assertEqual(result['sort_columns'], ['部门', '分数'])
        self.assertEqual(result['ascending'], [True, False])

    def test_dates_chronological(self):
        result = excel_sort(self._make_scores(), '入职日期')
        self.assertEqual(self._names(result), ['赵六', '李四', '王五', '张三', '孙八', '钱七'])
        result = excel_sort(self._make_scores(), '入职日期', ascending=False)
        self.assertEqual(self._names(result), ['张三', '孙八', '王五', '李四', '赵六', '钱七'])

    def test_dates_before_1970_sort_chronologically(self):
        dates = [
            datetime.datetime(2024, 1, 1),
            datetime.datetime(1969, 12, 31, 23, 59, 59, 200000),
            datetime.datetime(1969, 12, 31, 23, 59, 59, 100000),
            datetime.datetime(1970, 1, 1),
            datetime.datetime(1800, 1, 1),
        ]
        path = _make_excel(self.path('old_dates.xlsx'), [[d] for d in dates], header=['日期'])
        result = excel_sort(path, '日期')
        self.assertEqual([row['日期'] for row in result['rows']], sorted(dates))
        result = excel_sort(path, '日期', ascending=False)
        self.assertEqual([row['日期'] for row in result['rows']], sorted(dates, reverse=True))

    def test_text_sort_case_insensitive(self):
        path = _make_excel(self.path('text.xlsx'), [['b'], ['A'], ['c'], ['B']], header=['名称'])
        result = excel_sort(path, '名称')
        # casefold 后：a、b、b、c，取值相同的保持原顺序（b 在 B 前面）
        self.assertEqual(result['rows'], [{'名称': 'A'}, {'名称': 'b'}, {'名称': 'B'}, {'名称': 'c'}])
        result = excel_sort(path, '名称', ascending=False)
        self.assertEqual(result['rows'], [{'名称': 'c'}, {'名称': 'b'}, {'名称': 'B'}, {'名称': 'A'}])

    def test_mixed_types_order(self):
        path = _make_excel(
            self.path('mixed.xlsx'),
            [[None], ['abc'], [10], ['2'], [datetime.date(2025, 1, 1)]],
            header=['值'],
        )
        result = excel_sort(path, '值')
        values = [row['值'] for row in result['rows']]
        # 数字（10）→ 日期 → 文本（'2'、'abc' 按文本字典序）→ 空值
        self.assertEqual(values[0], 10)
        self.assertEqual(values[1], datetime.datetime(2025, 1, 1))
        self.assertEqual(values[2], '2')
        self.assertEqual(values[3], 'abc')
        self.assertIsNone(values[4])

        result = excel_sort(path, '值', ascending=False)
        values = [row['值'] for row in result['rows']]
        # 降序时类型顺序相反：文本 → 日期 → 数字 → 空值仍最后
        self.assertEqual(values[0], 'abc')
        self.assertEqual(values[1], '2')
        self.assertEqual(values[2], datetime.datetime(2025, 1, 1))
        self.assertEqual(values[3], 10)
        self.assertIsNone(values[-1])

    def test_stable_sort_for_equal_keys(self):
        path = _make_excel(
            self.path('stable.xlsx'),
            [['a', 1, 'x'], ['b', 1, 'y'], ['c', 1, 'z']],
            header=['名', '组', '备注'],
        )
        result = excel_sort(path, '组')
        self.assertEqual([row['名'] for row in result['rows']], ['a', 'b', 'c'])
        result = excel_sort(path, '组', ascending=False)
        self.assertEqual([row['名'] for row in result['rows']], ['a', 'b', 'c'])

    def test_output_file_written_in_sorted_order(self):
        path = self._make_scores()
        out_path = self.path('sorted.xlsx')
        result = excel_sort(path, ['部门', '分数'], ascending=[True, False], output_path=out_path)

        self.assertEqual(result['output_path'], os.path.abspath(out_path))
        out = _read_rows(out_path)
        self.assertEqual(out[0], self.HEADER)
        self.assertEqual([row[0] for row in out[1:]], ['李四', '钱七', '王五', '孙八', '张三', '赵六'])
        self.assertEqual(out[1][2], 100)
        self.assertIsNone(out[3][2])

    def test_preview_limit(self):
        path = self._make_scores()
        result = excel_sort(path, '分数', ascending=False, preview_limit=2)
        self.assertEqual(len(result['rows']), 2)
        self.assertEqual(result['total'], 6)
        result = excel_sort(path, '分数', ascending=False, preview_limit=0)
        self.assertEqual(result['rows'], [])

    def test_invalid_arguments(self):
        path = self._make_scores()
        with self.assertRaises(ValueError):
            excel_sort(path, [])
        with self.assertRaises(ValueError):
            excel_sort(path, '')
        with self.assertRaises(ValueError):
            excel_sort(path, ['分数', '分数'])
        with self.assertRaises(ValueError):
            excel_sort(path, '不存在的列')
        with self.assertRaises(ValueError):
            excel_sort(path, ['部门', '分数'], ascending=[True])
        with self.assertRaises(ValueError):
            excel_sort(path, '分数', ascending='desc')
        with self.assertRaises(ValueError):
            excel_sort(path, '分数', preview_limit=-1)

    def test_output_directory_missing(self):
        with self.assertRaises(OSError):
            excel_sort(self._make_scores(), '分数', output_path=self.path('no_such_dir/out.xlsx'))

    def test_header_only_sheet(self):
        path = _make_excel(self.path('header_only.xlsx'), [], header=self.HEADER)
        result = excel_sort(path, '分数')
        self.assertEqual(result['total'], 0)
        self.assertEqual(result['rows'], [])

    def test_second_sheet(self):
        path = self.path('two_sheets.xlsx')
        workbook = openpyxl.Workbook()
        first = workbook.active
        first.title = '第一页'
        first.append(['值'])
        first.append([1])
        second = workbook.create_sheet('第二页')
        second.append(['值'])
        second.append([2])
        second.append([1])
        workbook.save(path)
        workbook.close()

        result = excel_sort(path, '值', ascending=False, sheet_name='第二页')
        self.assertEqual(result['sheet'], '第二页')
        self.assertEqual(result['rows'], [{'值': 2}, {'值': 1}])


class TestSkillWrappers(_TempDirCase):
    """skills/excel 下的三个 Skill 包装可正常导入并调用。"""

    def _load_skill(self, skill_name):
        """按文件路径加载 skills/excel/<skill_name>/__init__.py。

        Args:
            skill_name (str): Skill 名称。

        Returns:
            module: 已加载的 Skill 模块。
        """
        repo_root = str(Path(__file__).resolve().parents[2])
        if repo_root not in sys.path:
            sys.path.insert(0, repo_root)
        init_path = Path(repo_root) / 'skills' / 'excel' / skill_name / '__init__.py'
        spec = importlib.util.spec_from_file_location('skill_wrapper_{}'.format(skill_name), init_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_wrappers_import_and_run(self):
        find_replace = getattr(self._load_skill('excel_find_replace'), 'excel_find_replace')
        filter_rows = getattr(self._load_skill('excel_filter'), 'excel_filter')
        sort_rows = getattr(self._load_skill('excel_sort'), 'excel_sort')

        path = _make_excel(self.path('skills.xlsx'), [['旧名', 2], ['旧名二', 1]], header=['名称', '序号'])
        self.assertEqual(find_replace(path, '旧名', '新名')['replacements'], 2)
        self.assertEqual(filter_rows(path, {'column': '序号', 'op': '==', 'value': 2})['matched'], 1)
        self.assertEqual(sort_rows(path, '序号')['rows'][0]['序号'], 1)

    def test_wrappers_export_names(self):
        for skill_name in ('excel_find_replace', 'excel_filter', 'excel_sort'):
            module = self._load_skill(skill_name)
            self.assertEqual(module.__all__, [skill_name])
            self.assertTrue(callable(getattr(module, skill_name)))


if __name__ == '__main__':
    unittest.main()