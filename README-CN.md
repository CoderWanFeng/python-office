<p align="right">
  <a href="./README.md">English</a> ·
  <a href="https://www.python4office.cn/python-office/profile/">中文文档</a> ·
  <a href="./.qoder/repowiki/README.md">Wiki</a> ·
  <b>中文</b>
</p>

<p align="center">
  <a href="https://www.python-office.com/">
    <img width="60%" src="https://raw.atomgit.com/CoderWanFeng1/website/raw/main/github-nav.jpg" alt="python-office"/>
  </a>
</p>

<h1 align="center">python-office</h1>

<p align="center">
  <strong>🚀 一行代码，搞定办公自动化</strong>
  <br>
  <em>86 个开箱即用的 Skills，覆盖 PDF、Word、Excel、PPT、邮件、微信、图片、视频等全场景</em>
</p>

<p align="center">
  <!-- PyPI & Downloads -->
  <a href="https://pypi.org/project/python-office/"><img src="https://img.shields.io/pypi/v/python-office?color=6f42c1&label=PyPI" alt="PyPI"></a>
  <a href="https://pypi.org/project/python-office/"><img src="https://img.shields.io/pypi/dm/python-office?color=fd7e14" alt="Downloads"></a>
  <a href="https://static.pepy.tech/badge/python-office"><img src="https://static.pepy.tech/badge/python-office" alt="Total Downloads"></a>
  <!-- Stars -->
  <a href="https://github.com/CoderWanFeng/python-office/stargazers"><img src="https://img.shields.io/github/stars/CoderWanFeng/python-office?style=social&color=ff7043" alt="GitHub stars"></a>
  <a href="https://gitee.com/CoderWanFeng/python-office/stargazers"><img src='https://gitee.com/CoderWanFeng/python-office/badge/star.svg?theme=dark' alt='Gitee stars'></a>
  <!-- License & Build -->
  <a href="https://opensource.org/licenses/Apache-2.0"><img src="https://img.shields.io/badge/license-Apache--2.0-28a745" alt="License"></a>
  <a href="https://www.python-office.com/"><img src="https://img.shields.io/badge/python-3.7%2B-3776AB?logo=python&logoColor=white" alt="Python"></a>
  <a href="https://github.com/CoderWanFeng/python-office/actions"><img src="https://img.shields.io/badge/build-passing-00d4aa" alt="Build"></a>
  <a href="#-安装"><img src="https://img.shields.io/badge/platform-Windows-0078d4?logo=windows&logoColor=white" alt="Windows"></a>
  <!-- Community -->
  <a href="https://www.python4office.cn/wechat-group/"><img src="https://img.shields.io/badge/💬-微信交流群-07c160" alt="WeChat"></a>
  <a href="https://www.python-office.com/video/video.html"><img src="https://img.shields.io/badge/🎬-视频教程-ff4757" alt="Video"></a>
  <!-- Maintained by Qoder -->
  <a href="https://qoder.com/"><img src="https://img.shields.io/badge/由-Qoder%20协助维护-7c3aed" alt="Maintained by Qoder"></a>
</p>

---

## ⚡ TL;DR

> **python-office** 是中文世界最受欢迎的 Python 办公自动化库。
> 一个库解决 90% 办公场景：**PDF/Word/Excel/PPT 转换、图片处理、视频音频、微信机器人、邮件、文件管理、OCR、AI 工具**……
> 零基础也能上手——**所有功能只需一行代码**。

```python
pip install python-office
```

```python
import office  # 一行导入，所有功能立刻可用
```

---

## ✨ Key Features

| | 功能 |
|---|---|
| 🎯 **一行代码** | 90% 的功能只需 `office.模块.方法()`，零学习成本 |
| 🧩 **86 个 Skills** | 源码仓库中的 Skill 封装，按实际功能安装所需依赖 |
| 🤖 **AI 友好** | 每个 Skill 都有 `SKILL.md` + YAML 描述，Codex/Claude/Cursor 可直接识别 |
| 🌏 **中文优先** | 全中文文档、视频教程、微信答疑群 |
| 🪶 **轻量灵活** | 不需要的功能可以不安装：`pip install popdf` / `poimage` / `poword` |
| 🔄 **持续更新** | 持续维护中，86+ 功能仍在迭代 |
| 📦 **一次安装** | `import office` 即引入全部能力；不想要也可单独 import |
| 🛡️ **稳定可靠** | 已被数千个项目使用，Apache-2.0 开源 |

---

## 📸 Demo

> 🚧 **展示区** —— 你可以替换为你自己的截图或 GIF 动图

| 图片处理 | PDF 处理 | 微信机器人 |
|:---:|:---:|:---:|
| 水印 / 词云 / 铅笔画 | 转 Word / 合并 / 加密 | 群发 / 智能聊天 |
| ![demo-image](https://placehold.co/280x180/4A90E2/fff?text=Image+Skills) | ![demo-pdf](https://placehold.co/280x180/50C878/fff?text=PDF+Skills) | ![demo-wechat](https://placehold.co/280x180/E74C3C/fff?text=WeChat+Skills) |

| Excel 处理 | PPT 处理 | 视频/音频 |
|:---:|:---:|:---:|
| 模拟数据 / 合并 / 拆分 | 转 PDF / 转图 | 提取音频 / 字幕 |
| ![demo-excel](https://placehold.co/280x180/F39C12/fff?text=Excel+Skills) | ![demo-ppt](https://placehold.co/280x180/9B59B6/fff?text=PPT+Skills) | ![demo-video](https://placehold.co/280x180/1ABC9C/fff?text=Video+Skills) |

---

## 🧭 快速跳转

| 想做什么？ | 跳到 |
|----------|------|
| 第一次使用 | [📦 安装](#-安装) |
| 看 5 个例子感受一下 | [🚀 Quick Start](#-quick-start5-行代码体验) |
| 找具体功能 | [🛠️ 功能分类](#%EF%B8%8F-功能分类) 或 [`skills/README.md`](./skills/README.md) |
| 了解 Skill 体系 | [✨ Skills 体系](#-skills-体系86-个开箱即用) |
| 加群提问 | [💬 联系作者](#-联系作者) |
| 给项目贡献代码 | [🤝 贡献](#-贡献代码) |

---

## 🧩 Skills 体系（86 个开箱即用）

`python-office` 内置了一套 **Skill 体系**：源码仓库把库里的 86 个方法封装成 86 个独立可调用的 Skill，每个 Skill 有自己的 `SKILL.md` 文档。

**安装说明：** PyPI 安装包有意排除了顶层 `skills/` 目录。执行 `pip install python-office` 后，请使用公开的 `office` API。如果需要运行 `from skills.*` 示例，请克隆本仓库、安装相关依赖，并从仓库根目录运行 Python（或将该目录加入模块搜索路径）。

> 💡 **为什么是 Skill？** 借助 Skill，Codex、Claude、Cursor 等 AI 工具可以**自动识别**你的需求并调用对应功能。

```python
# 方式 1：直接调用具体 Skill
from skills.image import compress_image
compress_image(input_file='photo.jpg', output_file='photo_small.jpg', quality=30)

# 方式 2：按分类批量导入
from skills.pdf import pdf2docx
pdf2docx(input_file='report.pdf', output_file='report.docx')

# 方式 3：公开的 office API（pip 安装后可用）
import office
office.image.compress_image(input_file='photo.jpg', output_file='photo_small.jpg', quality=30)
```

### 📋 14 个分类速查表

| 分类 | Skill 数 | 典型 Skill |
|------|--------|-----------|
| 📊 Excel | 12 | `fake2excel` / `merge2excel` / `excel2pdf` |
| 📁 File | 10 | `replace4filename` / `get_files` |
| 💰 Finance | 1 | `t0`（股票做 T 收益计算）|
| 🖼️ Image | 9 | `compress_image` / `add_watermark` / `txt2wordcloud` |
| 📝 Markdown | 1 | `excel2markdown` |
| 🔍 OCR | 1 | `VatInvoiceOCR2Excel`（增值税发票识别）|
| 📕 PDF | 13 | `pdf2docx` / `pdf2imgs` / `merge2pdf` / `encrypt4pdf` |
| 🎬 PPT | 3 | `ppt2pdf` / `ppt2img` / `merge4ppt` |
| 🛠️ Tools | 10 | `transtools` / `qrcodetools` / `passwordtools` |
| 🌐 Web | 1 | `url2ebook` |
| 🎥 Video | 5 | `video2mp3` / `audio2txt` / `txt2mp3` / `video_edit` |
| 💬 WeChat | 7 | `send_message` / `chat_robot` / `receive_message` |
| 📄 Word | 5 | `docx2pdf` / `merge4docx` / `docx4imgs` |
| 🏷️ Ruiming | 3 | `screen_unmarked_image` / `change_label_in_xml` |

👉 查看完整 Skill 索引：[`skills/README.md`](./skills/README.md)

---

## 📦 安装

```bash
# 一键安装（推荐）
pip install -i https://mirrors.aliyun.com/pypi/simple/ python-office -U

# 按需安装子库（更轻量）
pip install popdf      # 只用 PDF 处理
pip install poimage    # 只用图片处理
pip install poword     # 只用 Word 处理
pip install poexcel    # 只用 Excel 处理
```

> **Python 版本要求**：Python 3.7+
> **安装问题**：[📝 常见问题与故障排除](https://www.python4office.cn/python-office/profile/)

---

## 💻 命令行：`po` 命令

安装 python-office 后自带终端命令，不写代码也能用：

```bash
po pdf merge2pdf a.pdf b.pdf --output-file merged.pdf
po excel excel2pdf 报表.xlsx 报表.pdf
po tools url2ip www.python-office.com

po --json tools url2ip www.python-office.com   # 单行 JSON 输出，方便脚本和 agent 调用
```

`po --help` 查看全部模块与子命令（`python -m office` 为等价入口）。

---

## 🚀 Quick Start（5 行代码体验）

安装 `python-office` 后，直接使用公开 API：

```python
import office

# 1. PDF 转 Word
office.pdf.pdf2docx(input_file='report.pdf', output_file='report.docx')

# 2. 批量压缩图片
office.image.compress_image(input_file='big.jpg', output_file='small.jpg', quality=30)

# 3. 给图片加水印
office.image.add_watermark(file='photo.jpg', mark='@python-office')

# 4. 文本生成词云
office.image.txt2wordcloud(filename='article.txt', result_file='wordcloud.png')

# 5. 生成二维码
office.tools.qrcodetools(url='https://www.python-office.com', output='qrcode.png')
```

> 🎬 视频教程：<https://www.python-office.com/video/video.html>

---

## 💡 精选 Skill 一览

以下 `from skills.*` 示例需要按照上面的安装说明准备源码仓库。

<details>
<summary>📊 <b>Excel 处理</b>（点击展开）</summary>

```python
from skills.excel import fake2excel
fake2excel(columns=['name', 'phone'], rows=1000, path='test.xlsx')

from skills.excel import merge2excel
merge2excel(dir_path='./my_excels', output_file='all.xlsx')
```
</details>

<details>
<summary>📕 <b>PDF 处理</b>（点击展开）</summary>

```python
from skills.pdf import pdf2docx       # PDF → Word
from skills.pdf import pdf2imgs        # PDF → 图片
from skills.pdf import merge2pdf       # 合并多个 PDF
from skills.pdf import split4pdf       # 拆分 PDF
from skills.pdf import encrypt4pdf     # 加密 PDF
from skills.pdf import add_watermark_by_parameters  # PDF 加水印
```
</details>

<details>
<summary>🖼️ <b>Image 图像处理</b>（点击展开）</summary>

```python
from skills.image import compress_image       # 压缩图片
from skills.image import add_watermark        # 加水印
from skills.image import del_watermark        # 去水印
from skills.image import txt2wordcloud        # 生成词云
from skills.image import pencil4img           # 转铅笔画
from skills.image import img2Cartoon          # 转卡通风格
from skills.image import decode_qrcode        # 解析二维码
```
</details>

<details>
<summary>💬 <b>微信机器人</b>（点击展开）</summary>

```python
from skills.wechat import send_message
send_message(who='文件传输助手', message='Hello!')

from skills.wechat import send_message_by_time
send_message_by_time(who='文件传输助手', message='早安', time='08:00:00')
```
</details>

<details>
<summary>🎬 <b>Video 视频处理</b>（点击展开）</summary>

```python
from skills.video import video2mp3       # 视频 → MP3
from skills.video import audio2txt       # 音频 → 文字
from skills.video import txt2mp3         # 文字 → 语音
from skills.video import mark2video      # 视频加文字水印
```
</details>

---

## 🌟 适用场景

python-office 适用于以下人群和场景：

| 👤 人群 | 🎯 场景 |
|--------|--------|
| 📊 **职场白领** | 批量处理 PDF、Excel、Word、PPT，提高 10x 效率 |
| 🎓 **学生 / 教师** | 论文排版、试卷批改、资料整理 |
| 👨‍💻 **开发者** | 自动化脚本、爬虫数据处理、文件批处理 |
| 🤖 **AI 玩家** | 让 AI 自动调用工具完成复杂办公任务 |
| 📷 **运营 / 自媒体** | 图片批量处理、视频转音频、生成二维码 |
| 💼 **财务 / HR** | 发票 OCR、Excel 合并、文件整理 |

---

## 🛠️ 功能分类

pip 安装后使用公开的 `office` API；将源码仓库根目录加入 Python 模块搜索路径后，也可使用仓库中的 `skills.xxx` 封装。

| 模块 | 功能 | Skills 路径 |
|------|------|-------------|
| PyOfficeRobot | 微信机器人 | `skills/wechat/` |
| poocr | 文字识别（发票、表格、图片）| `skills/ocr/` |
| popdf | PDF 转 Word / 图片 / 拆分 / 合并 / 加密 | `skills/pdf/` |
| poemail | 自动发邮件 | `office/api/email.py` |
| porobot | AI 机器人 | `office/api/tools.py` |
| poimage | 图片压缩 / 水印 / 词云 / 滤镜 | `skills/image/` |
| poai | AI 工具集 | `office/lib/` |
| poexcel | Excel 合并 / 拆分 / 模拟数据 | `skills/excel/` |
| poword | Word 转 PDF / 提取图片 | `skills/word/` |
| pofile | 文件批量重命名 / 整理 | `skills/file/` |
| search4file | 文档搜索 | `skills/file/` |
| poppt | PPT 转 PDF / 图片 | `skills/ppt/` |
| wftools | 翻译 / 二维码 / 密码生成等小工具 | `skills/tools/` |
| pofinance | 股票做 T 计算 | `skills/finance/` |
| pohan | 中文编程 | - |
| povideo | 视频转音频 / 语音识别 | `skills/video/` |
| potime | 时间工具 | - |
| poprogress | 进度条工具 | - |
| pocode | 代码管理 | - |

---

## 🗺️ 路线图

- [x] **v1.x**：86 个 Skill，覆盖办公自动化全场景
- [x] **Skills 体系**：每个功能可独立 AI 调用
- [ ] **v2.0**：插件化架构，支持自定义 Skill
- [ ] **Web GUI**：可视化操作界面
- [ ] **更多 AI 能力**：AI 写作、AI 数据分析
- [ ] **企业版**：私有部署 + 权限管理

欢迎在 [Issues](https://github.com/CoderWanFeng/python-office/issues) 中提需求！

---

## 📝 文档

- 📘 [中文文档](https://www.python4office.cn/python-office/profile/)
- 📗 [English Document](https://www.python4office.cn/python-office/profile/)
- 🎬 [视频教程合集](https://www.python-office.com/video/video.html)
- 🤖 [Skills 索引](./skills/README.md)
- ❓ [常见问题 FAQ](https://www.python4office.cn/python-office/profile/)

---

## 🤝 贡献代码

> **由 Qoder 协助维护**：日常的 Issue 分类、PR 审核、回归测试、冲突处理与文档 / Wiki 同步由 [Qoder](https://qoder.com/) 协助完成，最终合并由项目维护者确认。

python-office 是一个正式的开源项目，所有贡献在 Review 通过后都会合并进主干，随 `pip install python-office` 一起发布。原 `contributors/` 个人文件夹模式已移除（其中有用的代码已合并到正式模块），请不要再把代码提交到个人目录，这类提交不会被合入也不会随包发布。

完整文档见 Qoder 生成的 RepoWiki：[.qoder/repowiki/README.md](./.qoder/repowiki/README.md)；分步贡献流程见 [.qoder/repowiki/zh/content/贡献指南.md](./.qoder/repowiki/zh/content/贡献指南.md)。

### 第一步：先对应一个有效的 Issue

- 每个 PR 都应关联一个有效的 [Issue](https://github.com/CoderWanFeng/python-office/issues)：Bug 修复对应可复现的问题，新功能对应明确的使用需求。
- 提交前先搜索是否已有同类 Issue；没有的话请新建，并写清楚：
  - **Bug**：python-office 版本、操作系统 / Python 版本、最小复现代码、完整报错信息、期望结果与实际结果。
  - **新功能**：使用场景、期望的调用方式、输入输出示例。
- 较大的改动（新增模块、调整公共接口、引入新依赖）请先在 Issue 中讨论方案，达成一致后再动手。
- 与 python-office 代码本身无关的 Python 学习问题、个人练习，请勿提交 Issue 或 PR。

### 第二步：在 `develop` 分支上开发

1. Fork 本仓库并克隆到本地。
2. 基于最新的 `develop` 分支创建开发分支：

   ```bash
   git checkout develop
   git pull upstream develop
   git checkout -b fix/xxx   # 修复 Bug 用 fix/，新增功能用 feat/
   ```

3. 直接修改正式目录，**不要新建个人贡献文件夹**：

   | 目录 | 用途 |
   |------|------|
   | `office/api/` | 对外 API 入口，新增方法在此暴露 |
   | `office/lib/` | 具体实现，按模块分类（`excel/`、`file/`、`word/` 等） |
   | `skills/<分类>/<方法名>/` | 新增对外方法时同步补充 Skill 封装与 `SKILL.md` |
   | `tests/test_code/` | 单元测试；测试数据放到 `tests/assets/` |

4. 本地运行相关测试确认通过：

   ```bash
   python -m pytest tests/test_code/<你的测试文件>.py -q
   ```

5. 推送分支，向 **`develop`** 分支提交 PR（不是 `main`），在描述中关联 Issue（如 `Fixes #123`），并说明改动内容和验证方式。

### 提交要求

1. **一个 PR 只解决一个问题**：聚焦对应 Issue，不混入无关改动，不要格式化无关文件。
2. **必须包含测试**：修 Bug 请补回归测试；新功能请覆盖正常流程和边界情况。
3. **注释与文档**：新函数需说明参数、返回值和依赖；新增 Skill 需补 `SKILL.md`，并更新 `skills/README.md`。
4. **保持兼容**：不破坏已有 API 的调用方式；新增可选依赖请在函数内部延迟导入。
5. **CI 与 Review**：PR 通过自动化测试和 Review 后才会合入 `develop`。

### 贡献者 ✨

感谢所有让 python-office 变得更好的朋友们！

<a href="https://github.com/CoderWanFeng/python-office/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=CoderWanFeng/python-office" />
</a>

---

## 🐞 提供 Bug 反馈或建议

提交问题反馈时，请务必填写和 python-office 代码本身有关的问题，不进行 Python 学习或个人练习的答疑。

- [GitHub Issue](https://github.com/CoderWanFeng/python-office/issues)
- [Gitee Issue](https://gitee.com/CoderWanFeng/python-office/issues)
- [AtomGit Issue](https://atomgit.com/CoderWanFeng1/python-office/issues)

---

## 💖 赞助 / Sponsor

如果 python-office 帮你节省了大量时间，欢迎支持我们持续维护：

- ⭐ **Star 本项目** —— 这是最大的支持
- 🗣️ **向朋友推荐** —— 口碑传播
- 💰 **微信赞赏** —— 二维码见文档底部
- 🐛 **贡献代码** —— 提交 PR 或 Issue

---

## 📜 License

本项目使用 [Apache License 2.0](https://opensource.org/licenses/Apache-2.0) 开源。

完整协议文本见仓库根目录的 [`LICENSE`](./LICENSE) 文件。

---

## 🙏 致谢

- 感谢所有贡献者、提 Issue 的用户
- 感谢 [python4office](https://www.python4office.cn/) 社区的支持
- 灵感来自 [Requests](https://github.com/psf/requests)、[FastAPI](https://github.com/tiangolo/fastapi)、[LangChain](https://github.com/langchain-ai/langchain) 等优秀开源项目
- Built with ❤️ in China

---

## ⭐ Star History

[![Stargazers over time](https://api.star-history.com/svg?repos=CoderWanFeng/python-office&type=Date)](https://star-history.com/#CoderWanFeng/python-office&Date)

---

## 📌 联系作者

<p align="center">
    <a target="_blank" href='https://www.python4office.cn/wechat-qrcode/'>
    <img src="https://raw.atomgit.com/user-images/assets/5027920/c52fb12c-7cb7-4684-8a3e-020a4bec8888/f0501b73cd57eba391ab4fc5a6654669.jpg" width="60%"/>
    </a>
</p>

<p align="center">
    👉 <a target="_blank" href='https://www.python4office.cn/wechat-group/'>加入开源交流群</a> ·
    <a target="_blank" href='https://www.python4office.cn/wechat-qrcode/'>联系作者微信</a> 👈
</p>

---

<p align="center">
  <sub>如果这个项目对你有帮助，欢迎 ⭐ Star 支持一下！</sub>
</p>
