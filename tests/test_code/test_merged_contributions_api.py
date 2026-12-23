# -*- coding: UTF-8 -*-
"""合并自原 contributors 目录的方法：对外 API 封装回归测试。

这些实现已迁入 ``office/lib/``，并通过 ``office/api`` 暴露为正式 API。
本文件只验证 API 层能把参数正确转发给 ``office/lib`` 的实现。
"""

import importlib
import sys
import types
from unittest import mock

import pytest


# office.api.excel / office.api.file 在模块顶层导入 poexcel / pofile，
# 未安装时用轻量 stub 顶替，避免测试依赖重型包。
for _name in ("poexcel", "pofile"):
    if _name not in sys.modules:
        _stub = types.ModuleType(_name)
        _stub.__getattr__ = lambda attr, _n=_name: mock.MagicMock(name=f"{_n}.{attr}")
        sys.modules[_name] = _stub

from office.api import excel as excel_api  # noqa: E402
from office.api import file as file_api  # noqa: E402
from office.api import word as word_api  # noqa: E402


_SENTINEL = object()

# (API 函数, 实现模块路径, 调用参数, 期望转发到实现的关键字参数)
_CASES = [
    (excel_api.excel2csv, "office.lib.excel.excel2csv",
     {"excel_path": "a.xlsx"},
     {"excel_path": "a.xlsx", "encoding": "utf-8-sig", "delimiter": ","}),
    (excel_api.excel2json, "office.lib.excel.excel2json",
     {"excel_path": "a.xlsx"},
     {"excel_path": "a.xlsx", "orient": "records", "indent": 2, "ensure_ascii": False}),
    (excel_api.excel_column_stats, "office.lib.excel.excel_column_stats",
     {"excel_path": "a.xlsx"},
     {"excel_path": "a.xlsx", "top_n": 5}),
    (excel_api.excel_dedupe, "office.lib.excel.excel_dedupe",
     {"excel_path": "a.xlsx"},
     {"excel_path": "a.xlsx", "keep": "first", "case_sensitive": True}),
    (excel_api.excel_diff, "office.lib.excel.excel_diff",
     {"before_path": "a.xlsx", "after_path": "b.xlsx"},
     {"before_path": "a.xlsx", "after_path": "b.xlsx", "ignore_case": False}),
    (excel_api.excel_filter, "office.lib.excel.excel_filter",
     {"excel_path": "a.xlsx", "conditions": [["列", "==", 1]]},
     {"excel_path": "a.xlsx", "match_all": True, "preview_limit": 10}),
    (excel_api.excel_find_replace, "office.lib.excel.excel_find_replace",
     {"excel_path": "a.xlsx", "find": "旧"},
     {"excel_path": "a.xlsx", "find": "旧", "replace": "", "case_sensitive": True}),
    (excel_api.excel_sort, "office.lib.excel.excel_sort",
     {"excel_path": "a.xlsx", "sort_columns": ["列"]},
     {"excel_path": "a.xlsx", "sort_columns": ["列"], "ascending": True}),
    (excel_api.excel2word, "office.lib.excel.excel2word",
     {"excel_path": "a.xlsx"},
     {"excel_path": "a.xlsx", "output_path": "./", "header": True, "table_style": "Table Grid"}),
    (file_api.batch_rename_by_excel, "office.lib.file.batch_rename_by_excel",
     {"excel_path": "map.xlsx", "folder_path": "files"},
     {"excel_path": "map.xlsx", "folder_path": "files",
      "old_name_column": "原文件名", "new_name_column": "新文件名", "dry_run": False}),
    (word_api.docx_replace, "office.lib.word.docx_replace",
     {"input_file": "a.docx", "old_text": "旧", "new_text": "新"},
     {"input_file": "a.docx", "old_text": "旧", "new_text": "新",
      "include_headers": True, "include_footers": True}),
    (word_api.docx_batch_replace, "office.lib.word.docx_replace",
     {"input_path": "docs", "old_text": "旧"},
     {"input_path": "docs", "old_text": "旧", "recursive": True,
      "include_headers": True, "include_footers": True}),
    (word_api.word2excel, "office.lib.word.word2excel",
     {"input_path": "forms"},
     {"input_path": "forms", "output_path": "./", "mode": None,
      "header": True, "include_source": True, "recursive": True}),
]


@pytest.mark.parametrize(
    "api_func, module_path, call_kwargs, expected_kwargs",
    _CASES,
    ids=[case[0].__name__ for case in _CASES],
)
def test_api_wrapper_forwards_to_lib(monkeypatch, api_func, module_path,
                                     call_kwargs, expected_kwargs):
    module = importlib.import_module(module_path)
    captured = {}

    def fake_impl(**kwargs):
        captured.update(kwargs)
        return _SENTINEL

    monkeypatch.setattr(module, api_func.__name__, fake_impl)
    assert api_func(**call_kwargs) is _SENTINEL
    for key, value in expected_kwargs.items():
        assert captured[key] == value
