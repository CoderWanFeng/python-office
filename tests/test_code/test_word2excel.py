# -*- coding: UTF-8 -*-
"""word2excel 的单元测试。

覆盖：
- rows 模式：单文件、多文件列对齐（乱序/增删列）、通栏标题跳过、无表头、指定表格序号
- kv 模式（空白模板驱动）：横向+纵向混合表头、合并单元格、空值、填写者增删行偏移、同目录模板自动跳过
- kv 模式（无模板自动识别）：多对键值、末尾冒号、左侧纵向合并分组栏、通栏标题跳过
- sheets 模式：分表导出、非法/超长表名清洗与重名去重、首行加粗
- 输出路径推导、异常边界校验、office.api.word / skills.word 公开入口
"""

import os
import tempfile
import unittest

from docx import Document
import openpyxl

from office.api import word as word_api
from office.lib.word.word2excel import word2excel
from skills.word import word2excel as skill_word2excel


def _add_table(doc, rows):
    """向 Document 追加一个按二维列表填充的表格。"""
    col_count = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=col_count)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            table.cell(r_idx, c_idx).text = val
    return table


def _read_sheet_rows(xlsx_path, sheet_name=None):
    wb = openpyxl.load_workbook(xlsx_path)
    try:
        ws = wb[sheet_name] if sheet_name else wb.active
        return [list(row) for row in ws.iter_rows(values_only=True)]
    finally:
        wb.close()


def _build_form_doc(
    path,
    name='',
    gender='',
    dept='',
    remark1='',
    intro='',
    remark2='',
    extra_row=False,
):
    """构造带通栏标题、横向/纵向表头、合并单元格和重复标签的表单 Word。"""
    doc = Document()
    rows = 6 if extra_row else 5
    table = doc.add_table(rows=rows, cols=4)

    # 第 0 行：通栏标题
    table.cell(0, 0).merge(table.cell(0, 3))
    table.cell(0, 0).text = '员工信息登记表'

    # 第 1 行：两对横向键值
    table.cell(1, 0).text = '姓名：'
    table.cell(1, 1).text = name
    table.cell(1, 2).text = '性别'
    table.cell(1, 3).text = gender

    r = 2
    if extra_row:
        # 模拟用户擅自插入了一行自定义说明，导致后续所有字段行号整体下移
        table.cell(r, 0).merge(table.cell(r, 3))
        table.cell(r, 0).text = '（补充说明行）'
        r += 1

    # 部门（横向）+ 第一个备注（横向）
    table.cell(r, 0).text = '部门'
    table.cell(r, 1).text = dept
    table.cell(r, 2).text = '备注'
    table.cell(r, 3).text = remark1

    # 纵向表头：个人简介 / 第二个备注（标签在上，填空位在下）
    table.cell(r + 1, 0).merge(table.cell(r + 1, 1))
    table.cell(r + 1, 0).text = '个人简介'
    table.cell(r + 1, 2).merge(table.cell(r + 1, 3))
    table.cell(r + 1, 2).text = '备注'

    table.cell(r + 2, 0).merge(table.cell(r + 2, 1))
    table.cell(r + 2, 0).text = intro
    table.cell(r + 2, 2).merge(table.cell(r + 2, 3))
    table.cell(r + 2, 2).text = remark2

    doc.save(path)
    return path


class TestWord2ExcelRowsMode(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _p(self, *parts):
        return os.path.join(self.root, *parts)

    def test_single_file_skips_merged_banner_and_writes_excel(self):
        doc_path = self._p('report.docx')
        doc = Document()
        table = doc.add_table(rows=4, cols=3)
        table.cell(0, 0).merge(table.cell(0, 2))
        table.cell(0, 0).text = '2026年销售明细'
        for idx, text in enumerate(['姓名', '金额', '城市']):
            table.cell(1, idx).text = text
        for idx, text in enumerate(['张三', '100', '北京']):
            table.cell(2, idx).text = text
        for idx, text in enumerate(['李四', '200', '上海']):
            table.cell(3, idx).text = text
        doc.save(doc_path)

        out = self._p('out', 'result.xlsx')
        res = word2excel(doc_path, output_path=out)

        self.assertEqual(res['mode'], 'rows')
        self.assertEqual(res['tables_extracted'], 1)
        self.assertEqual(res['rows_written'], 2)
        self.assertEqual(res['columns'], ['来源文件', '表格序号', '姓名', '金额', '城市'])
        rows = _read_sheet_rows(out)
        self.assertEqual(rows[0], ['来源文件', '表格序号', '姓名', '金额', '城市'])
        self.assertEqual(rows[1], ['report.docx', 1, '张三', '100', '北京'])
        self.assertEqual(rows[2], ['report.docx', 1, '李四', '200', '上海'])

    def test_batch_folder_aligns_mismatched_columns_and_skips_temp_files(self):
        in_dir = self._p('docs')
        sub_dir = os.path.join(in_dir, 'sub')
        os.makedirs(sub_dir)

        d1 = Document()
        _add_table(d1, [['姓名', '金额'], ['张三', '100']])
        d1.save(os.path.join(in_dir, 'a.docx'))

        # 子目录文件列顺序不同且新增「备注」列
        d2 = Document()
        _add_table(d2, [['金额', '姓名', '备注'], ['200', '李四', '加急']])
        d2.save(os.path.join(sub_dir, 'b.docx'))

        # Word 临时锁文件应被忽略
        d_tmp = Document()
        _add_table(d_tmp, [['姓名', '金额'], ['临时', '999']])
        d_tmp.save(os.path.join(in_dir, '~$a.docx'))

        # 无表格文档应进入 skipped_files
        d_empty = Document()
        d_empty.add_paragraph('仅正文无表格')
        d_empty.save(os.path.join(in_dir, 'c_no_table.docx'))

        res = word2excel(in_dir, output_path=self._p('out_dir'))

        self.assertEqual(res['tables_extracted'], 2)
        self.assertEqual(res['rows_written'], 2)
        self.assertEqual(len(res['files']), 2)
        self.assertEqual(len(res['skipped_files']), 1)
        self.assertTrue(res['output_file'].endswith('docs_tables.xlsx'))
        rows = _read_sheet_rows(res['output_file'])
        self.assertEqual(rows[0], ['来源文件', '表格序号', '姓名', '金额', '备注'])
        self.assertEqual(rows[1], ['a.docx', 1, '张三', '100', None])
        self.assertEqual(rows[2], [os.path.join('sub', 'b.docx'), 1, '李四', '200', '加急'])

    def test_header_false_include_source_false_and_table_index(self):
        doc_path = self._p('multi.docx')
        doc = Document()
        _add_table(doc, [['表0A', '表0B']])
        _add_table(doc, [['值1', '值2'], ['值3', '值4']])
        _add_table(doc, [['值5', '值6']])
        doc.save(doc_path)

        out = self._p('only_second.xlsx')
        res = word2excel(
            doc_path,
            output_path=out,
            table_index=1,
            header=False,
            include_source=False,
        )
        self.assertEqual(res['tables_extracted'], 1)
        self.assertEqual(res['rows_written'], 2)
        self.assertEqual(res['columns'], ['列1', '列2'])
        rows = _read_sheet_rows(out)
        self.assertEqual(rows, [['列1', '列2'], ['值1', '值2'], ['值3', '值4']])

        out_list = self._p('first_and_third.xlsx')
        res_list = word2excel(
            doc_path,
            output_path=out_list,
            table_index=[0, 2],
            header=False,
            include_source=False,
        )
        self.assertEqual(res_list['tables_extracted'], 2)
        self.assertEqual(res_list['rows_written'], 2)

    def test_recursive_false_ignores_subdirectories(self):
        in_dir = self._p('top')
        sub_dir = os.path.join(in_dir, 'nested')
        os.makedirs(sub_dir)

        d1 = Document()
        _add_table(d1, [['名称'], ['顶层']])
        d1.save(os.path.join(in_dir, 'a.docx'))

        d2 = Document()
        _add_table(d2, [['名称'], ['子目录']])
        d2.save(os.path.join(sub_dir, 'b.docx'))

        out = self._p('non_recursive.xlsx')
        res = word2excel(in_dir, output_path=out, recursive=False)
        self.assertEqual(res['rows_written'], 1)
        self.assertEqual(len(res['files']), 1)


class TestWord2ExcelKvMode(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _p(self, *parts):
        return os.path.join(self.root, *parts)

    def test_template_driven_extraction_handles_mixed_directions_and_resized_tables(self):
        forms_dir = self._p('forms')
        os.makedirs(forms_dir)

        # 空白模板放在同一目录下，应自动跳过
        tpl = _build_form_doc(os.path.join(forms_dir, '00_空白模板.docx'))
        # 正常填写（留空部分字段）
        _build_form_doc(
            os.path.join(forms_dir, '01_张三.docx'),
            name='张三',
            gender='男',
            dept='研发部',
            remark1='',
            intro='熟悉 Python',
            remark2='可出差',
        )
        # 用户擅自插入一行导致后续行号偏移，仍应按标签名正确提取
        _build_form_doc(
            os.path.join(forms_dir, '02_李四.docx'),
            name='李四',
            gender='女',
            dept='产品部',
            remark1='转岗',
            intro='B端产品经理',
            remark2='已入职',
            extra_row=True,
        )

        out = self._p('summary.xlsx')
        res = word2excel(forms_dir, output_path=out, template_file=tpl)

        self.assertEqual(res['mode'], 'kv')
        self.assertEqual(res['rows_written'], 2)
        self.assertEqual(len(res['files']), 2)
        self.assertEqual(len(res['skipped_files']), 1)
        self.assertEqual(
            res['columns'],
            ['来源文件', '姓名', '性别', '部门', '备注', '个人简介', '备注_2'],
        )
        rows = _read_sheet_rows(out)
        self.assertEqual(
            rows[1],
            ['01_张三.docx', '张三', '男', '研发部', None, '熟悉 Python', '可出差'],
        )
        self.assertEqual(
            rows[2],
            ['02_李四.docx', '李四', '女', '产品部', '转岗', 'B端产品经理', '已入职'],
        )

    def test_auto_kv_mode_handles_group_header_and_merged_value_cells(self):
        doc_path = self._p('card.docx')
        doc = Document()
        table = doc.add_table(rows=3, cols=5)
        # 左侧第 0 列纵向合并两行作为分组标题「基本信息」
        table.cell(0, 0).merge(table.cell(1, 0))
        table.cell(0, 0).text = '基本信息'
        table.cell(0, 1).text = '姓名：'
        table.cell(0, 2).text = '王五'
        table.cell(0, 3).text = '年龄:'
        table.cell(0, 4).text = '28'
        table.cell(1, 1).text = '城市'
        table.cell(1, 2).text = '杭州'
        table.cell(1, 3).text = '岗位'
        table.cell(1, 4).text = '工程师'
        # 第 2 行：右侧 4 格合并为一个长文本值
        table.cell(2, 0).text = '说明'
        table.cell(2, 1).merge(table.cell(2, 4))
        table.cell(2, 1).text = '无特殊说明'
        doc.save(doc_path)

        out = self._p('card.xlsx')
        res = word2excel(doc_path, output_path=out, mode='kv', include_source=False)

        self.assertEqual(res['mode'], 'kv')
        self.assertEqual(res['columns'], ['姓名', '年龄', '城市', '岗位', '说明'])
        rows = _read_sheet_rows(out)
        self.assertEqual(rows[1], ['王五', '28', '杭州', '工程师', '无特殊说明'])


class TestWord2ExcelSheetsModeAndValidation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _p(self, *parts):
        return os.path.join(self.root, *parts)

    def test_sheets_mode_exports_separate_sheets_with_safe_names(self):
        in_dir = self._p('batch')
        os.makedirs(in_dir)
        long_name = 'A' * 35 + '[测试].docx'
        doc = Document()
        _add_table(doc, [['列A', '列B'], ['1', '2']])
        _add_table(doc, [['列C'], ['3']])
        doc.save(os.path.join(in_dir, long_name))

        out = self._p('sheets.xlsx')
        res = word2excel(in_dir, output_path=out, mode='sheets')

        self.assertEqual(res['mode'], 'sheets')
        self.assertEqual(res['tables_extracted'], 2)
        self.assertEqual(res['rows_written'], 2)
        self.assertEqual(len(res['sheets']), 2)
        self.assertEqual(len(set(res['sheets'])), 2)
        for name in res['sheets']:
            self.assertLessEqual(len(name), 31)

        wb = openpyxl.load_workbook(out)
        try:
            ws = wb[res['sheets'][0]]
            self.assertTrue(ws['A1'].font.bold)
            self.assertEqual([list(r) for r in ws.iter_rows(values_only=True)], [['列A', '列B'], ['1', '2']])
        finally:
            wb.close()

    def test_invalid_inputs_raise_clear_errors(self):
        with self.assertRaises(FileNotFoundError):
            word2excel(self._p('missing.docx'))

        bad_ext = self._p('note.txt')
        with open(bad_ext, 'w', encoding='utf-8') as f:
            f.write('hi')
        with self.assertRaises(ValueError):
            word2excel(bad_ext)

        empty_dir = self._p('empty')
        os.makedirs(empty_dir)
        with self.assertRaises(ValueError):
            word2excel(empty_dir)

        doc_path = self._p('one.docx')
        doc = Document()
        _add_table(doc, [['A'], ['1']])
        doc.save(doc_path)

        with self.assertRaises(ValueError):
            word2excel(doc_path, mode='unknown')
        with self.assertRaises(ValueError):
            word2excel(doc_path, mode='rows', template_file=doc_path)
        with self.assertRaises(ValueError):
            word2excel(doc_path, table_index=-1)
        with self.assertRaises(ValueError):
            word2excel(doc_path, table_index=True)
        with self.assertRaises(ValueError):
            word2excel(doc_path, table_index=5)

    def test_public_api_and_skill_entrypoints(self):
        doc_path = self._p('api.docx')
        doc = Document()
        _add_table(doc, [['姓名', '分数'], ['小明', '95']])
        doc.save(doc_path)

        out1 = self._p('api_out.xlsx')
        res1 = word_api.word2excel(input_path=doc_path, output_path=out1)
        self.assertEqual(res1['rows_written'], 1)
        self.assertTrue(os.path.isfile(out1))

        out2 = self._p('skill_out.xlsx')
        res2 = skill_word2excel(input_path=doc_path, output_path=out2)
        self.assertEqual(res2['rows_written'], 1)
        self.assertTrue(os.path.isfile(out2))


if __name__ == '__main__':
    unittest.main()
