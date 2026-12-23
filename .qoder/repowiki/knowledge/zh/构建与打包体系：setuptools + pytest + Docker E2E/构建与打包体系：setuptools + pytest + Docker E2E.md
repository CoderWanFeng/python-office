---
kind: build_system
name: 构建与打包体系：setuptools + pytest + Docker E2E
category: build_system
scope:
    - '**'
source_files:
    - setup.py
    - setup.cfg
    - .x-cmd/Dockerfile
    - .x-cmd/test.sh
    - tests/test_code/conftest.py
    - office/__main__.py
    - office/cli/main.py
    - gui/pdf2word/requirements.txt
    - gui/qtpy/version1/requirements.txt
---

## 1. 使用的构建系统

仓库采用 **纯 Python 生态** 的轻量构建方案，没有 Makefile、tox、nox、GitHub Actions 等 CI 配置：

- **打包分发**：`setup.py`（仅 `from setuptools import setup; setup()`）+ `setup.cfg` 集中声明元数据、依赖、包发现与入口点。
- **测试运行**：pytest（通过 `python -m pytest tests/test_code/...`），无 `pytest.ini` / `pyproject.toml`，配置集中在 `tests/test_code/conftest.py`。
- **CLI 端到端验证**：`.x-cmd/Dockerfile` + `.x-cmd/test.sh` 提供基于 `python:3.10-slim` 的干净环境，用于对 `po` CLI 做 E2E smoke test。
- **GUI 子项目**：`gui/pdf2word/requirements.txt`、`gui/qtpy/version*/requirements.txt` 各自独立维护依赖。

## 2. 关键文件

| 文件 | 作用 |
| --- | --- |
| `setup.py` | setuptools 入口，委托给 `setup.cfg` |
| `setup.cfg` | 包名 `python-office`、版本 `1.1.2`、`install_requires`、`console_scripts = po`、排除 `skills`/`tests` |
| `.x-cmd/Dockerfile` | 构建 `po` CLI 测试镜像，安装核心依赖并默认跑 `.x-cmd/test.sh` |
| `.x-cmd/test.sh` | Bash E2E 脚本，自动切换 real/stub 模式，校验 `po --version/--help/--json` 及真实文件转换 |
| `tests/test_code/conftest.py` | pytest autouse fixture，统一设置测试工作目录 |
| `office/__main__.py` | `python -m office` 入口 |
| `office/cli/main.py` | `po` 命令实现 |
| `gui/*/requirements.txt` | GUI 子项目的依赖清单 |

## 3. 架构与约定

### 3.1 打包（setuptools）

- `setup.py` 只有一行 `setup()`，所有配置在 `setup.cfg` 中。
- `packages = find:` 配合 `[options.packages.find] exclude = skills, skills.*, tests, tests.*`，注释明确说明“只发布 office 包，避免 skills / tests 占用用户环境的顶层包名”。因此 `skills/` 和 `tests/` 不会随 pip 安装包分发。
- `include_package_data = True` + `zip_safe = False`，允许非 Python 资源随包分发。
- `python_requires = >=3.6`。
- `install_requires` 按平台条件安装 Windows-only 依赖（`poppt`, `poword`, `search4file`, `PyOfficeRobot`），其余为跨平台依赖（`rich`, `you-get`, `poimage`, `poexcel`, `pofile`, `popdf`, `wftools`, `povideo`, `proprogress`, `poocr`, `pocode`, `poemail`, `pospider`, `loguru`, `pomarkdown`）。
- 通过 `console_scripts = po = office.cli.main:main` 暴露 `po` 命令行。

### 3.2 测试（pytest）

- 测试位于 `tests/test_code/`，通过 `conftest.py` 中的 `@pytest.fixture(autouse=True)` 统一设置 CWD，解决不同测试相对路径不一致的问题（见 `docs/reviews/ISSUES_AUDIT.md` 中对路径约定的审计记录）。
- 文档中给出的运行方式：`python -m pytest tests/test_code/<你的测试文件>.py -q`。
- 可选依赖通过 `pytest.importorskip` 或 `pytest.mark.parametrize` 处理（如 `test_compatibility_warning.py` 对 rich 缺失状态做参数化）。 

### 3.3 CLI E2E（Docker + Bash）

- `.x-cmd/Dockerfile` 基于 `python:3.10-slim`，预装 PyMuPDF 运行时库 `libgl1 libglib2.0-0`，使用阿里云镜像加速 apt/pip。它只安装核心依赖（`popdf poexcel poimage pofile wftools pomarkdown pocode poprogress rich loguru pytest`），而非全量 `install_requires`——注释指出这正是懒加载的价值所在。
- 默认 CMD 执行 `.x-cmd/test.sh`；也可 `docker run --rm po-test pytest tests/test_code/test_cli.py` 直接跑 pytest。
- `.x-cmd/test.sh` 是完整的 TAP 风格 smoke test：
  - 自动探测是否可导入 `office.api.pdf/excel/tools/image/file/markdown/finance`，不可用则进入 **stub 模式**（通过 `unittest.mock.MagicMock` 注入空模块），否则走 **real 模式**。
  - 支持 `PO_TEST_STUB=1` 强制 stub 模式。
  - 校验 `po --version`、`po --help`、每个 module/command 的 `--help` 退出码为 0。
  - 校验未知命令 / 无参数 → exit 2。
  - 校验平台守卫（`platforms=["win32"]` 的模块在非 win32 上返回 exit 1 且输出 clean 提示）。
  - 校验 `--json` 输出形状：成功时单行 JSON `ok=true`，失败时 stderr 最后一行为 `ok=false` 的 JSON。
  - real 模式下实际执行 `pdf txt2pdf`、`merge2pdf`、`excel fake2excel`、`markdown excel2markdown`、`tools passwordtools` 并断言产出文件存在/内容正确。

### 3.4 GUI 子项目

- `gui/pdf2word/` 自包含 PyQt5 应用，有独立的 `requirements.txt`、`run.bat`、`__init__.py`、`main.py` 以及 `test_basic.py`、`test_imports.py`。
- `gui/qtpy/version1/`、`version2/gallery/`、`version3/` 各有自己的 `requirements.txt`，属于演示性质，不参与主包构建。

## 4. 约定与约束

- **包发布范围**：`setup.cfg` 显式排除 `skills` 与 `tests`，注释说明目的是避免占用用户环境顶层包名（`setup.cfg` 第 46–52 行）。
- **Windows-only 依赖**：`setup.cfg` 中 `poppt;platform_system=='Windows'` 等条件依赖只在 Windows 上安装（`setup.cfg` 第 22–25 行）。
- **Python 版本下限**：`python_requires = >=3.6`（`setup.cfg` 第 42 行）。
- **CLI 入口**：`po` 命令由 `office.cli.main:main` 提供（`setup.cfg` 第 55–56 行）。
- **测试工作目录**：`tests/test_code/conftest.py` 通过 autouse fixture 统一设置 CWD，避免从仓库根或 `tests` 目录运行 pytest 时路径解析不一致（`conftest.py` 第 1–9 行注释）。
- **E2E 双模式**：`.x-cmd/test.sh` 根据依赖可用性自动选择 real/stub 模式，stub 模式通过 `PO_TEST_STUB=1` 强制覆盖（脚本第 47 行）。
- **CI 现状**：仓库根不存在 `.github/workflows`、`.travis.yml`、`circle.yml`、`Jenkinsfile` 等 CI 配置文件，也没有 `Makefile` / `tox.ini` / `noxfile.py` / `pyproject.toml`。构建与发布流程目前依赖手动执行 `pip install .` / `python -m pytest ...` / `docker build/run .x-cmd/Dockerfile`。
- **GUI 依赖隔离**：每个 GUI 子项目各自维护 `requirements.txt`，不纳入主包的 `install_requires`。
