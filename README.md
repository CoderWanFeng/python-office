<p align="right">
  <a href="./README-CN.md">中文</a> ·
  <a href="https://www.python4office.cn/python-office/profile/">中文文档</a> ·
  <a href="./.qoder/repowiki/README.md">Wiki</a> ·
  <b>English</b>
</p>

<p align="center">
  <a href="https://www.python-office.com/">
    <img width="60%" src="https://raw.atomgit.com/CoderWanFeng1/website/raw/main/github-nav.jpg" alt="python-office"/>
  </a>
</p>

<h1 align="center">python-office</h1>

<p align="center">
  <strong>🚀 Office automation, one line of code at a time</strong>
  <br>
  <em>86 ready-to-use Skills covering PDF, Word, Excel, PPT, Email, WeChat, Images, Video and more</em>
</p>

<p align="center">
  <!-- PyPI & Downloads -->
  <a href="https://pypi.org/project/python-office/"><img src="https://img.shields.io/pypi/v/python-office?color=6f42c1&label=PyPI" alt="PyPI"></a>
  <a href="https://static.pepy.tech/badge/python-office"><img src="https://static.pepy.tech/badge/python-office" alt="Total Downloads"></a>
  <!-- Stars -->
  <a href="https://github.com/CoderWanFeng/python-office/stargazers"><img src="https://img.shields.io/github/stars/CoderWanFeng/python-office?style=social&color=ff7043" alt="GitHub stars"></a>
  <a href="https://gitee.com/CoderWanFeng/python-office/stargazers"><img src='https://gitee.com/CoderWanFeng/python-office/badge/star.svg?theme=dark' alt='Gitee stars'></a>
  <!-- Tech -->
  <a href="https://www.python-office.com/"><img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/platform-Windows-0078d4?logo=windows&logoColor=white" alt="Windows"></a>
  <!-- Community -->
  <a href="https://www.python4office.cn/wechat-group/"><img src="https://img.shields.io/badge/💬-微信群-07c160" alt="WeChat"></a>
  <!-- Maintained by Qoder -->
  <a href="https://qoder.com/"><img src="https://img.shields.io/badge/Maintained%20by-Qoder-7c3aed" alt="Maintained by Qoder"></a>
</p>

---

## ⚡ TL;DR

> **python-office** is the most popular Python office-automation library in the Chinese-speaking world.
> One library covers 90% of office scenarios: **PDF / Word / Excel / PPT conversion, image processing, video & audio, WeChat bot, email, file management, OCR, AI tools**...
> Zero Python knowledge required — **every feature is one line of code**.

```python
pip install python-office
```

```python
import office  # one import, all features available
```

---

## ✨ Key Features

| | Feature |
|---|---|
| 🎯 **One-line code** | 90% of features need only `office.module.method()` — zero learning curve |
| 🧩 **86 Skills** | Source-repository Skill wrappers; install only the dependencies you need |
| 🤖 **AI-friendly** | Each Skill ships `SKILL.md` + YAML, recognizable by Codex / Claude / Cursor |
| 🌏 **Beginner-friendly** | Full tutorials, video guides, and an active WeChat community |
| 🪶 **Lightweight** | `pip install popdf / poimage / poword` for sub-libraries — no bloat |
| 🔄 **Continuously updated** | Actively maintained, with 86+ features still evolving |
| 📦 **One import** | `import office` brings everything; or import individually |
| 🛡️ **Stable** | Used by thousands of projects, Apache-2.0 licensed |

---

## 📸 Demo

> 🚧 **Showcase area** — replace these with your own screenshots or GIFs

| Image Processing | PDF Processing | WeChat Bot |
|:---:|:---:|:---:|
| Watermark / Word cloud / Sketch | Convert / Merge / Encrypt | Broadcast / Smart chat |
| ![demo-image](https://placehold.co/280x180/4A90E2/fff?text=Image+Skills) | ![demo-pdf](https://placehold.co/280x180/50C878/fff?text=PDF+Skills) | ![demo-wechat](https://placehold.co/280x180/E74C3C/fff?text=WeChat+Skills) |

| Excel Processing | PPT Processing | Video / Audio |
|:---:|:---:|:---:|
| Mock data / Merge / Split | Convert / Snapshot | Extract audio / Subtitle |
| ![demo-excel](https://placehold.co/280x180/F39C12/fff?text=Excel+Skills) | ![demo-ppt](https://placehold.co/280x180/9B59B6/fff?text=PPT+Skills) | ![demo-video](https://placehold.co/280x180/1ABC9C/fff?text=Video+Skills) |

---

## 🧭 Quick Navigation

| What do you want to do? | Jump to |
|------------------------|---------|
| First time here | [📦 Installation](#-installation) |
| See 5 examples | [🚀 Quick Start](#-quick-start) |
| Find a specific feature | [🛠️ Components](#%EF%B8%8F-components) or [`skills/README.md`](./skills/README.md) |
| Understand the Skills system | [✨ Skills system](#-skills-system-86-ready-to-use-skills) |
| Ask the community | [💬 Contact](#-contact-the-author) |
| Contribute code | [🤝 Contributing](#-contributing) |

---

## 🧩 Skills system (86 ready-to-use Skills)

`python-office` ships with a built-in **Skill system**: the source repository wraps the library's 86 methods as 86 independently importable Skills, each with its own `SKILL.md` documentation.

**Installation note:** the PyPI package intentionally excludes the top-level `skills/` directory. After `pip install python-office`, use the public `office` APIs. To use the `from skills.*` examples, clone this repository, install the relevant dependencies, and run Python from the repository root (or add it to your module search path).

> 💡 **Why Skills?** Skills let Codex, Claude, Cursor and other AI tools **automatically recognize** your request and call the right function.

```python
# Option 1: Import a specific Skill
from skills.image import compress_image
compress_image(input_file='photo.jpg', output_file='photo_small.jpg', quality=30)

# Option 2: Import by category
from skills.pdf import pdf2docx
pdf2docx(input_file='report.pdf', output_file='report.docx')

# Option 3: Public API (works with the installed package)
import office
office.image.compress_image(input_file='photo.jpg', output_file='photo_small.jpg', quality=30)
```

### 📋 14 Categories at a Glance

| Category | Skills | Typical Skills |
|----------|--------|----------------|
| 📊 Excel | 12 | `fake2excel` / `merge2excel` / `excel2pdf` |
| 📁 File | 10 | `replace4filename` / `get_files` |
| 💰 Finance | 1 | `t0` (stock T+0 return calculator) |
| 🖼️ Image | 9 | `compress_image` / `add_watermark` / `txt2wordcloud` |
| 📝 Markdown | 1 | `excel2markdown` |
| 🔍 OCR | 1 | `VatInvoiceOCR2Excel` (VAT invoice recognition) |
| 📕 PDF | 13 | `pdf2docx` / `pdf2imgs` / `merge2pdf` / `encrypt4pdf` |
| 🎬 PPT | 3 | `ppt2pdf` / `ppt2img` / `merge4ppt` |
| 🛠️ Tools | 10 | `transtools` / `qrcodetools` / `passwordtools` |
| 🌐 Web | 1 | `url2ebook` |
| 🎥 Video | 5 | `video2mp3` / `audio2txt` / `txt2mp3` / `video_edit` |
| 💬 WeChat | 7 | `send_message` / `chat_robot` / `receive_message` |
| 📄 Word | 5 | `docx2pdf` / `merge4docx` / `docx4imgs` |
| 🏷️ Ruiming | 3 | `screen_unmarked_image` / `change_label_in_xml` |

👉 Full index: [`skills/README.md`](./skills/README.md)

---

## 📦 Installation

```bash
# Install everything (recommended)
pip install -i https://mirrors.aliyun.com/pypi/simple/ python-office -U

# Install only what you need (lighter)
pip install popdf      # PDF processing only
pip install poimage    # Image processing only
pip install poword     # Word processing only
pip install poexcel    # Excel processing only
```

> **Python version**: Python 3.7+
> **Install issues?** [📝 Troubleshooting](https://www.python4office.cn/python-office/profile/)

---

## 💻 CLI: the `po` command

Installing python-office also gives you a terminal command — no Python code needed:

```bash
po pdf merge2pdf a.pdf b.pdf --output-file merged.pdf
po excel excel2pdf report.xlsx report.pdf
po tools url2ip www.python-office.com

po --json tools url2ip www.python-office.com   # one-line JSON for scripts & agents
```

`po --help` lists all modules and commands (`python -m office` works as an alias).

---

## 🚀 Quick Start

After installing `python-office`, use the public API:

```python
import office

# 1. PDF → Word
office.pdf.pdf2docx(input_file='report.pdf', output_file='report.docx')

# 2. Compress an image
office.image.compress_image(input_file='big.jpg', output_file='small.jpg', quality=30)

# 3. Add a watermark to an image
office.image.add_watermark(file='photo.jpg', mark='@python-office')

# 4. Generate a word cloud
office.image.txt2wordcloud(filename='article.txt', result_file='wordcloud.png')

# 5. Generate a QR code
office.tools.qrcodetools(url='https://www.python-office.com', output='qrcode.png')
```

> 🎬 Video tutorials: <https://www.python-office.com/video/video.html>

---

## 💡 Featured Skills

The following `from skills.*` examples require the source checkout described above.

<details>
<summary>📊 <b>Excel Processing</b> (click to expand)</summary>

```python
from skills.excel import fake2excel
fake2excel(columns=['name', 'phone'], rows=1000, path='test.xlsx')

from skills.excel import merge2excel
merge2excel(dir_path='./my_excels', output_file='all.xlsx')
```
</details>

<details>
<summary>📕 <b>PDF Processing</b> (click to expand)</summary>

```python
from skills.pdf import pdf2docx       # PDF → Word
from skills.pdf import pdf2imgs        # PDF → images
from skills.pdf import merge2pdf       # Merge multiple PDFs
from skills.pdf import split4pdf       # Split a PDF
from skills.pdf import encrypt4pdf     # Encrypt a PDF
from skills.pdf import add_watermark_by_parameters  # PDF watermark
```
</details>

<details>
<summary>🖼️ <b>Image Processing</b> (click to expand)</summary>

```python
from skills.image import compress_image       # Compress images
from skills.image import add_watermark        # Add watermark
from skills.image import del_watermark        # Remove watermark
from skills.image import txt2wordcloud        # Generate word cloud
from skills.image import pencil4img           # Pencil-sketch style
from skills.image import img2Cartoon          # Cartoon style
from skills.image import decode_qrcode        # Decode QR code
```
</details>

<details>
<summary>💬 <b>WeChat Bot</b> (click to expand)</summary>

```python
from skills.wechat import send_message
send_message(who='File Transfer', message='Hello!')

from skills.wechat import send_message_by_time
send_message_by_time(who='File Transfer', message='Good morning', time='08:00:00')
```
</details>

<details>
<summary>🎬 <b>Video Processing</b> (click to expand)</summary>

```python
from skills.video import video2mp3       # Video → MP3
from skills.video import audio2txt       # Audio → text
from skills.video import txt2mp3         # Text → speech
from skills.video import mark2video      # Video watermark
```
</details>

---

## 🌟 Use Cases

python-office fits the following roles and scenarios:

| 👤 Role | 🎯 Scenario |
|--------|-------------|
| 📊 **Office workers** | Batch process PDF, Excel, Word, PPT — 10x efficiency |
| 🎓 **Students / Teachers** | Paper formatting, test grading, resource organization |
| 👨‍💻 **Developers** | Automation scripts, crawler data processing, batch files |
| 🤖 **AI enthusiasts** | Let AI auto-call tools for complex office tasks |
| 📷 **Content creators** | Batch image processing, video-to-audio, QR generation |
| 💼 **Finance / HR** | Invoice OCR, Excel merging, file organization |

---

## 🛠️ Components

Use the public `office` APIs with the installed package. The `skills.xxx` wrappers in the source repository are also available when the repository root is on the Python module search path.

| Module | Description | Skills Path |
|--------|-------------|-------------|
| PyOfficeRobot | WeChat bot | `skills/wechat/` |
| poocr | OCR (invoice, table, image) | `skills/ocr/` |
| popdf | PDF → Word / image / split / merge / encrypt | `skills/pdf/` |
| poemail | Auto-send emails | `office/api/email.py` |
| porobot | AI bot | `office/api/tools.py` |
| poimage | Image compress / watermark / word cloud / filters | `skills/image/` |
| poai | AI utilities | `office/lib/` |
| poexcel | Excel merge / split / mock data | `skills/excel/` |
| poword | Word → PDF / extract images | `skills/word/` |
| pofile | Batch file rename / organize | `skills/file/` |
| search4file | Document search | `skills/file/` |
| poppt | PPT → PDF / image | `skills/ppt/` |
| wftools | Translation / QR code / password generator, etc. | `skills/tools/` |
| pofinance | Stock T+0 calculator | `skills/finance/` |
| pohan | Chinese programming | - |
| povideo | Video → audio / speech recognition | `skills/video/` |
| potime | Time utilities | - |
| poprogress | Progress bar utilities | - |
| pocode | Code management | - |

---

## 🗺️ Roadmap

- [x] **v1.x**: 86 Skills covering all office automation scenarios
- [x] **Skills system**: Every feature independently AI-callable
- [ ] **v2.0**: Plugin architecture with custom Skill support
- [ ] **Web GUI**: Visual operation interface
- [ ] **More AI capabilities**: AI writing, AI data analysis
- [ ] **Enterprise edition**: Private deployment + permission management

Feel free to submit requests in [Issues](https://github.com/CoderWanFeng/python-office/issues)!

---

## 📝 Documentation

- 📘 [Chinese Documentation](https://www.python4office.cn/python-office/profile/)
- 📗 [English Documentation](https://www.python4office.cn/python-office/profile/)
- 🎬 [Video Tutorials](https://www.python-office.com/video/video.html)
- 🤖 [Skills Index](./skills/README.md)
- ❓ [FAQ](https://www.python4office.cn/python-office/profile/)

---

## 🤝 Contributing

> **Maintained with Qoder**: day-to-day Issue triage, PR review, regression testing, conflict resolution and documentation / Wiki synchronization are assisted by [Qoder](https://qoder.com/); final merge decisions are confirmed by the project maintainer.

python-office is a standard open-source project: accepted contributions are reviewed and merged into the main codebase, and shipped with `pip install python-office`. The legacy `contributors/` personal-folder workflow has been removed (useful code there has been merged into the official modules). Please do **not** submit code into a personal folder — such PRs are not merged and are not packaged.

Full documentation lives in the Qoder-generated RepoWiki at [.qoder/repowiki/README.md](./.qoder/repowiki/README.md); a step-by-step contribution guide is also available at [.qoder/repowiki/zh/content/贡献指南.md](./.qoder/repowiki/zh/content/贡献指南.md).

### Step 1: Start from a valid Issue

- Every PR should be linked to a valid [Issue](https://github.com/CoderWanFeng/python-office/issues): bug fixes to a reproducible problem, new features to a concrete use case.
- Search existing issues first; if none matches, open one with:
  - **Bug**: python-office version, OS / Python version, minimal reproduction code, full traceback, expected vs. actual behavior.
  - **Feature**: use case, expected calling style, input/output examples.
- For larger changes (new modules, public API changes, new dependencies), discuss the design in the Issue first so we can agree before you write code.
- General Python learning questions and personal exercises unrelated to the python-office codebase should not be filed as issues or PRs.

### Step 2: Develop on top of `develop`

1. Fork this repository and clone it locally.
2. Create a branch from the latest `develop` branch:

   ```bash
   git checkout develop
   git pull upstream develop
   git checkout -b fix/xxx   # use fix/ for bugs, feat/ for features
   ```

3. Modify the official directories directly — **do not create a personal contribution folder**:

   | Directory | Purpose |
   |-----------|---------|
   | `office/api/` | Public API entry points; expose new methods here |
   | `office/lib/` | Implementation, grouped by domain (`excel/`, `file/`, `word/`, ...) |
   | `skills/<category>/<method>/` | Skill wrapper and `SKILL.md` for every new public method |
   | `tests/test_code/` | Unit tests; put test data under `tests/assets/` |

4. Run the relevant tests locally:

   ```bash
   python -m pytest tests/test_code/<your_test_file>.py -q
   ```

5. Push your branch and open a PR **against `develop`** (not `main`). Reference the Issue (e.g. `Fixes #123`) and describe what changed and how it was verified.

### Requirements

1. **One PR, one problem**: stay focused on the linked Issue; no unrelated changes or reformatting of untouched files.
2. **Tests are required**: add a regression test for bug fixes, and cover normal plus edge cases for new features.
3. **Comments and docs**: document parameters, return values and dependencies; for new Skills add `SKILL.md` and update `skills/README.md`.
4. **Compatibility**: do not break existing API usage; lazy-import any newly added optional dependencies inside functions.
5. **CI and review**: PRs must pass automated tests and review before being merged into `develop`.

### Contributors ✨

Thanks to everyone who makes python-office better!

<a href="https://github.com/CoderWanFeng/python-office/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=CoderWanFeng/python-office" />
</a>

---

## 🐞 Bug Reports & Suggestions

Please only submit issues related to the python-office codebase itself. We don't answer general Python learning questions.

- [GitHub Issues](https://github.com/CoderWanFeng/python-office/issues)
- [Gitee Issues](https://gitee.com/CoderWanFeng/python-office/issues)
- [AtomGit Issues](https://atomgit.com/CoderWanFeng1/python-office/issues)

---

## 💖 Sponsor

If python-office has saved you significant time, please consider supporting continued development:

- ⭐ **Star this repo** — the biggest support
- 🗣️ **Tell your friends** — word of mouth
- 💰 **WeChat tip** — see the QR code at the bottom of this README
- 🐛 **Contribute code** — submit a PR or Issue

---

## 📜 License

This project is licensed under the [Apache License 2.0](https://opensource.org/licenses/Apache-2.0).

The full license text is available in the [`LICENSE`](./LICENSE) file at the root of this repository.

---

## 🙏 Acknowledgments

- Thanks to all contributors and issue reporters
- Thanks to the [python4office](https://www.python4office.cn/) community
- Inspired by outstanding open-source projects like [Requests](https://github.com/psf/requests), [FastAPI](https://github.com/tiangolo/fastapi), [LangChain](https://github.com/langchain-ai/langchain)
- Built with ❤️ in China

---

## ⭐ Star History

[![Stargazers over time](https://api.star-history.com/svg?repos=CoderWanFeng/python-office&type=Date)](https://star-history.com/#CoderWanFeng/python-office&Date)

---

## 📌 Contact the Author

<p align="center">
    <a target="_blank" href='https://www.python4office.cn/wechat-qrcode/'>
    <img src="https://raw.atomgit.com/user-images/assets/5027920/c52fb12c-7cb7-4684-8a3e-020a4bec8888/f0501b73cd57eba391ab4fc5a6654669.jpg" width="60%"/>
    </a>
</p>

<p align="center">
    👉 <a target="_blank" href='https://www.python4office.cn/wechat-group/'>Join the open-source community</a> ·
    <a target="_blank" href='https://www.python4office.cn/wechat-qrcode/'>WeChat the author</a> 👈
</p>

---

<p align="center">
  <sub>If this project helps you, a ⭐ Star is the best encouragement!</sub>
</p>

