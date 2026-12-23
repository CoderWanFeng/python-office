# -*- coding: UTF-8 -*-
"""excel2word 的单元测试。

覆盖：常规转换、多工作表、表头开关、指定工作表、隐藏工作表跳过、
输出路径的目录/文件两种形态、日期与公式取值、异常分支。
所有输出都落在 setUp 建立的临时目录里。
"""

import datetime
import os
import tempfile
import unittest

import openpyxl
from docx import Document

from office.lib.excel.excel2word import excel2word


def _make_workbook(path, sheets):
    """生成测试用 Excel：sheets 是 {工作表名: 二维数据} 字典。"""
    workbook = openpyxl.Workbook()
    default_sheet = workbook.active
    first = True
    for name, rows in sheets.items():
        if first:
            default_sheet.title = name
            first = False
        else:
            default_sheet = workbook.create_sheet(name)
        for row in rows:
            default_sheet.append(row)
    workbook.save(path)
    workbook.close()


class TestExcel2Word(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.excel = os.path.join(self.tmp.name, 'demo.xlsx')

    def _write_doc(self, filename):
        """临时目录内拼接输出文件路径，保证所有产物都留在临时目录里。"""
        return os.path.join(self.tmp.name, filename)

    def test_convert_basic(self):
        """常规转换：表头加粗、边框样式、返回值齐全。"""
        _make_workbook(self.excel, {'成绩': [['姓名', '分数'], ['晚枫', 100], ['小枫', 95]]})
        result = excel2word(self.excel, output_path=self._write_doc('basic.docx'))

        self.assertTrue(os.path.isfile(result['output_file']))
        self.assertEqual(result['sheets'], ['成绩'])
        self.assertEqual(result['skipped_sheets'], [])
        self.assertEqual(result['table_rows'], 2)

        document = Document(result['output_file'])
        self.assertEqual([p.text for p in document.paragraphs if p.text.strip()], ['成绩'])
        table = document.tables[0]
        self.assertEqual(len(table.rows), 3)
        self.assertEqual(table.cell(0, 0).text, '姓名')
        self.assertTrue(table.cell(0, 0).paragraphs[0].runs[0].bold)
        self.assertEqual(table.cell(2, 1).text, '95')
        self.assertFalse(table.cell(2, 1).paragraphs[0].runs[0].bold)

    def test_convert_without_header(self):
        """header=False 时首行不加粗。"""
        _make_workbook(self.excel, {'名单': [['晚枫'], ['小枫']]})
        excel2word(self.excel, output_path=self._write_doc('noheader.docx'),
                   header=False)
        table = Document(self._write_doc('noheader.docx')).tables[0]
        self.assertIsNone(table.cell(0, 0).paragraphs[0].runs[0].bold)

    def test_multiple_sheets(self):
        """多工作表：每个工作表一个标题 + 表格，顺序跟随工作簿。"""
        _make_workbook(self.excel, {
            '第一': [['列A'], ['1']],
            '第二': [['列B'], ['2']],
            '第三': [['列C'], ['3']],
        })
        result = excel2word(self.excel, output_path=self._write_doc('multi.docx'))
        self.assertEqual(result['sheets'], ['第一', '第二', '第三'])
        document = Document(result['output_file'])
        self.assertEqual([p.text for p in document.paragraphs if p.text.strip()],
                         ['第一', '第二', '第三'])
        self.assertEqual(len(document.tables), 3)

    def test_choose_sheets(self):
        """指定单个或多个工作表，顺序跟随工作簿而不是参数。"""
        _make_workbook(self.excel, {
            '一': [['A'], ['1']],
            '二': [['B'], ['2']],
            '三': [['C'], ['3']],
        })
        result = excel2word(self.excel, output_path=self._write_doc('one.docx'), sheet_names='二')
        self.assertEqual(result['sheets'], ['二'])

        result = excel2word(self.excel, output_path=self._write_doc('two.docx'),
                            sheet_names=['三', '一'])
        self.assertEqual(result['sheets'], ['一', '三'])

    def test_missing_sheet_raises(self):
        """指定的表不存在时报错。"""
        _make_workbook(self.excel, {'一': [['A'], ['1']]})
        with self.assertRaises(ValueError):
            excel2word(self.excel, output_path=self._write_doc('x.docx'), sheet_names='九')

    def test_hidden_sheets_skipped(self):
        """默认跳过隐藏工作表；显式点名隐藏表按不存在处理并报错。"""
        _make_workbook(self.excel, {'一': [['A'], ['1']], '二': [['B'], ['2']]})
        workbook = openpyxl.load_workbook(self.excel)
        workbook['二'].sheet_state = 'hidden'
        workbook.save(self.excel)
        workbook.close()

        result = excel2word(self.excel, output_path=self._write_doc('hidden.docx'))
        self.assertEqual(result['sheets'], ['一'])
        self.assertEqual(result['skipped_sheets'], ['二'])

        # 隐藏表在 Excel 界面上不可见，点名它视为不存在，报错并列出可用表
        with self.assertRaises(ValueError):
            excel2word(self.excel, output_path=self._write_doc('hidden2.docx'),
                       sheet_names='二')

    def test_output_path_directory(self):
        """output_path 是目录时，自动命名为 <Excel文件名>.docx。"""
        _make_workbook(self.excel, {'表': [['列'], ['值']]})
        result = excel2word(self.excel, output_path=self.tmp.name)
        self.assertEqual(os.path.basename(result['output_file']), 'demo.docx')
        self.assertTrue(os.path.isfile(result['output_file']))

    def test_output_path_file(self):
        """output_path 以 .docx 结尾时直接作为文件名，中间目录自动创建。"""
        _make_workbook(self.excel, {'表': [['列'], ['值']]})
        target = os.path.join(self.tmp.name, 'out', 'sub', '报告.docx')
        result = excel2word(self.excel, output_path=target)
        self.assertEqual(result['output_file'], target)
        self.assertTrue(os.path.isfile(target))

    def test_datetime_and_formula(self):
        """日期时间按常见格式输出；公式取保存时的计算结果。"""
        workbook = openpyxl.Workbook()
        ws = workbook.active
        ws.title = '计算'
        ws['A1'] = '日期'
        ws['B1'] = '公式'
        ws['A2'] = datetime.datetime(2026, 1, 1, 12, 30, 0)
        ws['A3'] = datetime.date(2026, 2, 1)
        ws['B2'] = '=SUM(1, 2)'
        workbook.save(self.excel)
        workbook.close()

        excel2word(self.excel, output_path=self._write_doc('date.docx'))
        table = Document(self._write_doc('date.docx')).tables[0]
        self.assertEqual(table.cell(1, 0).text, '2026-01-01 12:30:00')
        self.assertEqual(table.cell(2, 0).text, '2026-02-01')
        # 公式在上一步未保存缓存值，data_only 模式下读到 None → 空字符串
        self.assertEqual(table.cell(1, 1).text, '')

    def test_ragged_rows(self):
        """行内列数不齐时补空，不报错。"""
        _make_workbook(self.excel, {
            '参差': [['列一', '列二', '列三'], ['只有一']],
        })
        result = excel2word(self.excel, output_path=self._write_doc('ragged.docx'))
        table = Document(result['output_file']).tables[0]
        self.assertEqual(len(table.columns), 3)
        self.assertEqual(table.cell(1, 1).text, '')
        self.assertEqual(table.cell(1, 2).text, '')

    def test_trailing_empty_rows_ignored(self):
        """表尾整行空值不影响数据行统计。"""
        _make_workbook(self.excel, {'表': [['列'], ['值'], [None], [None]]})
        result = excel2word(self.excel, output_path=self._write_doc('trail.docx'))
        self.assertEqual(result['table_rows'], 1)
        table = Document(result['output_file']).tables[0]
        self.assertEqual(len(table.rows), 2)

    def test_blank_sheet_placeholder(self):
        """空工作表输出占位文字，其他表正常转换。"""
        _make_workbook(self.excel, {'有数据': [['列'], ['值']], '空白': [['列', None]]})
        wb2 = openpyxl.load_workbook(self.excel)
        wb2['空白']['A1'] = None
        wb2.save(self.excel)
        wb2.close()

        result = excel2word(self.excel, output_path=self._write_doc('blank.docx'))
        self.assertEqual(result['sheets'], ['有数据', '空白'])
        document = Document(result['output_file'])
        self.assertEqual(document.paragraphs[-1].text, '（空工作表）')
        self.assertEqual(len(document.tables), 1)

    def test_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            excel2word(os.path.join(self.tmp.name, '不存在.xlsx'))

    def test_unsupported_extension(self):
        """扩展名检查发生在读文件之前，空内容的 .xls 即可触发。"""
        legacy = self._write_doc('old.xls')
        open(legacy, 'a', encoding='utf-8').close()
        with self.assertRaises(ValueError):
            excel2word(legacy)

    def test_bad_table_style(self):
        _make_workbook(self.excel, {'表': [['列'], ['值']]})
        with self.assertRaises(ValueError):
            excel2word(self.excel, output_path=self._write_doc('style.docx'),
                       table_style='不存在的样式')


if __name__ == '__main__':
    unittest.main()
