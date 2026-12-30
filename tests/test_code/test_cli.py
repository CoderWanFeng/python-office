# -*- coding: UTF-8 -*-
"""`po` 命令行（office/cli）的测试。

本文件自包含：在 import office 之前为全部 ``po*`` 依赖安装轻量 stub，
使测试无需真实安装 popdf/poexcel/wftools 等重型依赖即可运行。

运行::

    pytest tests/test_code/test_cli.py -v
"""

import argparse
import copy
import json
import runpy
import sys
import types
from unittest import mock

import pytest


# ---------------------------------------------------------------------------
# 1. 为 office 的直接依赖安装 stub（必须在 import office 之前）
# ---------------------------------------------------------------------------
def _install_stub(name):
    if name in sys.modules:
        return sys.modules[name]
    module = types.ModuleType(name)
    module.__path__ = []
    module.__getattr__ = lambda attr, _name=name: mock.MagicMock(name="%s.%s" % (_name, attr))
    sys.modules[name] = module
    return module


for _name in (
    "popdf", "poexcel", "poimage", "pofile", "wftools", "povideo", "poprogress",
    "poocr", "pocode", "pocode.api", "pocode.api.color", "poemail", "pospider",
    "pomarkdown", "poword", "poppt", "PyOfficeRobot", "search4file", "akshare",
    "moviepy",
):
    _install_stub(_name)

# stub 就位后才能导入被测代码（触发 office/__init__.py 的全量 api 导入）
from office.cli import commands, output  # noqa: E402
from office.cli.main import CliError, build_parser, dispatch, main  # noqa: E402


# ---------------------------------------------------------------------------
# 2. office 包懒加载回归（import office 不得拖入任何 po* 依赖）
# ---------------------------------------------------------------------------
import os  # noqa: E402
import subprocess  # noqa: E402


def test_office_import_is_lazy():
    code = (
        "import sys, office\n"
        "po = [m for m in sys.modules if m.split('.')[0] in "
        "('popdf','poexcel','poimage','pofile','wftools','pocode',"
        "'povideo','poocr','poemail','pospider')]\n"
        "assert not po, po\n"
        "try:\n"
        "    office.nope\n"
        "    raise SystemExit('no AttributeError for office.nope')\n"
        "except AttributeError:\n"
        "    pass\n"
    )
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))
    result = subprocess.run([sys.executable, "-c", code], cwd=repo_root,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


# ---------------------------------------------------------------------------
# 3. 注册表完整性
# ---------------------------------------------------------------------------
def test_registry_modules_point_to_public_api():
    for name, module in commands.MODULES.items():
        assert module["module"].startswith("office.api."), name
        assert module["commands"], "module %s has no commands" % name
        platforms = module.get("platforms")
        assert platforms is None or (
            isinstance(platforms, list) and platforms and
            all(isinstance(p, str) for p in platforms)), name


def test_registry_params_are_wellformed():
    for module_name, module in commands.MODULES.items():
        for command_name, command in module["commands"].items():
            seen = set()
            for param in command["params"]:
                assert set(param) <= {
                    "name", "positional", "flag", "type", "nargs",
                    "default", "choices", "required", "help", "metavar",
                }, (module_name, command_name, param)
                name = param["name"]
                assert name.isidentifier(), (module_name, command_name, name)
                assert name not in seen, "duplicate param %s" % name
                seen.add(name)
                if param.get("flag"):
                    assert not param.get("positional")
                    assert "default" not in param
                if "type" in param:
                    assert callable(param["type"]) or param["type"] == "bool", \
                        (module_name, command_name, name)


def test_registry_covers_core_modules():
    # 第一波 7 个跨平台核心模块 + 第二波逐步加入的 Windows-only 模块
    # word、ppt 依赖 poword/poppt（仅 Windows）；video 依赖 povideo/moviepy（跨平台）
    # web、ocr 跨平台；wechat 依赖 PyOfficeRobot（仅 Windows）
    assert set(commands.MODULES) == {
        "pdf", "excel", "tools", "image", "file", "markdown", "finance",
        "word", "ppt", "video", "web", "ocr", "wechat",
    }
    total = sum(len(m["commands"]) for m in commands.MODULES.values())
    assert total == 76  # 42 (first wave) + 5 (word) + 3 (ppt) + 10 (video)
    # + 12 (excel 9, word 2, file 1) + web/ocr/wechat + pdf 4 (split/encrypt/decrypt/del)


def test_registry_core_modules_are_cross_platform():
    # 第一波 7 个核心模块必须是跨平台的
    core = {"pdf", "excel", "tools", "image", "file", "markdown", "finance"}
    for name in core:
        assert commands.MODULES[name]["platforms"] is None, name


def test_registry_word_is_windows_only():
    word = commands.MODULES["word"]
    assert word["platforms"] == ["win32"]
    assert set(word["commands"]) == {
        "docx2pdf", "merge4docx", "doc2docx", "docx2doc", "docx4imgs",
        "docx_replace", "docx_batch_replace",
    }
    # 仅依赖 python-docx 的替换命令跨平台，显式覆盖模块级 win32 限制
    assert word["commands"]["docx_replace"]["platforms"] is None
    assert word["commands"]["docx_batch_replace"]["platforms"] is None


def test_registry_excel_covers_workbook_toolkit():
    excel = commands.MODULES["excel"]
    assert set(excel["commands"]) == {
        "fake2excel", "merge2excel", "sheet2excel", "merge2sheet",
        "find_excel_data", "split_excel_by_column", "excel2pdf",
        "excel2csv", "excel2json", "excel_column_stats", "excel_dedupe",
        "excel_diff", "excel_filter", "excel_find_replace", "excel_sort", "excel2word",
    }


def test_registry_file_covers_batch_rename():
    assert "batch_rename_by_excel" in commands.MODULES["file"]["commands"]


def test_registry_ppt_is_windows_only():
    ppt = commands.MODULES["ppt"]
    assert ppt["module"] == "office.api.ppt"
    assert ppt["platforms"] == ["win32"]
    assert set(ppt["commands"]) == {"ppt2pdf", "ppt2img", "merge4ppt"}


def test_registry_video_is_cross_platform():
    video = commands.MODULES["video"]
    assert video["platforms"] is None
    assert set(video["commands"]) == {
        "video2mp3", "audio2txt", "mark2video", "txt2mp3",
        "cut_video", "cut_audio", "crop_video",
        "concat_videos", "concat_audios", "add_audio_to_video",
    }


def test_registry_web_and_ocr_are_cross_platform():
    web = commands.MODULES["web"]
    assert web["module"] == "office.api.web"
    assert web["platforms"] is None
    assert set(web["commands"]) == {"url2ebook"}

    ocr = commands.MODULES["ocr"]
    assert ocr["module"] == "office.api.ocr"
    assert ocr["platforms"] is None
    assert set(ocr["commands"]) == {"VatInvoiceOCR2Excel"}


def test_registry_wechat_is_windows_only_and_skips_long_tasks():
    wechat = commands.MODULES["wechat"]
    assert wechat["platforms"] == ["win32"]
    # 常驻循环 / 手动确认 / 阻塞到预定时间的命令不予收录
    assert set(wechat["commands"]) == {"send_message", "send_file"}


# ---------------------------------------------------------------------------
# 4. 解析器：--help 冒烟 + 参数解析抽查
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("module_name", sorted(commands.MODULES))
@pytest.mark.parametrize("help_level", ["module", "command"])
def test_help_smoke(module_name, help_level, capsys):
    parser = build_parser()
    if help_level == "module":
        argv = [module_name, "--help"]
    else:
        command_name = sorted(commands.MODULES[module_name]["commands"])[0]
        argv = [module_name, command_name, "--help"]
    with pytest.raises(SystemExit) as excinfo:
        parser.parse_args(argv)
    assert excinfo.value.code == 0
    out = capsys.readouterr().out
    assert module_name in out


def test_parse_merge2pdf_positionals_and_default():
    args = build_parser().parse_args(
        ["pdf", "merge2pdf", "a.pdf", "b.pdf"])
    assert args.input_file_list == ["a.pdf", "b.pdf"]
    assert args.output_file == "merged.pdf"
    assert args.module == "pdf" and args.command == "merge2pdf"


def test_parse_split4pdf_types():
    args = build_parser().parse_args(
        ["pdf", "split4pdf", "x.pdf", "--from-page", "1", "--to-page", "3"])
    assert args.input_file == "x.pdf"
    assert args.from_page == 1 and args.to_page == 3


def test_parse_pdf2imgs_flag():
    off = build_parser().parse_args(["pdf", "pdf2imgs", "x.pdf"])
    on = build_parser().parse_args(["pdf", "pdf2imgs", "x.pdf", "--merge"])
    assert off.merge is False and on.merge is True


def test_parse_del4pdf_requires_page_nums():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["pdf", "del4pdf", "x.pdf"])
    args = build_parser().parse_args(
        ["pdf", "del4pdf", "x.pdf", "--page-nums", "0", "2"])
    assert args.page_nums == [0, 2]


def test_parse_fake2excel_defaults_and_options():
    default = build_parser().parse_args(["excel", "fake2excel"])
    assert default.columns == ["name"] and default.rows == 1
    assert default.language == "zh_CN"
    custom = build_parser().parse_args(
        ["excel", "fake2excel", "--columns", "name", "age", "--rows", "5",
         "--language", "english"])
    assert custom.columns == ["name", "age"] and custom.rows == 5
    assert custom.language == "english"


def test_parse_language_choices_rejected():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["excel", "fake2excel", "--language", "xx"])


def test_parse_excel2pdf_two_positionals():
    args = build_parser().parse_args(
        ["excel", "excel2pdf", "a.xlsx", "b.pdf", "--sheet-id", "2"])
    assert (args.excel_path, args.pdf_path, args.sheet_id) == ("a.xlsx", "b.pdf", 2)


def test_parse_excel_filter_conditions_json():
    args = build_parser().parse_args(
        ["excel", "excel_filter", "book.xlsx",
         "--conditions", '[{"column": "amount", "op": ">", "value": 100}]'])
    assert args.conditions == [{"column": "amount", "op": ">", "value": 100}]
    assert args.match_all is True and args.preview_limit == 10


def test_parse_excel_filter_rejects_bad_json():
    with pytest.raises(SystemExit):
        build_parser().parse_args(
            ["excel", "excel_filter", "book.xlsx", "--conditions", "{oops"])


def test_parse_tools_commands():
    args = build_parser().parse_args(["tools", "passwordtools", "--len", "12"])
    assert args.len == 12
    args = build_parser().parse_args(
        ["tools", "transtools", "english", "你好", "--from-lang", "zh"])
    assert (args.to_lang, args.content, args.from_lang) == ("english", "你好", "zh")


def test_parse_ppt2pdf_defaults():
    args = build_parser().parse_args(["ppt", "ppt2pdf", "demo.pptx"])
    assert args.path == "demo.pptx"
    assert args.output_path == "./"


def test_parse_ppt2img_merge_flag():
    off = build_parser().parse_args(["ppt", "ppt2img", "demo.pptx"])
    on = build_parser().parse_args(
        ["ppt", "ppt2img", "demo.pptx", "--output-path", "imgs", "--merge"])
    assert off.merge is False and off.output_path == "./"
    assert on.merge is True and on.output_path == "imgs"


def test_parse_merge4ppt_defaults():
    args = build_parser().parse_args(["ppt", "merge4ppt", "slides_dir"])
    assert args.input_path == "slides_dir"
    assert args.output_path == "./"
    assert args.output_name == "merge4ppt.pptx"


def test_parse_excel_export_defaults():
    csv = build_parser().parse_args(["excel", "excel2csv", "book.xlsx"])
    assert csv.excel_path == "book.xlsx"
    assert (csv.encoding, csv.delimiter) == ("utf-8-sig", ",")
    assert (csv.output_dir, csv.sheet_name) == (None, None)

    js = build_parser().parse_args(["excel", "excel2json", "book.xlsx"])
    assert (js.orient, js.indent, js.ensure_ascii) == ("records", 2, False)

    with pytest.raises(SystemExit):
        build_parser().parse_args(
            ["excel", "excel2json", "book.xlsx", "--orient", "x"])


def test_parse_excel_dedupe_and_sort_columns():
    args = build_parser().parse_args(
        ["excel", "excel_dedupe", "book.xlsx", "--key-columns", "姓名", "手机号"])
    assert args.key_columns == ["姓名", "手机号"]
    assert args.keep == "first" and args.case_sensitive is True

    args = build_parser().parse_args(
        ["excel", "excel_sort", "book.xlsx", "--sort-columns", "部门", "入职日期",
         "--ascending", "false"])
    assert args.sort_columns == ["部门", "入职日期"]
    assert args.ascending is False
    with pytest.raises(SystemExit):
        build_parser().parse_args(["excel", "excel_sort", "book.xlsx"])


def test_parse_word_replace_commands():
    single = build_parser().parse_args(
        ["word", "docx_replace", "a.docx", "旧", "新"])
    assert (single.input_file, single.old_text, single.new_text) == ("a.docx", "旧", "新")
    assert (single.include_headers, single.include_footers) == (True, True)

    batch = build_parser().parse_args(
        ["word", "docx_batch_replace", "docs", "旧", "新",
         "--output-dir", "out", "--recursive", "false"])
    assert (batch.input_path, batch.output_dir) == ("docs", "out")
    assert batch.recursive is False


def test_parse_file_batch_rename_by_excel():
    args = build_parser().parse_args(
        ["file", "batch_rename_by_excel", "names.xlsx", "photos"])
    assert (args.excel_path, args.folder_path) == ("names.xlsx", "photos")
    assert (args.old_name_column, args.new_name_column) == ("原文件名", "新文件名")
    assert args.dry_run is False
    assert build_parser().parse_args(
        ["file", "batch_rename_by_excel", "names.xlsx", "photos", "--dry-run"]
    ).dry_run is True


def test_parse_video_txt2mp3_defaults_and_bool():
    default = build_parser().parse_args(["video", "txt2mp3"])
    assert default.content == "程序员晚枫"
    assert default.file is None
    assert default.mp3 == "./程序员晚枫.mp3"
    assert default.speak is True
    custom = build_parser().parse_args(
        ["video", "txt2mp3", "--content", "你好", "--file", "a.txt",
         "--mp3", "a.mp3", "--speak", "false"])
    assert (custom.content, custom.file, custom.mp3) == ("你好", "a.txt", "a.mp3")
    assert custom.speak is False


def test_parse_video_edit_options():
    args = build_parser().parse_args(
        ["video", "cut_video", "a.mp4", "--start-time", "00:00:10",
         "--end-time", "30", "--output-path", "./out", "--output-name", "b.mp4"])
    assert args.video_path == "a.mp4"
    assert (args.start_time, args.end_time) == ("00:00:10", "30")
    assert (args.output_path, args.output_name) == ("./out", "b.mp4")

    args = build_parser().parse_args(
        ["video", "crop_video", "a.mp4", "--x2", "640", "--height", "480"])
    assert (args.x1, args.y1, args.x2, args.y2) == (0, 0, 640, None)
    assert (args.width, args.height) == (None, 480)


def test_parse_video_concat_and_audio2txt():
    args = build_parser().parse_args(
        ["video", "concat_videos", "a.mp4", "b.mp4", "--output-name", "out.mp4"])
    assert args.video_list == ["a.mp4", "b.mp4"]
    assert args.output_path == "./" and args.output_name == "out.mp4"

    with pytest.raises(SystemExit):
        build_parser().parse_args(["video", "audio2txt", "a.mp3"])
    args = build_parser().parse_args(
        ["video", "audio2txt", "a.mp3", "--appid", "id",
         "--secret-id", "sid", "--secret-key", "key"])
    assert (args.audio_path, args.appid, args.secret_id, args.secret_key) == (
        "a.mp3", "id", "sid", "key")


def test_parse_web_url2ebook():
    args = build_parser().parse_args(["web", "url2ebook", "https://example.com", "示例"])
    assert (args.url, args.tile) == ("https://example.com", "示例")
    with pytest.raises(SystemExit):
        build_parser().parse_args(["web", "url2ebook", "https://example.com"])


def test_parse_ocr_defaults_and_options():
    default = build_parser().parse_args(["ocr", "VatInvoiceOCR2Excel", "invoice.png"])
    assert default.input_path == "invoice.png"
    assert default.output_path == "./"
    assert default.output_excel == "VatInvoiceOCR2Excel.xlsx"
    assert (default.img_url, default.id, default.key) == (None, None, None)
    assert (default.file_name, default.trans) == (False, False)

    custom = build_parser().parse_args(
        ["ocr", "VatInvoiceOCR2Excel", "invoices",
         "--output-path", "./out", "--output-excel", "result.xlsx",
         "--id", "api-id", "--key", "api-key",
         "--file-name", "true", "--trans", "true"])
    assert (custom.output_path, custom.output_excel) == ("./out", "result.xlsx")
    assert (custom.id, custom.key) == ("api-id", "api-key")
    assert (custom.file_name, custom.trans) == (True, True)


def test_parse_wechat_commands():
    args = build_parser().parse_args(["wechat", "send_message", "张三", "你好"])
    assert (args.who, args.message) == ("张三", "你好")
    args = build_parser().parse_args(["wechat", "send_file", "张三", "report.pdf"])
    assert (args.who, args.file) == ("张三", "report.pdf")
    with pytest.raises(SystemExit):
        build_parser().parse_args(["wechat", "send_message", "张三"])


# ---------------------------------------------------------------------------
# 5. 分发：经 stub 依赖直达 office.api → po* 层
# ---------------------------------------------------------------------------
def _configure_wftools(**attrs):
    wftools = sys.modules["wftools"]
    for key, value in attrs.items():
        setattr(wftools, key, value)
    return wftools


def test_dispatch_url2ip_text_mode(capsys):
    _configure_wftools(url2ip=lambda url: "93.184.216.34")
    code = main(["tools", "url2ip", "example.com"])
    assert code == 0
    assert "93.184.216.34" in capsys.readouterr().out


def test_dispatch_url2ip_json_mode(capsys):
    _configure_wftools(url2ip=lambda url: "93.184.216.34")
    code = main(["--json", "tools", "url2ip", "example.com"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"ok": True, "result": "93.184.216.34"}


def test_dispatch_json_mode_keeps_stdout_clean_when_library_prints(capsys):
    def noisy_url2ip(url):
        print("progress: 50%")  # 模拟库内部的进度输出
        return "1.1.1.1"

    _configure_wftools(url2ip=noisy_url2ip)
    code = main(["--json", "tools", "url2ip", "example.com"])
    captured = capsys.readouterr()
    assert code == 0
    assert json.loads(captured.out) == {"ok": True, "result": "1.1.1.1"}
    assert "progress" in captured.err  # 库的输出被重定向到 stderr


def test_dispatch_merge2pdf_delegates_to_popdf(capsys):
    popdf = sys.modules["popdf"]
    popdf.merge2pdf = mock.MagicMock(return_value=None)
    code = main(["pdf", "merge2pdf", "a.pdf", "b.pdf"])
    assert code == 0
    popdf.merge2pdf.assert_called_once_with(
        input_file_list=["a.pdf", "b.pdf"], output_file="merged.pdf")
    assert capsys.readouterr().out == ""  # 返回 None 时文本模式不输出


def test_dispatch_ppt2img_delegates_to_poppt(monkeypatch, capsys):
    monkeypatch.setattr(sys, "platform", "win32")
    poppt = sys.modules["poppt"]
    poppt.ppt2img = mock.MagicMock(return_value=None)
    code = main(["ppt", "ppt2img", "demo.pptx", "--output-path", "imgs", "--merge"])
    assert code == 0
    poppt.ppt2img.assert_called_once_with(
        input_path="demo.pptx", output_path="imgs", merge=True)
    assert capsys.readouterr().out == ""


def test_dispatch_ppt_platform_guard(monkeypatch, capsys):
    monkeypatch.setattr(sys, "platform", "linux")
    code = main(["ppt", "ppt2pdf", "demo.pptx"])
    assert code == 1
    assert "only available on: win32" in capsys.readouterr().err


def test_dispatch_video2mp3_delegates_to_povideo(capsys):
    povideo = sys.modules["povideo"]
    povideo.video2mp3 = mock.MagicMock(return_value=None)
    code = main(["video", "video2mp3", "a.mp4", "--mp3-name", "a.mp3",
                 "--output-path", "./out"])
    assert code == 0
    povideo.video2mp3.assert_called_once_with(
        path="a.mp4", mp3_name="a.mp3", output_path="./out")
    assert capsys.readouterr().out == ""


def test_dispatch_cut_video_delegates_to_moviepy(tmp_path, capsys):
    moviepy = sys.modules["moviepy"]
    moviepy.VideoFileClip = mock.MagicMock()
    code = main(["video", "cut_video", "a.mp4", "--start-time", "10",
                 "--end-time", "20", "--output-path", str(tmp_path)])
    assert code == 0
    clip = moviepy.VideoFileClip.return_value
    moviepy.VideoFileClip.assert_called_once_with("a.mp4")
    clip.subclipped.assert_called_once_with(10.0, 20.0)
    clip.close.assert_called_once()
    assert capsys.readouterr().out == ""


def test_dispatch_url2ebook_delegates_to_pospider(capsys):
    calls = []

    def fake_url2ebook(url, tile):
        calls.append((url, tile))

    with mock.patch("office.api.web.url2ebook", new=fake_url2ebook):
        code = main(["web", "url2ebook", "https://example.com", "示例"])
    assert code == 0
    assert calls == [("https://example.com", "示例")]
    assert capsys.readouterr().out == ""


def test_dispatch_vat_invoice_ocr_delegates_to_poocr(capsys):
    calls = []

    def fake_recognize(input_path, output_path="./",
                       output_excel="VatInvoiceOCR2Excel.xlsx",
                       img_url=None, id=None, key=None,
                       file_name=False, trans=False):
        calls.append(dict(input_path=input_path, output_path=output_path,
                          output_excel=output_excel, img_url=img_url, id=id,
                          key=key, file_name=file_name, trans=trans))

    with mock.patch("office.api.ocr.VatInvoiceOCR2Excel", new=fake_recognize):
        code = main(["ocr", "VatInvoiceOCR2Excel", "invoice.png",
                     "--output-excel", "result.xlsx", "--file-name", "true"])
    assert code == 0
    assert calls == [dict(input_path="invoice.png", output_path="./",
                          output_excel="result.xlsx", img_url=None, id=None,
                          key=None, file_name=True, trans=False)]
    assert capsys.readouterr().out == ""


def test_dispatch_wechat_send_message_delegates(monkeypatch, capsys):
    calls = []

    def fake_send_message(who, message):
        calls.append((who, message))

    monkeypatch.setattr(sys, "platform", "win32")
    with mock.patch("office.api.wechat.send_message", new=fake_send_message):
        code = main(["wechat", "send_message", "张三", "你好"])
    assert code == 0
    assert calls == [("张三", "你好")]
    assert capsys.readouterr().out == ""


def test_dispatch_wechat_platform_guard(monkeypatch, capsys):
    monkeypatch.setattr(sys, "platform", "linux")
    code = main(["wechat", "send_message", "张三", "你好"])
    assert code == 1
    assert "only available on: win32" in capsys.readouterr().err


def test_dispatch_runtime_error_text_mode(capsys):
    _configure_wftools(url2ip=mock.MagicMock(side_effect=ValueError("boom")))
    code = main(["tools", "url2ip", "example.com"])
    assert code == 1
    captured = capsys.readouterr()
    assert "ValueError" in captured.err and "boom" in captured.err
    assert captured.out == ""


def test_dispatch_runtime_error_json_mode(capsys):
    _configure_wftools(url2ip=mock.MagicMock(side_effect=ValueError("boom")))
    code = main(["--json", "tools", "url2ip", "example.com"])
    assert code == 1
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"ok": False, "error": "ValueError: boom"}
    assert captured.err == ""


# ---------------------------------------------------------------------------
# 5. 平台守卫
# ---------------------------------------------------------------------------
def test_dispatch_blocks_windows_only_module_on_other_platforms(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    args = build_parser().parse_args(["word", "docx2pdf", "a.docx"])
    with pytest.raises(CliError, match="only available on: win32"):
        dispatch("word", "docx2pdf", args, commands.MODULES)


def test_dispatch_command_platform_override_can_restrict(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    registry = {
        "word": {
            "module": "office.api.word",
            "platforms": ["win32"],
            "commands": {"docx_replace": {"platforms": ["darwin"]}},
        }
    }
    with pytest.raises(
        CliError,
        match="command 'word.docx_replace' is only available on: darwin",
    ):
        dispatch("word", "docx_replace", argparse.Namespace(), registry)


# ---------------------------------------------------------------------------
# 6. 输出层
# ---------------------------------------------------------------------------
def test_jsonable_handles_common_types():
    from pathlib import Path

    value = output._jsonable({"path": Path("/tmp/a"), "items": (1, "x"),
                              "flag": True, "none": None, "obj": object()})
    assert value["path"] == str(Path("/tmp/a"))
    assert value["items"] == [1, "x"]
    assert value["flag"] is True and value["none"] is None
    assert isinstance(value["obj"], str)


def test_emit_result_text_mode_silent_on_none(capsys):
    output.emit_result(None, as_json=False)
    assert capsys.readouterr().out == ""
    output.emit_result("hello", as_json=False)
    assert capsys.readouterr().out == "hello\n"


def test_emit_result_json_mode_always_one_line(capsys):
    output.emit_result(None, as_json=True)
    assert json.loads(capsys.readouterr().out) == {"ok": True, "result": None}
    output.emit_result("你好", as_json=True)
    assert json.loads(capsys.readouterr().out) == {"ok": True, "result": "你好"}


def test_emit_error_returns_nonzero(capsys):
    assert output.emit_error("bad thing", as_json=False) == 1
    assert "po: error: bad thing" in capsys.readouterr().err


def test_dispatch_finance_t0_json_result_is_number(capsys):
    code = main(["--json", "finance", "t0", "11.99", "12.26", "700"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert isinstance(payload["result"], float)
    assert payload["result"] == pytest.approx(170.418)


def test_dispatch_decode_qrcode_prints_result_once(capsys):
    with mock.patch("office.lib.image.qrcode_service.decode_qrcode",
                    return_value="decoded-text"):
        code = main(["image", "decode_qrcode", "qr.png"])
    assert code == 0
    assert capsys.readouterr().out == "decoded-text\n"


def test_dispatch_excel_sort_delegates(capsys):
    calls = []

    def fake_sort(excel_path, sort_columns, ascending=True, sheet_name=None,
                  output_path=None, preview_limit=10):
        calls.append((excel_path, sort_columns, ascending))

    with mock.patch("office.api.excel.excel_sort", new=fake_sort):
        code = main(["excel", "excel_sort", "book.xlsx",
                     "--sort-columns", "部门", "入职日期", "--ascending", "false"])
    assert code == 0
    assert calls == [("book.xlsx", ["部门", "入职日期"], False)]
    assert capsys.readouterr().out == ""


def test_dispatch_excel_filter_delegates(capsys):
    calls = []

    def fake_filter(excel_path, conditions, sheet_name=None, match_all=True,
                    output_path=None, preview_limit=10):
        calls.append((excel_path, conditions, match_all))

    with mock.patch("office.api.excel.excel_filter", new=fake_filter):
        code = main(["excel", "excel_filter", "book.xlsx",
                     "--conditions", '[{"column": "amount", "op": ">", "value": 100}]',
                     "--match-all", "false"])
    assert code == 0
    assert calls == [("book.xlsx", [{"column": "amount", "op": ">", "value": 100}], False)]


def test_dispatch_excel_column_stats_prints_json_in_text_mode(capsys):
    stats = {"sheet": "Sheet1", "row_count": 2, "fill_rate": 1.0}

    def fake_stats(excel_path, sheet_name=None, top_n=5):
        return stats

    with mock.patch("office.api.excel.excel_column_stats", new=fake_stats):
        code = main(["excel", "excel_column_stats", "book.xlsx", "--top-n", "3"])
    assert code == 0
    assert json.loads(capsys.readouterr().out) == stats


def test_dispatch_docx_replace_cross_platform(monkeypatch, capsys):
    calls = []

    def fake_replace(input_file, old_text, new_text=None, output_file=None,
                     include_headers=True, include_footers=True):
        calls.append((input_file, old_text, new_text, output_file))

    monkeypatch.setattr(sys, "platform", "linux")
    with mock.patch("office.api.word.docx_replace", new=fake_replace):
        code = main(["word", "docx_replace", "a.docx", "旧", "新",
                     "--output-file", "b.docx"])
    assert code == 0
    assert calls == [("a.docx", "旧", "新", "b.docx")]
    assert capsys.readouterr().out == ""


def test_dispatch_docx_batch_replace_delegates(monkeypatch, capsys):
    calls = []

    def fake_batch(input_path, old_text, new_text=None, output_dir=None,
                   recursive=True, include_headers=True, include_footers=True):
        calls.append((input_path, old_text, new_text, recursive))

    monkeypatch.setattr(sys, "platform", "linux")
    with mock.patch("office.api.word.docx_batch_replace", new=fake_batch):
        code = main(["word", "docx_batch_replace", "docs", "旧", "新",
                     "--recursive", "false"])
    assert code == 0
    assert calls == [("docs", "旧", "新", False)]
    assert capsys.readouterr().out == ""


def test_dispatch_batch_rename_by_excel_delegates(capsys):
    calls = []

    def fake_rename(excel_path, folder_path, old_name_column="原文件名",
                    new_name_column="新文件名", sheet_name=None, dry_run=False):
        calls.append((excel_path, folder_path, dry_run))

    with mock.patch("office.api.file.batch_rename_by_excel", new=fake_rename):
        code = main(["file", "batch_rename_by_excel", "names.xlsx", "photos",
                     "--dry-run"])
    assert code == 0
    assert calls == [("names.xlsx", "photos", True)]
    assert capsys.readouterr().out == ""


def test_emit_result_renders_mapping_and_list_as_json(capsys):
    output.emit_result({"ok": 1, "items": [1, 2]}, as_json=False)
    assert json.loads(capsys.readouterr().out) == {"ok": 1, "items": [1, 2]}
    output.emit_result(["a", "b"], as_json=False)
    assert json.loads(capsys.readouterr().out) == ["a", "b"]


def test_emit_error_text_mode_writes_only_stderr(capsys):
    assert output.emit_error("bad thing", as_json=False) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "po: error: bad thing" in captured.err


def test_emit_error_json_mode_writes_one_line_to_stdout(capsys):
    assert output.emit_error("bad thing", as_json=True) == 1
    captured = capsys.readouterr()
    assert captured.err == ""
    lines = captured.out.splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0]) == {"ok": False, "error": "bad thing"}


def test_emit_error_explicit_stream_is_respected(capsys):
    import io

    stream = io.StringIO()
    assert output.emit_error("bad thing", as_json=True, stream=stream) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert json.loads(stream.getvalue()) == {"ok": False, "error": "bad thing"}


def test_parse_json_flag_before_subcommand():
    args = build_parser().parse_args(
        ["--json", "pdf", "merge2pdf", "a.pdf", "b.pdf"])
    assert args.json is True
    assert args.input_file_list == ["a.pdf", "b.pdf"]


def test_parse_json_flag_after_subcommand():
    args = build_parser().parse_args(
        ["pdf", "merge2pdf", "a.pdf", "b.pdf", "--json"])
    assert args.json is True
    assert args.input_file_list == ["a.pdf", "b.pdf"]


def test_parse_json_flag_between_subcommand_and_args():
    args = build_parser().parse_args(
        ["pdf", "merge2pdf", "--json", "a.pdf", "b.pdf"])
    assert args.json is True
    assert args.input_file_list == ["a.pdf", "b.pdf"]


def test_parse_json_flag_defaults_to_false():
    args = build_parser().parse_args(
        ["pdf", "merge2pdf", "a.pdf", "b.pdf"])
    assert args.json is False


def test_dispatch_json_flag_at_end(capsys):
    _configure_wftools(url2ip=lambda url: "93.184.216.34")
    code = main(["tools", "url2ip", "example.com", "--json"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"ok": True, "result": "93.184.216.34"}
