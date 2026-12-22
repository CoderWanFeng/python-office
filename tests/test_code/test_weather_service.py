
# -*- coding: UTF-8 -*-
"""``office/lib/tools/weather_service.py`` 的单元测试。

全部通过 mock ``requests.get`` 完成，不发真实网络请求。
"""

import sys
import types
from unittest import mock

try:  # 环境没装 requests 时用 stub，保证测试仍可运行
    import requests  # noqa: F401
except ImportError:
    sys.modules["requests"] = types.ModuleType("requests")

from office.lib.tools import weather_service  # noqa: E402


PAGE_OK = (
    '<html><body>'
    '<input type="hidden" id="hidden_title" value="重庆 晴 25℃" />'
    '<input type="hidden" id="fc_24h_internal_update_time" value="2026-12-22 18:00"/>'
    '</body></html>'
)
PAGE_MISSING = '<html><body>页面结构已变化，没有目标 input</body></html>'
PAGE_ONLY_WEATHER = '<input type="hidden" id="hidden_title" value="重庆 晴 25℃" />'

URL = "https://example.com/weather"
HEADERS = {"User-Agent": "python-office-test", "Referer": "https://example.com"}


def _response(content):
    response = mock.Mock()
    response.content = content.encode("utf-8")
    return response


def test_headers_are_passed_as_keyword_not_params():
    """请求头必须走 headers=，不能落到 requests.get 的第二个位置参数 params 上。"""
    with mock.patch.object(weather_service.requests, "get",
                           return_value=_response(PAGE_OK)) as get, \
            mock.patch("builtins.input", return_value="N"):
        weather_service.weather_spider(URL, HEADERS)
    get.assert_called_once_with(URL, headers=HEADERS)
    args, kwargs = get.call_args
    assert len(args) == 1
    assert "params" not in kwargs


def test_normal_page_prints_weather_and_update_time(capsys):
    with mock.patch.object(weather_service.requests, "get",
                           return_value=_response(PAGE_OK)), \
            mock.patch("builtins.input", return_value="N"):
        weather_service.weather_spider(URL, HEADERS)
    out = capsys.readouterr().out
    assert "重庆 晴 25℃" in out
    assert "2026-12-22 18:00" in out


def test_missing_inputs_returns_none_with_message(capsys):
    """页面找不到目标 input 时不再抛 IndexError，而是给出明确提示并返回 None。"""
    with mock.patch.object(weather_service.requests, "get",
                           return_value=_response(PAGE_MISSING)), \
            mock.patch("builtins.input", return_value="N") as ask:
        result = weather_service.weather_spider(URL, HEADERS)
    assert result is None
    assert not ask.called  # 没有数据时不应再追问
    assert "未找到天气数据" in capsys.readouterr().out


def test_partial_inputs_returns_none_with_message(capsys):
    """只有天气、没有更新时间时同样判空，不抛 IndexError。"""
    with mock.patch.object(weather_service.requests, "get",
                           return_value=_response(PAGE_ONLY_WEATHER)), \
            mock.patch("builtins.input", return_value="N") as ask:
        result = weather_service.weather_spider(URL, HEADERS)
    assert result is None
    assert not ask.called
    assert "未找到天气数据" in capsys.readouterr().out
