# -*- coding: UTF-8 -*-
"""office/compatibility.py 首次运行横幅的回归测试。

锁定三件事：

1. 横幅只写 stderr——`po --json` 的 stdout 必须始终只有一行 JSON，
   这对 Linux/macOS 首次运行同样成立（横幅在 office 包导入期就已打印，
   cli/main.py 分发时的 redirect_stdout 管不到它）；
2. rich 渲染抛任何异常都不能把 `import office` 搞挂；
3. 横幅只显示一次。

运行::

    pytest tests/test_code/test_compatibility_warning.py -v
"""

import builtins
import io
import json
import os
import platform
import subprocess
import sys
import textwrap
from contextlib import ExitStack, contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import pytest

from office import compatibility


TITLE = "Python-Office 跨平台兼容性提示"


@contextmanager
def rich_unavailable():
    """让 `from rich.xxx import ...` 抛 ImportError（即使 rich 已被其他测试导入）。"""
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "rich" or name.startswith("rich."):
            raise ImportError("No module named %r" % name)
        return real_import(name, *args, **kwargs)

    with mock.patch.object(builtins, "__import__", new=fake_import):
        yield


@contextmanager
def first_run_on(system, home):
    """模拟指定系统 + 全新 HOME（无 first_run_mark）。"""
    with mock.patch.object(platform, "system", return_value=system), \
            mock.patch.object(platform, "release", return_value="test-kernel"), \
            mock.patch.object(Path, "home", return_value=Path(home)), \
            mock.patch.dict(os.environ, COLUMNS="80"):
        yield


def _capture_warning(checker):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        checker.display_warning()
    return out.getvalue(), err.getvalue()


@pytest.mark.parametrize("rich_state", ["available", "missing"])
def test_banner_goes_to_stderr_never_stdout(tmp_path, rich_state):
    with ExitStack() as stack:
        if rich_state == "missing":
            stack.enter_context(rich_unavailable())
        stack.enter_context(first_run_on("Linux", tmp_path))
        checker = compatibility.CrossPlatformCompatibility()
        assert checker.is_first_run is True
        out, err = _capture_warning(checker)

    assert out == "", "横幅不得写入 stdout，会破坏 `po --json` 的输出：%r" % out[:80]
    assert TITLE in err
    assert "Linux test-kernel" in err


def test_banner_survives_rich_render_failure(tmp_path):
    pytest.importorskip("rich")
    with ExitStack() as stack:
        stack.enter_context(first_run_on("Linux", tmp_path))
        stack.enter_context(mock.patch("rich.console.Console.__init__",
                                       side_effect=RuntimeError("broken terminal")))
        checker = compatibility.CrossPlatformCompatibility()
        out, err = _capture_warning(checker)  # 不得抛出：提示不能拖垮 import office

    assert out == ""
    assert TITLE in err  # 已退回纯文本输出


@pytest.mark.parametrize("error", [None, BrokenPipeError, ValueError])
def test_banner_skips_unusable_stderr(tmp_path, error):
    stderr = mock.Mock(write=mock.Mock(side_effect=error)) if error else None
    with first_run_on("Linux", tmp_path), rich_unavailable(), redirect_stderr(stderr):
        with redirect_stdout(io.StringIO()) as out:
            compatibility.check_compatibility()
    assert out.getvalue() == ""


def test_banner_shown_only_once(tmp_path):
    with first_run_on("Linux", tmp_path):
        first = compatibility.CrossPlatformCompatibility()
        second = compatibility.CrossPlatformCompatibility()
        assert first.is_first_run is True
        assert second.is_first_run is False
        out_first, err_first = _capture_warning(first)
        out_second, err_second = _capture_warning(second)

    assert TITLE in err_first and out_first == ""
    assert err_second == "" and out_second == ""


def test_banner_never_shown_on_windows(tmp_path):
    with first_run_on("Windows", tmp_path):
        checker = compatibility.CrossPlatformCompatibility()
        out, err = _capture_warning(checker)

    assert out == "" and err == ""


@pytest.mark.parametrize("stderr", ["normal", "broken", "closed_pipe"])
def test_po_json_stdout_is_single_json_line_on_linux_first_run(tmp_path, stderr):
    """端到端：Linux 首次运行 `po --json finance t0`，stdout 只能有一行 JSON。

    finance.t0 只依赖标准库，子进程无需 stub 任何 po* 依赖。
    """
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    code = textwrap.dedent(
        """
        import pathlib, platform, sys
        platform.system = lambda: "Linux"
        pathlib.Path.home = staticmethod(lambda: pathlib.Path(sys.argv[1]))
        if sys.argv[2] == "broken":
            import io
            class BrokenStream(io.StringIO):
                def write(self, text):
                    raise BrokenPipeError
            sys.stderr = BrokenStream()
        elif sys.argv[2] == "closed_pipe":
            import os
            reader, writer = os.pipe()
            os.close(reader)
            os.dup2(writer, sys.stderr.fileno())
            os.close(writer)
        from office.cli.main import main
        sys.exit(main(["--json", "finance", "t0", "10", "11", "100"]))
        """
    )
    result = subprocess.run([sys.executable, "-c", code, str(tmp_path), stderr], cwd=repo_root,
                            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr
    assert len(result.stdout.splitlines()) == 1, "stdout 被污染：%r" % result.stdout[:120]
    payload = json.loads(result.stdout)
    assert payload["ok"] is True and abs(float(payload["result"]) - 88.9) < 0.01
    assert TITLE not in result.stdout
