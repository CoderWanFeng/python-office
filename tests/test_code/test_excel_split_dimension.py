"""Tests for xlsx splitting when worksheet dimension metadata is inaccurate."""

import importlib.util
from pathlib import Path
import re
import tempfile
import unittest
import zipfile

import openpyxl


def load_split_excel_module():
    module_path = Path(__file__).resolve().parents[2] / "office" / "lib" / "excel" / "SplitExcel.py"
    spec = importlib.util.spec_from_file_location("split_excel_dimension_under_test", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rewrite_sheet_dimension(src, dst, new_tag):
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                xml = data.decode("utf-8")
                if new_tag is None:
                    xml = re.sub(r"<dimension[^>]*/>", "", xml)
                else:
                    xml = re.sub(r"<dimension[^>]*/>", new_tag, xml)
                data = xml.encode("utf-8")
            zout.writestr(item, data)


class TestSplitExcelDimension(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.split_excel = load_split_excel_module()

    def _make_xlsx(self, folder):
        path = str(Path(folder) / "orders.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["编号", "部门"])
        ws.append([101, "华东"])
        ws.append([102, "华南"])
        ws.append([103, "华东"])
        wb.save(path)
        wb.close()
        return path

    def _read_groups(self, result):
        self.assertTrue(result.startswith("数据保存在新文件中"), result)
        output_path = result.split("文件名：", 1)[1]
        wb = openpyxl.load_workbook(output_path, data_only=True)
        try:
            return {
                name: [list(r) for r in wb[name].iter_rows(values_only=True)]
                for name in wb.sheetnames
            }
        finally:
            wb.close()

    def test_split_by_second_column_keeps_all_columns_with_small_dimension(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = self._make_xlsx(tmp)
            broken = str(Path(tmp) / "small_dim.xlsx")
            rewrite_sheet_dimension(src, broken, '<dimension ref="A1"/>')

            groups = self._read_groups(self.split_excel.process_xlsx(broken, 2))

        self.assertEqual(set(groups), {"部门", "华东", "华南"})
        self.assertEqual(groups["部门"], [["编号", "部门"]])
        self.assertEqual(groups["华东"], [[101, "华东"], [103, "华东"]])
        self.assertEqual(groups["华南"], [[102, "华南"]])

    def test_split_by_second_column_works_without_dimension_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = self._make_xlsx(tmp)
            broken = str(Path(tmp) / "no_dim.xlsx")
            rewrite_sheet_dimension(src, broken, None)

            groups = self._read_groups(self.split_excel.process_xlsx(broken, 2))

        self.assertEqual(set(groups), {"部门", "华东", "华南"})
        self.assertEqual(groups["部门"], [["编号", "部门"]])
        self.assertEqual(groups["华东"], [[101, "华东"], [103, "华东"]])
        self.assertEqual(groups["华南"], [[102, "华南"]])

    def test_out_of_range_column_still_reports_actual_max_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = self._make_xlsx(tmp)
            result = self.split_excel.process_xlsx(src, 5)

        self.assertEqual(result, "最大列数是2，取不到第5列（列号从1开始）")


if __name__ == "__main__":
    unittest.main()
