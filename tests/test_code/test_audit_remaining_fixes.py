"""ISSUES_AUDIT.md 剩余遗留项修复的回归测试。"""
from PIL import Image
import pytest

from office.exceptions import MissingDependencyError, OfficeError
from office.lib.image.add_watermark_service import add_mark2file, set_opacity
from office.lib.tools import pwd4wifi_service
from office.lib.utils.except_utils import except_dec


class TestExceptions:
    def test_missing_dependency_error_inherits_both(self):
        err = MissingDependencyError("缺少依赖")
        assert isinstance(err, OfficeError)
        assert isinstance(err, ModuleNotFoundError)
        assert isinstance(err, ImportError)

    def test_unified_except_catches_missing_dependency(self):
        with pytest.raises(OfficeError):
            raise MissingDependencyError("缺少依赖")


class TestExceptDec:
    def test_reraises_by_default(self):
        @except_dec("测试异常")
        def boom():
            raise ValueError("boom")

        with pytest.raises(ValueError, match="boom"):
            boom()

    def test_can_swallow_when_disabled(self):
        @except_dec("测试异常", raise_exc=False)
        def boom():
            raise ValueError("boom")

        assert boom() is None

    def test_returns_normally(self):
        @except_dec()
        def ok():
            return 42

        assert ok() == 42


class TestImageWatermark:
    def test_set_opacity_accepts_rgb_image(self):
        rgb = Image.new("RGB", (10, 10), (255, 0, 0))
        result = set_opacity(rgb, 0.5)
        assert result.mode == "RGBA"

    def test_add_mark2file_returns_false_when_missing_input(self, tmp_path):
        result = add_mark2file(
            str(tmp_path / "not_exist.jpg"), "水印", out=str(tmp_path / "out")
        )
        assert result is False


class _FakeInterface:
    """按顺序返回预设状态、用完后保持最后一个状态的假网卡。"""

    def __init__(self, states):
        self._states = iter(states)
        self._last = states[-1]

    def status(self):
        try:
            self._last = next(self._states)
        except StopIteration:
            pass
        return self._last


class TestPwd4WifiHelpers:
    def test_get_first_interface_raises_without_interface(self):
        class _Wifi:
            def interfaces(self):
                return []

        with pytest.raises(RuntimeError, match="未检测到可用的无线网卡"):
            pwd4wifi_service._get_first_interface(_Wifi())

    def test_get_first_interface_returns_first(self):
        class _Wifi:
            def interfaces(self):
                return ["iface-0", "iface-1"]

        assert pwd4wifi_service._get_first_interface(_Wifi()) == "iface-0"

    def test_wait_until_disconnected_returns_when_disconnected(self, monkeypatch):
        monkeypatch.setattr(pwd4wifi_service.time, "sleep", lambda s: None)
        iface = _FakeInterface([4, 0, 0])
        assert pwd4wifi_service._wait_until_disconnected(iface, timeout=1, interval=0.01) is True

    def test_wait_until_disconnected_times_out(self, monkeypatch):
        monkeypatch.setattr(pwd4wifi_service.time, "sleep", lambda s: None)
        iface = _FakeInterface([4, 4, 4])
        assert pwd4wifi_service._wait_until_disconnected(iface, timeout=0.03, interval=0.01) is False
