"""pytest 配置：统一测试工作目录。

tests/test_code 下的测试用例按约定使用相对 tests/test_code 的路径
（如 ``../test_files/...``）。这里用 autouse fixture 固定 CWD，
避免从仓库根目录或 tests 目录运行 pytest 时路径解析不一致。
"""
import os

import pytest

_TEST_CODE_DIR = os.path.dirname(os.path.abspath(__file__))


@pytest.fixture(autouse=True)
def _use_test_code_cwd(monkeypatch):
    monkeypatch.chdir(_TEST_CODE_DIR)
