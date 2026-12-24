---
kind: configuration_system
name: 配置系统：无统一框架，以硬编码常量与 GUI 子项目独立 QFluentWidgets 配置为主
category: configuration_system
scope:
    - '**'
source_files:
    - office/lib/conf/CONST.py
    - office/api/tools.py
    - office/lib/decorator_utils/instruction_url.py
    - office/lib/utils/except_utils.py
    - gui/qtpy/version2/gallery/app/common/config.py
    - gui/qtpy/version2/gallery/app/config/config.json
    - gui/qtpy/version2/gallery/demo.py
    - gui/qtpy/version3/main.py
    - settings.py
---

## 总体结论

本仓库**没有为 python-office 核心库建立统一的运行时配置系统**。`office/` 包内部不存在 `config.yaml`、`.env`、`pyproject.toml` 等集中式配置文件，也没有 dotenv / pydantic-settings / dynaconf 之类的加载器。配置以两种形态散落存在：

1. **库内硬编码常量**（`office/lib/conf/CONST.py`）——仅暴露一个 `SPLIT_LINE = '='*30` 字符串常量，被 `office/api/tools.py`、`office/lib/decorator_utils/instruction_url.py`、`office/lib/utils/except_utils.py` 通过 `from office.lib.conf.CONST import SPLIT_LINE` 引用。
2. **GUI 子项目各自独立的配置**（`gui/qtpy/version2/gallery/app/common/config.py` + `app/config/config.json`），使用第三方库 `qfluentwidgets.QConfig` 做类型化 JSON 配置。

根目录的 `settings.py`（~3777 行）是一个**重复粘贴的 Scrapy spider 配置文件副本**，内容从第 4 行到末尾都是同一份 `BOT_NAME` / `SPIDER_MODULES` / `DOWNLOADER_MIDDLEWARES` / `ITEM_PIPELINES` 块循环出现，并通过 `with open('cookie.txt', ...)` 读取 cookie；它不属于 python-office 库的配置体系，也不被 `office/` 或 `setup.py` 引入。

## 关键文件与位置

- `office/lib/conf/CONST.py` —— 库内唯一共享常量模块，仅定义 `SPLIT_LINE`。
- `office/api/tools.py`、`office/lib/decorator_utils/instruction_url.py`、`office/lib/utils/except_utils.py` —— 消费该常量。
- `gui/qtpy/version2/gallery/app/common/config.py` —— 基于 `QConfig` 声明 `musicFolders`、`downloadFolder`、`dpiScale`、`language`、`blurRadius`、`checkUpdateAtStartUp` 等字段，并在模块末尾执行 `cfg = Config(); qconfig.load('app/config/config.json', cfg)`。
- `gui/qtpy/version2/gallery/app/config/config.json` —— 持久化的 JSON 配置，包含 `Material`、`Update`、`Folders`、`MainWindow`、`QFluentWidgets` 五个顶层键。
- `gui/qtpy/version2/gallery/demo.py`、`gui/qtpy/version3/main.py` —— 通过 `os.environ["QT_ENABLE_HIGHDPI_SCALING"]`、`os.environ["QT_SCALE_FACTOR"]` 把 `cfg.dpiScale` 写入 Qt 环境变量。
- `settings.py` —— 根级 Scrapy 配置副本（见下文约束说明）。

## 架构与约定

- **库层不加载外部配置**：`office/` 包的所有行为参数（如输出路径、日志开关、API key）均以函数参数或硬编码默认值传递，没有全局配置对象。
- **常量集中但极简**：`office/lib/conf/CONST.py` 只放跨模块共享的纯常量，不做任何 I/O 或解析。
- **GUI 子项目采用 QFluentWidgets 配置模式**：用 `ConfigItem` / `OptionsConfigItem` / `RangeConfigItem` 声明字段类型与校验器（`FolderValidator`、`BoolValidator`、`OptionsValidator`、`RangeValidator`），再通过 `qconfig.load('app/config/config.json', cfg)` 从 JSON 文件加载，并支持 `restart=True` 的字段（如 `dpiScale`、`language`）在修改后重启生效。
- **Qt 相关设置走环境变量**：`demo.py` 和 `version3/main.py` 将 `cfg.dpiScale` 映射到 `os.environ["QT_SCALE_FACTOR"]` 与 `os.environ["QT_ENABLE_HIGHDPI_SCALING"]`，这是 GUI 子项目的运行期配置入口。
- **测试中直接操作 `os.environ`**：`tests/test_code/test_compatibility_warning.py` 使用 `mock.patch.dict(os.environ, COLUMNS="80")`，`test_optional_imports.py` 临时设置/清理 `HOME`，说明测试环境依赖环境变量注入，而非配置框架。

## 约定与约束

- **库内无 `.env` / YAML / TOML 加载逻辑**：全仓搜索未发现 `dotenv`、`yaml.safe_load`、`tomllib`、`pydantic_settings` 等导入；所有运行时配置均通过函数参数或硬编码默认值传入。
- **`office/lib/conf/CONST.py` 是唯一的库级配置模块**：除 `SPLIT_LINE` 外无任何其他条目，且不被 `__init__.py` 重新导出。
- **`settings.py` 不应被视为 python-office 的配置入口**：其内容为重复的 Scrapy spider 配置片段，未在任何 `import settings` 处被引用（`setup.py` 仅打包 `office`、`examples`、`skills`、`gui` 中的指定子包），因此属于历史遗留/无关代码。
- **GUI 子项目的 JSON 配置路径固定**：`qconfig.load('app/config/config.json', cfg)` 使用相对路径，要求应用从 `gui/qtpy/version2/gallery/` 目录启动，否则找不到配置文件。
- **字段校验由 QFluentWidgets 负责**：`Config` 类中每个字段都绑定了对应的 Validator（`FolderListValidator`、`FolderValidator`、`OptionsValidator`、`BoolValidator`、`RangeValidator(0, 40)`），超出范围的值会被拒绝。
- **`restart=True` 字段需重启生效**：`dpiScale` 与 `language` 标记了 `restart=True`，修改后必须重启 GUI 才能应用。
- **环境变量用于 Qt 与测试隔离**：`QT_ENABLE_HIGHDPI_SCALING`、`QT_SCALE_FACTOR` 由 GUI 主程序写入；测试通过 `mock.patch.dict(os.environ, ...)` 或 `env={...}` 注入 `COLUMNS`、`PYTHONIOENCODING`、`HOME` 等变量来模拟不同运行环境。