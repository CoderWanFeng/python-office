---
kind: error_handling
name: python-office 统一异常体系与 CLI 错误输出
category: error_handling
scope:
    - '**'
source_files:
    - office/exceptions.py
    - office/cli/main.py
    - office/cli/output.py
    - office/api/ppt.py
    - office/api/web.py
    - office/api/wechat.py
    - office/api/word.py
    - office/lib/image/qrcode_service.py
    - office/lib/pdf/add_watermark_service.py
    - office/lib/tools/pwd4wifi_service.py
    - office/lib/video/video_edit_service.py
    - tests/test_code/test_audit_remaining_fixes.py
---

## 1. 使用的系统/方法

仓库采用「自定义异常基类 + 可选依赖缺失专用异常」的轻量 Python 异常体系，配合 CLI 层的 `CliError` 与集中式输出层 `office.cli.output` 完成错误的捕获、格式化与进程退出码返回。没有使用第三方错误框架（如 pydantic-error、sentry），也没有全局中间件机制。

## 2. 关键文件与包

- `office/exceptions.py`：定义统一异常基类 `OfficeError` 与可选依赖缺失异常 `MissingDependencyError`。
- `office/cli/main.py`：定义 CLI 层可预期错误 `CliError`，并在 `main()` 中统一捕获 `CliError` / `KeyboardInterrupt` / 其他 `Exception`，调用 `output.emit_error` 输出并返回退出码。
- `office/cli/output.py`：提供 `emit_result` / `emit_error`，支持文本模式（stderr）与 `--json` 模式（stdout 单行 JSON）两种错误呈现方式。
- `office/api/*.py`（ppt/web/wechat/word 等）与 `office/lib/**/*.py`（qrcode_service/add_watermark_service/pwd4wifi_service/video_edit_service 等）：在导入可选依赖失败时抛出 `MissingDependencyError`。
- `tests/test_code/test_audit_remaining_fixes.py`：断言所有自定义异常均为 `OfficeError` 实例，是异常体系的测试约束。

## 3. 架构与约定

### 3.1 统一异常基类

`OfficeError(Exception)` 是所有 python-office 自定义异常的根；`MissingDependencyError(OfficeError, ModuleNotFoundError)` 同时继承 `OfficeError` 与 `ModuleNotFoundError`，使调用方既可用 `except OfficeError` 统一兜底，也可用原有的 `except ModuleNotFoundError` / `except ImportError` 精确捕获（见 `office/exceptions.py` 文档字符串说明）。

### 3.2 可选依赖缺失的统一表达

各 API 模块（`office/api/ppt.py`、`office/api/web.py`、`office/api/wechat.py`、`office/api/word.py`）与 lib 服务（`office/lib/image/qrcode_service.py`、`office/lib/pdf/add_watermark_service.py`、`office/lib/tools/pwd4wifi_service.py`、`office/lib/video/video_edit_service.py`）在 `try: import <optional_pkg>` 失败时 `raise MissingDependencyError(...)`，把底层 `ModuleNotFoundError` / `ImportError` 包装为统一的业务语义异常。

### 3.3 CLI 错误处理

`office/cli/main.py` 中的 `dispatch()` 对平台守卫（非允许平台）与命令不存在（`command not found`）抛出 `CliError`；`main()` 顶层 try/except 捕获三类情况：
- `CliError` → `output.emit_error(exc, as_json=args.json)`，返回 1
- `KeyboardInterrupt` → `output.emit_error("interrupted", ...)`，返回 130
- 其他 `Exception` → `output.emit_error("%s: %s" % (type(exc).__name__, exc), ...)`，返回 1

`office/cli/output.py` 的 `emit_error()` 在 `--json` 模式下向 stdout 输出 `{"ok": false, "error": ...}`，文本模式向 stderr 输出 `po: error: ...`，并恒返回 1 供 `main()` 作为退出码。

### 3.4 输出通道隔离

CLI 通过 `contextlib.redirect_stdout(sys.stderr)` 包裹 `import_module` 与 api 调用，确保库内部 print / 进度条不污染 `--json` 的 stdout，仅结果与错误走 `output.emit_*`。

## 4. 观察到的约定与约束

- **约定**：所有 python-office 自定义异常均继承 `OfficeError`，以便用户 `except OfficeError` 统一捕获（`office/exceptions.py` 文档字符串明确说明该设计意图）。
- **约定**：可选依赖缺失一律抛 `MissingDependencyError`，而非裸 `ImportError` / `ModuleNotFoundError`（由各 `api/*.py` 与 `lib/**/*_service.py` 的实现一致体现）。
- **约定**：CLI 的可预期错误（平台不符、命令缺失）抛 `CliError`，由 `main()` 统一转换为人类可读或 JSON 错误输出，避免 traceback 暴露给用户。
- **约束（测试强制）**：`tests/test_code/test_audit_remaining_fixes.py` 中 `assert isinstance(err, OfficeError)` 与 `pytest.raises(OfficeError)` 断言，要求新增自定义异常必须属于 `OfficeError` 体系，否则测试失败。
- **约束（CLI 行为）**：`main()` 中 `except Exception` 分支会把任意未捕获异常以 `"类型名: 消息"` 形式经 `emit_error` 输出并返回 1，因此 CLI 不会让原始 traceback 直接打印到终端（除非 `--json` 下仍走 stdout）。