"""PDF功能测试模块。

该模块包含对python-office库中PDF相关功能的单元测试。
"""

import os
import tempfile
import unittest

from office.api.pdf import *
from tests.test_utils.test_input import stub_stdin


class TestPDF(unittest.TestCase):
    """PDF功能测试类。
    
    该类包含对PDF相关API的单元测试方法。
    """

    @classmethod
    def setUpClass(cls):
        cls.INPUT_PDF = '../test_files/pdf/程序员晚枫.pdf'

    @staticmethod
    def _make_pdf(path):
        import pymupdf
        doc = pymupdf.open()
        page = doc.new_page()
        page.insert_text((72, 72), 'python-office')
        doc.save(path)
        doc.close()

    @staticmethod
    def _make_pages_pdf(path, pages):
        import pymupdf
        doc = pymupdf.open()
        for index in range(pages):
            doc.new_page().insert_text((72, 72), f'PAGE-{index + 1}')
        doc.save(path)
        doc.close()

    def test_split4pdf_default_page_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            import pymupdf
            pdf_file = os.path.join(tmp, 'three_pages.pdf')
            self._make_pages_pdf(pdf_file, 3)
            out_file = os.path.join(tmp, 'split.pdf')
            split4pdf(input_file=pdf_file, output_file=out_file)
            self.assertTrue(os.path.exists(out_file))
            result = pymupdf.open(out_file)
            self.assertEqual(result.page_count, 3)
            result.close()

    def test_split4pdf_page_number_is_one_based(self):
        with tempfile.TemporaryDirectory() as tmp:
            import pymupdf
            pdf_file = os.path.join(tmp, 'three_pages.pdf')
            self._make_pages_pdf(pdf_file, 3)
            out_file = os.path.join(tmp, 'second_page.pdf')
            split4pdf(input_file=pdf_file, output_file=out_file, from_page=2, to_page=2)
            result = pymupdf.open(out_file)
            self.assertEqual(result.page_count, 1)
            self.assertEqual(result[0].get_text().strip(), 'PAGE-2')
            result.close()

    def test_add_watermark(self):
        stub_stdin(self, f'{self.INPUT_PDF}\npython-office\n')  # 依次输入
        add_watermark()

    def test_add_watermark_by_parameters(self):
        add_watermark_by_parameters(
            input_file=self.INPUT_PDF,
            mark_str='python-office',
            output_file='../test_files/pdf/test_add_watermark_by_parameters/参数-水印-测试.pdf')

    def test_pdf2imgs(self):
        pdf2imgs(
            input_file=self.INPUT_PDF,
            output_file='../test_files/pdf/test_pdf2imgs')

    def test_pdf2imgs_output_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf_file = os.path.join(tmp, 'sample.pdf')
            self._make_pdf(pdf_file)
            out_dir = os.path.join(tmp, 'imgs')
            pdf2imgs(input_file=pdf_file, output_file=out_dir)
            self.assertTrue(os.listdir(out_dir))

    def test_pdf2imgs_default_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf_file = os.path.join(tmp, 'sample.pdf')
            self._make_pdf(pdf_file)
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                pdf2imgs(input_file=pdf_file)
            finally:
                os.chdir(cwd)
            self.assertTrue([f for f in os.listdir(tmp) if f.endswith('.jpg')])

    # def test_file2pdf(self):
    #     file2pdf(
    #         file_type='txt',
    #         path=r'./test_files/popdf/in.popdf',
    #     )

    def test_pdf2docx(self):
        pdf2docx(
            input_file=self.INPUT_PDF,
            output_file=r'../test_files/pdf/test_pdf2docx/out.docx'
        )

    def test_pdf2docx_path(self):
        pdf2docx(
            input_path=r'../test_files/pdf/',
            output_path=r'../test_files/pdf/test_pdf2docx_path/'
        )

    def test_pdf2docx_path_default_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf_file = os.path.join(tmp, 'sample.pdf')
            self._make_pdf(pdf_file)
            pdf2docx(input_path=tmp)
            self.assertTrue(os.path.exists(os.path.join(tmp, 'sample.docx')))

    def test_merge2pdf(self):
        merge2pdf(
            input_file_list=[self.INPUT_PDF, self.INPUT_PDF],
            output_file=r'../test_files/pdf/test_merge2pdf/merge2pdf.pdf'
        )

    def test_single_encrypt4pdf(self):
        """
        测试单个PDF文件加密功能

        该函数测试encrypt4pdf函数对单个PDF文件进行加密的能力，
        将指定的输入PDF文件加密后保存到指定输出路径
        """
        encrypt4pdf(
            input_file=self.INPUT_PDF,
            output_file=r'../test_files/pdf/test_single_encrypt4pdf/encrypted.pdf',
            password='123456'
        )

    def test_batch_encrypt4pdf(self):
        """
        测试批量PDF文件加密功能

        该函数测试encrypt4pdf函数对多个PDF文件进行批量加密的能力，
        将指定输入目录下的所有PDF文件加密后保存到指定输出目录
        """
        encrypt4pdf(
            input_path=r'../test_files/pdf/',
            output_path=r'../test_files/pdf/test_batch_encrypt4pdf/',
            password='123456'
        )

    def test_single_decrypt4pdf(self):
        decrypt4pdf(
            input_file=r'../test_files/pdf/test_single_encrypt4pdf/encrypted.pdf',
            output_file=r'../test_files/pdf/test_single_decrypt4pdf/decrypted.pdf',
            password='123456')

    def test_batch_decrypt4pdf(self):
        decrypt4pdf(
            input_path=r'../test_files/pdf/test_batch_encrypt4pdf/',
            output_path=r'../test_files/pdf/test_batch_decrypt4pdf/',
            password='123456'
        )

    def test_encrypt_and_decrypt4pdf_default_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            import pymupdf
            from pypdf import PdfReader
            pdf_file = os.path.join(tmp, 'report.pdf')
            self._make_pdf(pdf_file)

            encrypt4pdf(password='123456', input_file=pdf_file)
            encrypted = os.path.join(tmp, 'report_encrypted.pdf')
            self.assertTrue(os.path.exists(encrypted))
            with open(encrypted, 'rb') as file:
                reader = PdfReader(file)
                self.assertGreater(reader.decrypt('123456'), 0)
                self.assertEqual(len(reader.pages), 1)

            decrypt4pdf(password='123456', input_file=encrypted)
            decrypted = os.path.join(tmp, 'report_encrypted_decrypted.pdf')
            self.assertTrue(os.path.exists(decrypted))
            doc = pymupdf.open(decrypted)
            self.assertEqual(doc.page_count, 1)
            doc.close()

    def test_del4pdf_default_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            import pymupdf
            pdf_file = os.path.join(tmp, 'three_pages.pdf')
            doc = pymupdf.open()
            for index in range(3):
                doc.new_page().insert_text((72, 72), f'PAGE-{index + 1}')
            doc.save(pdf_file)
            doc.close()

            del4pdf(input_file=pdf_file, page_nums=[1])
            output = os.path.join(tmp, 'three_pages_del.pdf')
            self.assertTrue(os.path.exists(output))
            result = pymupdf.open(output)
            self.assertEqual(result.page_count, 2)
            result.close()

    def test_pdf2imgs_alt(self):
        pdf2imgs(
            input_file=self.INPUT_PDF,
            output_file=r'../test_files/pdf/test_pdf2imgs_alt'
        )

    def test_add_img_water(self):
        add_img_water(
            input_file=self.INPUT_PDF,
            mark_file=self.INPUT_PDF,
            output_file='../test_files/pdf/test_add_img_water/add_img_res.pdf'
        )
