---
kind: dependency_management
name: python-office 依赖管理：setuptools + setup.cfg 集中声明，GUI 子项目独立 requirements.txt
category: dependency_management
scope:
    - '**'
source_files:
    - setup.py
    - setup.cfg
    - gui/pdf2word/requirements.txt
    - gui/qtpy/version1/requirements.txt
    - gui/qtpy/version2/requirements.txt
    - office/lib/pdf/add_watermark_service.py
---

## 1. 使用的体系

仓库为纯 Python 项目，依赖管理完全基于 **setuptools**（无 `pyproject.toml`、无 Poetry/PDM/uv 等现代工具）。

- 根目录 `setup.py` 仅做一行 `from setuptools import setup; setup()`，所有元数据与依赖均下沉到 `setup.cfg`。
- 没有 `requirements.txt` 作为顶层安装入口；也没有 `poetry.lock` / `Pipfile.lock` / `uv.lock` 之类的锁文件，因此依赖版本由 `setup.cfg` 中的范围约束决定，不锁定具体版本。
- 没有 vendor 目录、私有索引或 `GOPRIVATE` 类配置；全部走默认 PyPI。

## 2. 关键文件

| 文件 | 作用 |
| --- | --- |
| `setup.py` | 极简引导脚本，调用 `setuptools.setup()` |
| `setup.cfg` | 唯一的依赖清单来源：`[metadata]`、`[options] install_requires`、`python_requires`、`[options.packages.find] exclude`、`[options.entry_points]` |
| `gui/pdf2word/requirements.txt` | PDF→Word GUI 子项目的运行依赖 |
| `gui/qtpy/version1/requirements.txt` | qtpy Gallery v1 的依赖 |
| `gui/qtpy/version2/requirements.txt` | qtpy Gallery v2 的依赖 |

## 3. 架构与约定

### 3.1 主包依赖（`setup.cfg [options] install_requires`）

依赖被分为两类：

1. **跨平台核心依赖**：`rich >= 9.13.0`、`you-get`、`loguru`，以及作者自维护的一组 `po*` 系列包（`poimage`、`poexcel`、`pofile`、`popdf`、`wftools`、`povideo`、`poprogress`、`poocr`、`pocode`、`poemail`、`pospider`、`pomarkdown`）。这些 `po*` 包是同一作者发布的姊妹库，被聚合进 `office` 包的运行时依赖。
2. **Windows 专属依赖**：通过 PEP 508 environment marker 限定，仅在 Windows 上安装：
   ```
   poppt;platform_system=='Windows'
   poword;platform_system=='Windows'
   search4file;platform_system=='Windows'
   PyOfficeRobot;platform_system=='Windows'
   ```
   这是仓库中唯一显式出现的条件依赖语法。

### 3.2 Python 版本约束

`python_requires = >=3.6`，与代码中大量使用 `try/except ImportError` 处理可选依赖的做法一致（见 `office/lib/pdf/add_watermark_service.py` 注释：`reportlab / PyPDF2 / tqdm 均为可选依赖且未列入 install_requires`）。

### 3.3 打包范围裁剪

`[options.packages.find] exclude = skills, skills.*, tests, tests.*` —— 发布产物只包含 `office` 顶层包，`skills/` 与 `tests/` 不会进入 wheel/sdist。注释明确说明动机：避免占用用户环境的顶层包名。

### 3.4 CLI 入口点

`[options.entry_points] console_scripts: po = office.cli.main:main`，安装后提供 `po` 命令。

### 3.5 GUI 子项目的依赖策略

`gui/` 下的三个子项目各自维护独立的 `requirements.txt`，与主包 `setup.cfg` 解耦：

- `gui/pdf2word/requirements.txt`：`PyQt5>=5.15.0`、`python-office`、`popdf`
- `gui/qtpy/version1/requirements.txt`：`python-office`、`PyQt5`
- `gui/qtpy/version2/requirements.txt`：`PyQt5`、`PyQt-Fluent-Widgets[full]`

这些子项目不在主包打包范围内，依赖也不出现在 `install_requires` 中——即 GUI 应用属于「示例/演示」性质，需要用户自行 `pip install -r requirements.txt`。

## 4. 观察到的约定与限制

- **单一事实源**：主包依赖只在 `setup.cfg` 中声明一次，`setup.py` 不重复列出任何依赖。
- **版本约束粒度宽松**：除 `rich >= 9.13.0` 外，绝大多数依赖未指定版本上下界，依赖解析交由 pip 自由求解。
- **无锁文件**：仓库不提供可复现安装的锁定机制，CI/本地环境得到的传递依赖版本可能随时间漂移。
- **可选依赖不入清单**：`reportlab`、`PyPDF2`、`tqdm` 等第三方库在源码中以 try-import 方式按需加载，刻意不写入 `install_requires`（`add_watermark_service.py` 顶部注释明确说明了这一意图）。
- **平台条件依赖**：仅对 Windows 相关功能（`poppt`、`poword`、`search4file`、`PyOfficeRobot`）使用 `platform_system=='Windows'` marker，未在 Linux/macOS 上引入这些包。
- **GUI 依赖隔离**：`PyQt5`、`PyQt-Fluent-Widgets` 等重型 GUI 依赖不污染主包安装路径，仅在各 GUI 子目录的 `requirements.txt` 中声明。