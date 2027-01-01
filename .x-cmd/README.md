# `.x-cmd` — python-office 的 X-CMD 适配与验收入口

这个目录不属于 Python 包本身（`setup.cfg` 的 `package_data` 只包含 `office/py.typed`，不会打包进去），
它只做一件事：**在干净的 Linux 容器里，从零验一遍 `po` 命令是否满足 X-CMD 这样的命令行生态对「一个合格 CLI」的要求。**

目录内容：

| 文件 | 作用 |
|---|---|
| [Dockerfile](Dockerfile) | `po` CLI 的干净环境测试镜像（python:3.10-slim + 核心依赖） |
| [test.sh](test.sh) | E2E 冒烟测试，TAP 风格输出 `ok / not ok / skip` |
| `README.md` | 本文，说明 X-CMD 与 python-office 的关系及适配范围 |

---

## 一、X-CMD 是什么

[X-CMD](https://github.com/x-cmd/x-cmd) 是一套用 POSIX shell（bash / zsh / ash / dash）写的现代工具集，
并自带一个**无需 root 的包管理器**：`x` 命令可按需下载数百个精选 CLI 工具（官方口径 600+）到用户目录，
不污染系统环境。它的定位是「给 shell 补一套标准库」，近年的重心之一是**为 AI Agent 提供命令行能力**
（GitHub 上的自我描述就是 *Shell Superpowers for AI Agents*）。

这类生态对「能被装进来的工具」有隐含的硬性要求，和传统 Python 库的期望完全不同：

- 必须是**非交互**的，能在一个 `sh -c` 里跑完；
- 必须有**稳定退出码**，脚本要能判断成败；
- 必须能输出**机器可读结果**（JSON），而不是一堆给人看的日志；
- `--help` 要秒开，不能因为导入重型依赖卡住几秒；
- 在缺依赖 / 平台不支持时要**明确报错**，不能静默成功或崩溃打印 traceback。

X-CMD 的安装规则库是独立的仓库 [x-cmd/install](https://github.com/x-cmd/install)，按语言/包管理器描述一个软件怎么装。

---

## 二、它和 python-office 的关系

python-office 原本只是 `pip install python-office` 之后 `import office` 用的 Python 库，
在 shell 里没有任何入口 —— 这类库放进 X-CMD 的语境里是「装得上但用不了」。

这次适配做的就是补上这一层：**把库包装成 `po` 命令，并按上面的 CLI 契约重做交互面**。
产物分两部分：

| 部分 | 位置 | 说明 |
|---|---|---|
| 主体实现 | [`office/cli/`](../office/cli/) | 声明式命令注册表、参数解析、输出、退出码 |
| 验收入口 | `.x-cmd/`（本目录） | 干净容器 + 冒烟脚本，证明「裸环境也能跑通」 |

所以 `.x-cmd` 不是给用户用的功能目录，而是这次适配的**验收工装**：
它的镜像刻意只装核心依赖（`popdf / poexcel / poimage / pofile / wftools / pomarkdown / pocode / poprogress`），
不装 `poocr / pospider / moviepy` 这些重型包 —— 因为 CLI 的 `--help` 和注册表在懒加载设计下本就不该需要它们，
如果镜像里必须装全家桶才能跑起来，说明懒加载坏了。

x-cmd 侧对应的远端目标，写在 [Dockerfile](Dockerfile#L17-L19) 的注释里：

```
pip install git+https://github.com/x-cmd-sourcecode/python-office@x-cmd-261025-po-cli
```

即 x-cmd 团队 fork 的 [x-cmd-sourcecode/python-office](https://github.com/x-cmd-sourcecode/python-office/tree/x-cmd-261025-po-cli)
分支 `x-cmd-261025-po-cli`。本目录默认测的是**本地构建上下文里的代码**，把 `COPY . /app/python-office`
换成上面这条 `pip install` 就能改成测远端分支。

---

## 三、适配到了什么程度

`po` 目前暴露 **13 个模块 / 76 个子命令**，覆盖自动化办公的主干场景（数据来自
[`office/cli/commands.py`](../office/cli/commands.py) 的 `MODULES` 注册表）：

| 模块 | 子命令数 | 平台 | 典型命令 |
|---|---:|---|---|
| `pdf` | 11 | 全平台 | `pdf2docx` `pdf2imgs` `txt2pdf` `split4pdf` `merge2pdf` `encrypt4pdf` |
| `excel` | 16 | 全平台 | `fake2excel` `merge2excel` `sheet2excel` `split_excel_by_column` `excel_filter` |
| `video` | 10 | 全平台 | `video2mp3` `audio2txt` `mark2video` `txt2mp3` |
| `file` | 9 | 全平台 | `replace4filename` `file_name_add_prefix` `output_file_list_to_excel` |
| `image` | 8 | 全平台 | `compress_image` `image2gif` `add_watermark` `txt2wordcloud` |
| `tools` | 6 | 全平台 | `transtools` `qrcodetools` `passwordtools` `url2ip` |
| `word` | 7 | `win32` | `docx2pdf` `merge4docx` `docx_replace` |
| `ppt` | 3 | `win32` | `ppt2pdf` `ppt2img` `merge4ppt` |
| `wechat` | 2 | `win32` | `send_message` `send_file` |
| `markdown` | 1 | 全平台 | `excel2markdown` |
| `finance` | 1 | 全平台 | `t0` |
| `web` | 1 | 全平台 | `url2ebook` |
| `ocr` | 1 | 全平台 | `VatInvoiceOCR2Excel` |

其中 **64 个跨平台、12 个仅 Windows**（依赖 Office COM / 微信客户端的模块）。
平台限制不是硬编码判断，而是注册表里的 `platforms` 字段；命令级还能覆盖模块级
（例如 `word` 模块整体是 `win32`，但 `docx_replace` 这类纯文件操作可以放开）。

`office/api` 层公开函数约 84 个，**76 个进了 CLI**。剩下的是刻意不收的，理由写在
[`commands.py`](../office/cli/commands.py#L24-L25) 的模块 docstring 里：

- 交互式 / 长任务：`weather`、`net_speed_test` 等，不适合一次性命令；
- 已废弃：`open_soft`；
- 参数是遗留兼容别名的：`add_mark` / `add_watermark`。

### 为 CLI 契约做的具体改造

| 要求 | 实现方式 |
|---|---|
| `--help` 零依赖 | 注册表自包含全部参数信息，构建 argparse 时**不 import 任何 `office.api`**，只有真正分发时才延迟导入 |
| 机器可读输出 | `--json` 把返回值序列化成**单行 JSON** 写 stdout；失败时同样输出 `{"ok": false, "error": ...}`，且**写 stdout**（错误信息同时走 stderr） |
| 稳定退出码 | `0` 成功 / `1` 运行错误 / `2` 用法错误（未知命令、缺参数）/ `130` Ctrl-C 中断 |
| stdout 干净 | `office` 包导入期可能打印横幅，分发与调用阶段用 `redirect_stdout(sys.stderr)` 挪走，保证管道里只有结果 |
| 平台守卫 | 不支持的平台上直接报 `... is only available on: win32 (current: linux)` 并以 1 退出，**不触发 import** |
| 版本可探测 | `po --version` 走 `importlib.metadata`，首行形如 `po 0.x.y`；`python -m office` 等价 |

### 被测试固定下来的行为

[test.sh](test.sh) 分五组断言，全部是「用户视角」的黑盒检查：

1. `--version` 首行是 `po <版本>`；`--help` 含 `usage:` 且列出模块名；
2. 注册表导出（内部开关 `--dump-registry`）不少于 40 条命令，之后**逐个模块、逐条命令**跑 `--help`，要求全部退出码 0；
3. 未知子命令 → 2，无参数 → 2；注入一个仅 `win32` 可用的假模块，验证平台守卫退出码 1、提示语正确且未发生 import；
4. `po --json finance t0 10 11 100` 必须是单行 JSON、`ok=true`、结果 88.9；错误路径必须退出码 1 且末行是 `ok=false`；
5. 真实文件转换：`txt2pdf → merge2pdf`、`fake2excel → excel2markdown`、`passwordtools`，校验产物存在且内容形状正确。

---

## 四、怎么跑

```bash
# 构建干净环境镜像
docker build -f .x-cmd/Dockerfile -t po-test .

docker run --rm po-test                                   # 跑 E2E（real 模式）
docker run --rm po-test pytest tests/test_code/test_cli.py # 跑 pytest 套件
docker run --rm po-test po --help                          # 直接体验命令
docker run --rm -it po-test bash                           # 交互 shell
```

宿主机上直接跑也可以，脚本会自己选模式：

```bash
.x-cmd/test.sh                # 依赖齐全 → real 模式走真实文件转换
PO_TEST_STUB=1 .x-cmd/test.sh # 强制 stub 模式，不装任何 po* 依赖
```

`stub` 模式下脚本用 `MagicMock` 预置 `popdf / poexcel / ...` 等模块，
只测解析器、帮助、版本、平台守卫和 `--json` 链路，真实文件转换那 4 项标记为 `skip`。
这样没装依赖的机器也能验证 CLI 骨架，不会因为「环境不全」把结论搞成一片红。

---

## 五、相关链接

**本项目（GitHub）**

- 主仓库：[CoderWanFeng/python-office](https://github.com/CoderWanFeng/python-office)
- CLI 命令注册表：[office/cli/commands.py](https://github.com/CoderWanFeng/python-office/blob/develop/office/cli/commands.py)
- CLI 入口与退出码：[office/cli/main.py](https://github.com/CoderWanFeng/python-office/blob/develop/office/cli/main.py)
- CLI 相关 PR：[#184 第一波 CLI 实现](https://github.com/CoderWanFeng/python-office/pull/184) ·
  [#201 `--json` 错误写 stdout](https://github.com/CoderWanFeng/python-office/pull/201) ·
  [#206 补齐 web / ocr / wechat](https://github.com/CoderWanFeng/python-office/pull/206) ·
  [#209 修正本目录冒烟脚本](https://github.com/CoderWanFeng/python-office/pull/209) ·
  [#227 参数错误也输出 JSON](https://github.com/CoderWanFeng/python-office/pull/227)

**X-CMD（GitHub）**

- 主仓库：[x-cmd/x-cmd](https://github.com/x-cmd/x-cmd)
- 安装规则库：[x-cmd/install](https://github.com/x-cmd/install)
- 本次验收对应的 fork 分支：[x-cmd-sourcecode/python-office @ x-cmd-261025-po-cli](https://github.com/x-cmd-sourcecode/python-office/tree/x-cmd-261025-po-cli)
