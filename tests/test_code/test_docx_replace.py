# -*- coding: UTF-8 -*-
"""docx_replace / docx_batch_replace 的单元测试。

运行方式（在仓库根目录）：
    pytest tests/test_code/test_docx_replace.py -v
"""

import os
import tempfile
import unittest
from pathlib import Path

from docx import Document

from office.lib.word.docx_replace import docx_replace, docx_batch_replace


def _make_docx(path, paragraphs, header=None):
    """生成一个用于测试的 Word 文件。

    Args:
        path (str): 输出文件路径。
        paragraphs (list): 段落文字列表。
        header (str, optional): 页眉文字，None 表示不写页眉。

    Returns:
        str: 文件路径。
    """
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    if header:
        document.sections[0].header.paragraphs[0].text = header
    document.save(path)
    return path


def _read_paragraphs(path):
    """读取 Word 文件的段落文字。

    Args:
        path (str): 文件路径。

    Returns:
        list: 段落文字列表。
    """
    return [p.text for p in Document(path).paragraphs]


class TestDocxReplace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_replace_across_runs_keeps_format(self):
        path = os.path.join(self.root, 'a.docx')
        document = Document()
        paragraph = document.add_paragraph()
        paragraph.add_run('甲方：')
        paragraph.add_run('旧公司').bold = True
        paragraph.add_run('名称')
        document.save(path)

        count = docx_replace(path, '旧公司名称', '新公司')

        self.assertEqual(count, 1)
        self.assertEqual(_read_paragraphs(path)[0], '甲方：新公司')
        self.assertTrue(Document(path).paragraphs[0].runs[0].text == '甲方：')

    def test_output_file_keeps_original(self):
        path = os.path.join(self.root, 'a.docx')
        _make_docx(path, ['2025年总结'])
        out = os.path.join(self.root, 'out', 'b.docx')

        count = docx_replace(path, '2025年', '2026年', output_file=out)

        self.assertEqual(count, 1)
        self.assertEqual(_read_paragraphs(path), ['2025年总结'])
        self.assertEqual(_read_paragraphs(out), ['2026年总结'])

    def test_dict_rules_and_header(self):
        path = os.path.join(self.root, 'a.docx')
        _make_docx(path, ['金额：100元'], header='旧抬头')

        count = docx_replace(path, {'100元': '200元', '旧抬头': '新抬头'})

        self.assertEqual(count, 2)
        self.assertEqual(_read_paragraphs(path), ['金额：200元'])
        self.assertEqual(
            Document(path).sections[0].header.paragraphs[0].text, '新抬头'
        )

    def test_delete_text_with_empty_string(self):
        path = os.path.join(self.root, 'a.docx')
        _make_docx(path, ['A-临时-B'])

        count = docx_replace(path, '-临时', '')

        self.assertEqual(count, 1)
        self.assertEqual(_read_paragraphs(path), ['A-B'])

    def test_replace_in_table(self):
        path = os.path.join(self.root, 'a.docx')
        document = Document()
        table = document.add_table(rows=1, cols=1)
        table.cell(0, 0).text = '旧值'
        document.save(path)

        count = docx_replace(path, '旧值', '新值')

        self.assertEqual(count, 1)
        self.assertEqual(Document(path).tables[0].cell(0, 0).text, '新值')

    def test_replace_in_merged_table_cells_only_once(self):
        path = os.path.join(self.root, 'merged.docx')
        document = Document()
        table = document.add_table(rows=2, cols=2)
        table.cell(0, 0).merge(table.cell(0, 1))
        table.cell(0, 0).text = '公司'
        table.cell(1, 0).merge(table.cell(1, 1))
        table.cell(1, 0).text = '公司名称'
        document.save(path)

        count = docx_replace(path, '公司', 'XX公司')

        reloaded = Document(path)
        self.assertEqual(count, 2)
        self.assertEqual(reloaded.tables[0].cell(0, 0).text, 'XX公司')
        self.assertEqual(reloaded.tables[0].cell(1, 0).text, 'XX公司名称')

    def test_replace_in_vertically_merged_table_cells_only_once(self):
        path = os.path.join(self.root, 'vmerged.docx')
        document = Document()
        table = document.add_table(rows=3, cols=2)
        table.cell(0, 0).merge(table.cell(2, 0))
        table.cell(0, 0).text = '公司'
        table.cell(0, 1).text = '部门'
        document.save(path)

        count = docx_replace(path, '公司', 'XX公司')

        reloaded = Document(path)
        self.assertEqual(count, 1)
        self.assertEqual(reloaded.tables[0].cell(0, 0).text, 'XX公司')

    def test_replace_in_shared_and_independent_section_headers_footers(self):
        path = os.path.join(self.root, 'sections.docx')
        document = Document()
        document.sections[0].header.paragraphs[0].text = '公司机密'
        document.sections[0].footer.paragraphs[0].text = '公司版权'
        # 第 2 节默认继承第 1 节页眉页脚
        document.add_section()
        # 第 3 节页眉独立，页脚仍继承第 1 节
        section3 = document.add_section()
        section3.header.is_linked_to_previous = False
        section3.header.paragraphs[0].text = '公司附录'
        document.save(path)

        count = docx_replace(path, '公司', 'XX公司')

        reloaded = Document(path)
        # 共 3 处：第 1 节页眉、第 1 节页脚、第 3 节独立页眉
        self.assertEqual(count, 3)
        self.assertEqual(reloaded.sections[0].header.paragraphs[0].text, 'XX公司机密')
        self.assertEqual(reloaded.sections[1].header.paragraphs[0].text, 'XX公司机密')
        self.assertEqual(reloaded.sections[2].header.paragraphs[0].text, 'XX公司附录')
        self.assertEqual(reloaded.sections[0].footer.paragraphs[0].text, 'XX公司版权')
        self.assertEqual(reloaded.sections[2].footer.paragraphs[0].text, 'XX公司版权')

    def test_missing_file_and_bad_rules(self):
        with self.assertRaises(FileNotFoundError):
            docx_replace(os.path.join(self.root, 'none.docx'), 'a', 'b')
        path = _make_docx(os.path.join(self.root, 'a.docx'), ['x'])
        with self.assertRaises(ValueError):
            docx_replace(path, '', 'b')
        with self.assertRaises(ValueError):
            docx_replace(path, {})
        doc_path = os.path.join(self.root, 'a.doc')
        open(doc_path, 'wb').close()
        with self.assertRaises(ValueError):
            docx_replace(doc_path, 'a', 'b')


class TestDocxBatchReplace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_batch_replace_to_output_dir(self):
        os.makedirs(os.path.join(self.root, 'in', 'sub'))
        _make_docx(os.path.join(self.root, 'in', 'a.docx'), ['旧名字'])
        _make_docx(os.path.join(self.root, 'in', 'sub', 'b.docx'), ['无关内容'])
        out = os.path.join(self.root, 'out')

        result = docx_batch_replace(
            os.path.join(self.root, 'in'), '旧名字', '新名字', output_dir=out
        )

        self.assertEqual(result['total_files'], 2)
        self.assertEqual(result['changed_files'], 1)
        self.assertEqual(result['total_replacements'], 1)
        self.assertEqual(
            _read_paragraphs(os.path.join(self.root, 'in', 'a.docx')), ['旧名字']
        )
        self.assertEqual(_read_paragraphs(os.path.join(out, 'a.docx')), ['新名字'])
        self.assertEqual(
            _read_paragraphs(os.path.join(out, 'sub', 'b.docx')), ['无关内容']
        )

    def test_batch_empty_dir_raises(self):
        empty = os.path.join(self.root, 'empty')
        os.makedirs(empty)
        with self.assertRaises(ValueError):
            docx_batch_replace(empty, 'a', 'b')


if __name__ == '__main__':
    unittest.main()
