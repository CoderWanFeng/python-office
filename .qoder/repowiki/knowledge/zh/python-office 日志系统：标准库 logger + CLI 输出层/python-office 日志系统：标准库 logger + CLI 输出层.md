---
kind: logging_system
name: python-office 日志系统：标准库 logger + CLI 输出层
category: logging_system
scope:
    - '**'
source_files:
    - office/lib/utils/except_utils.py
    - office/cli/output.py
    - office/cli/main.py
    - office/lib/conf/CONST.py
---

## 1. 采用的方案

仓库未引入第三方日志框架（无 `loguru`、`structlog` 等依赖；唯一一处 `from loguru import logger` 出现在测试文件 `tests/test_code/test_ocr.py`，并非生产代码）。整体日志策略由两部分组成：

- **Python 标准库 `logging`**：在 `office/lib/utils/except_utils.py` 中通过 `logging.getLogger('office')` 取得命名 logger，用于记录异常堆栈。
- **CLI 输出层 `office/cli/output.py`**：以 `print` 直接写入 stdout/stderr，区分文本模式与 `--json` 机器可读模式，承担命令行场景下的“日志/结果”输出职责。

此外，大量示例脚本（`examples/**`）和 GUI 工具使用裸 `print()` 做用户提示，不属于结构化日志范畴。

## 2. 关键文件

- `office/lib/utils/except_utils.py` — 定义 `logger = logging.getLogger('office')`，并提供 `except_dec` 装饰器统一捕获异常、调用 `logger.exception(...)` 记录堆栈，同时向终端打印面向零基础用户的友好提示。
- `office/cli/output.py` — CLI 输出层，提供 `emit_result` / `emit_error`，按 `as_json` 选择 stdout JSON 或 stderr 文本通道。
- `office/lib/conf/CONST.py` — 提供 `SPLIT_LINE` 常量，被异常装饰器用于分隔输出。
- `office/cli/main.py` — 文档注释指出 main 层会把库内部的 `print` / 进度条重定向到 stderr，保证 `--json` 模式下 stdout 仅含一行 JSON。

## 3. 架构与约定

### 3.1 Logger 命名

全仓库目前只看到一个具名 logger `'office'`（`logging.getLogger('office')`），未观察到按子模块拆分 logger 的层级结构。该 logger 没有显式配置 handler/formatter，因此实际输出格式取决于宿主程序对 root logger 的配置——库本身不强制安装 handler。

### 3.2 异常处理路径

`except_dec(msg, raise_exc=True)` 是核心约定：

1. 用 `logger.exception('python-office 函数 %s 执行异常：%s', func.__name__, e)` 把完整堆栈交给标准库 logger；
2. 同时 `print` 一段带时间戳、函数名、自定义 msg 的中文友好提示，并附带社群链接；
3. 默认 `raise_exc=True` 重新抛出原异常，调用方可区分“正常返回 None”与“内部出错”；传 `raise_exc=False` 可沿用旧行为吞掉异常。

这一约定意味着：**业务函数若希望异常进入日志，应通过 `@except_dec` 装饰**，而不是各自手写 try/except + print。

### 3.3 CLI 输出约定

`office/cli/output.py` 的 docstring 明确了两条规则：

- 文本模式下只有 api 函数返回值非 None 才打印；
- `--json` 模式下 stdout 只输出一行 JSON，库内部的 `print` / 进度条由 main 层重定向到 stderr，保证 stdout 可被脚本和 agent 直接解析。

错误输出遵循同一双通道约定：`emit_error` 在 `as_json=True` 时把 `{"ok": false, "error": ...}` 写到 stdout，否则写 stderr 并以 `po: error: <msg>` 前缀输出，返回退出码 1。

### 3.4 示例与 GUI 中的输出

`examples/**` 与 `gui/pdf2word/**` 普遍使用 `print()` 做演示性输出（如 `发送邮件.py` 中的 emoji 状态行），这些属于演示脚本而非库代码，不参与上述 logger 体系。

## 4. 观察到的约束

- 库代码中未发现 `logging.basicConfig`、`addHandler`、`setLevel` 等全局配置调用，说明 python-office 作为库不主动接管 root logger 配置，由集成方决定日志去向。
- 除 `except_utils.py` 外，未在 `office/` 包内发现其他 `logging.getLogger` 调用点，因此当前 logger 体系覆盖面较窄，主要服务于异常装饰器。
- CLI 输出层刻意保持纯 `print`，未走 `logging`，目的是让 `--json` 模式的 stdout 严格只有一行 JSON，避免 logger 污染机器可读通道。