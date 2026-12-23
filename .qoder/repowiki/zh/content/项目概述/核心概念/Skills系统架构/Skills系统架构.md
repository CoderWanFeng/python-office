# Skills系统架构

<cite>
**本文引用的文件**   
- [skills/README.md](file://skills/README.md)
- [skills/__init__.py](file://skills/__init__.py)
- [office/__init__.py](file://office/__init__.py)
- [office/cli/main.py](file://office/cli/main.py)
- [office/cli/commands.py](file://office/cli/commands.py)
- [tests/test_code/test_skills_imports.py](file://tests/test_code/test_skills_imports.py)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构与定位](#项目结构与定位)
3. [核心组件总览](#核心组件总览)
4. [Skills与传统API的区别与适用场景](#skills与传统api的区别与适用场景)
5. [SKILL.md文档规范与AI自动识别机制](#skillmd文档规范与ai自动识别机制)
6. [分类目录组织结构与命名约定](#分类目录组织结构与命名约定)
7. [插件化设计：模块注册、依赖管理与版本控制](#插件化设计模块注册依赖管理与版本控制)
8. [创建新Skill的完整指南](#创建新skill的完整指南)
9. [与核心库的集成方式](#与核心库的集成方式)
10. [通过命令行和GUI调用Skills](#通过命令行和gui调用skills)
11. [依赖关系分析](#依赖关系分析)
12. [性能与可维护性建议](#性能与可维护性建议)
13. [故障排查](#故障排查)
14. [结论](#结论)

## 简介
Python-Office 的 Skills 系统把库中的办公自动化能力拆成“细粒度、可独立导入、可被 AI 工具自动识别”的技能单元。每个 Skill 是一个独立子目录，包含暴露接口的 `__init__.py` 和面向 AI 工具的 `SKILL.md` 文档。传统 API 层则继续服务 Python 开发者，提供稳定、聚合、带兼容性处理的方法入口。两者互补：API 强调稳定性与兼容性，Skills 强调可发现性、可组合性与 AI 友好性。

## 项目结构与定位
Skills 位于仓库根目录下的 `skills/` 目录中，按业务领域划分为多个分类目录，例如 Excel、PDF、Word、图片、视频、文件管理、工具类、微信自动化等。每个分类目录下再按具体功能建立子目录，形成“分类 → 技能”的两级结构。

```mermaid
graph TB
ROOT["skills/"] --> EXCEL["excel/"]
ROOT --> FILE["file/"]
ROOT --> IMAGE["image/"]
ROOT --> PDF["pdf/"]
ROOT --> WORD["word/"]
ROOT --> PPT["ppt/"]
ROOT --> VIDEO["video/"]
ROOT --> TOOLS["tools/"]
ROOT --> WECHAT["wechat/"]
ROOT --> OCR["ocr/"]
ROOT --> FINANCE["finance/"]
ROOT --> MARKDOWN["markdown/"]
ROOT --> WEB["web/"]
ROOT --> RUIMING["ruiming/"]
```

图表来源
- [skills/README.md:1-293](file://skills/README.md#L1-L293)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:26-67](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L26-L67)

章节来源
- [skills/README.md:1-293](file://skills/README.md#L1-L293)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:26-67](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L26-L67)

## 核心组件总览
- **Skills 包入口**：`skills/__init__.py` 提供模块级说明，实际使用以 `from skills.<category> import <skill>` 为主。
- **分类索引**：`skills/README.md` 汇总所有分类与 Skill 列表，并给出标准目录结构和调用示例。
- **核心库懒加载**：`office/__init__.py` 实现按需懒加载各 API 模块，避免一次性引入重型依赖。
- **CLI 命令注册表**：`office/cli/commands.py` 声明式注册 `po` 命令及其参数；`office/cli/main.py` 负责解析参数、延迟导入、平台守卫与结果输出。
- **测试保障**：`tests/test_code/test_skills_imports.py` 校验每个分类模块都导出可调用的函数集合。

章节来源
- [skills/__init__.py:1-17](file://skills/__init__.py#L1-L17)
- [skills/README.md:1-293](file://skills/README.md#L1-L293)
- [office/__init__.py:1-66](file://office/__init__.py#L1-L66)
- [office/cli/commands.py:1-581](file://office/cli/commands.py#L1-L581)
- [office/cli/main.py:1-164](file://office/cli/main.py#L1-L164)
- [tests/test_code/test_skills_imports.py:1-40](file://tests/test_code/test_skills_imports.py#L1-L40)

## Skills与传统API的区别与适用场景
- **API 层（office.api.*）**
  - 面向 Python 开发者，提供稳定的函数接口。
  - 承担兼容性处理、参数映射、错误提示、第三方库封装等职责。
  - 适合在脚本、程序、自动化任务中直接调用。
- **Skills 层（skills.*）**
  - 面向 AI 工具与用户，强调“可被发现、可被理解、可被组合”。
  - 每个 Skill 是薄封装，通常只暴露一个函数，并通过 `SKILL.md` 描述触发条件、参数、返回值与示例。
  - 适合由 Codex、Claude、Cursor 等 AI 工具根据自然语言意图自动选择并调用。

典型差异对比：
| 维度 | API 层 | Skills 层 |
|---|---|---|
| 主要使用者 | Python 开发者 | AI 工具与终端用户 |
| 组织方式 | 按业务域聚合方法 | 按细粒度功能拆分 Skill |
| 文档形态 | 代码注释、API 参考文档 | `SKILL.md` 结构化文档 |
| 可组合性 | 函数自由组合 | 每个 Skill 可单独导入、单独运行 |
| 可发现性 | 需要知道函数名 | AI 通过 `SKILL.md` 自动识别 |

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:19-25](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L19-L25)

## SKILL.md文档规范与AI自动识别机制
每个 Skill 目录必须包含 `SKILL.md`，用于向 AI 工具描述该技能的用途、参数、返回值、示例和注意事项。典型字段包括：
- 名称与功能描述
- 所属分类路径
- 调用方式
- 参数说明表格
- 返回值类型与含义
- 使用示例
- 原始函数引用

AI 工具读取 `SKILL.md` 后，可以：
1. 从 `description` 或标题判断是否匹配用户意图。
2. 从参数表格推断必填项、默认值与类型。
3. 从调用示例生成可直接运行的 Python 代码。
4. 通过“原始函数”字段回溯到 `office.api.*` 的真实实现。

```mermaid
flowchart TD
Start["AI 工具接收用户指令"] --> ReadMD["扫描 skills/<category>/<skill>/SKILL.md"]
ReadMD --> Match{"描述是否匹配意图？"}
Match --> |否| NextSkill["尝试下一个 Skill"]
Match --> |是| ParseParams["解析参数表格与示例"]
ParseParams --> GenerateCode["生成调用代码"]
GenerateCode --> CallSkill["执行 from skills.<category> import <skill>"]
CallSkill --> End["返回结果或错误信息"]
```

图表来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)

## 分类目录组织结构与命名约定
Skills 系统目前覆盖 13 个以上分类，常见分类包括：
- Excel：数据生成、合并拆分、查询统计、格式转换
- File：批量重命名、搜索、分组、导出文件列表
- Image：压缩、水印、下载、词云、二维码、风格转换
- PDF：合并、拆分、加密解密、转 Word/图片、加水印
- Word：doc/docx 互转、转 PDF、合并、提取图片
- PPT：转 PDF、转图片、合并
- Video：转音频、语音转文本、剪辑合成、加水印
- Tools：翻译、二维码、密码、天气、网络测速、URL 转 IP
- WeChat：发消息、群发、定时发送、关键词聊天、机器人
- OCR：发票识别等
- Finance：金融计算
- Markdown：Excel 转 Markdown
- Web：网页转电子书
- Ruiming：测试与标注相关工具

标准目录结构：
```
skills/<category>/<skill_name>/
├── SKILL.md       # AI 可读文档
└── __init__.py    # 暴露 Skill 接口
```

命名约定：
- 分类目录使用小写英文单词，如 `excel`、`pdf`、`wechat`。
- Skill 目录使用小写英文单词或短横线风格，如 `fake2excel`、`add_watermark`。
- `__init__.py` 中通过 `__all__` 明确暴露函数名，便于测试与静态检查。
- `SKILL.md` 使用统一模板，保证 AI 工具可一致解析。

章节来源
- [skills/README.md:259-293](file://skills/README.md#L259-L293)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:61-67](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L61-L67)

## 插件化设计：模块注册、依赖管理与版本控制
### 模块注册机制
CLI 层采用声明式注册表，将 `po` 命令与 `office.api.*` 模块解耦：
- `office/cli/commands.py` 定义 `MODULES`，每个模块条目包含：
  - `module`：延迟导入的目标模块路径
  - `help`：帮助文本
  - `platforms`：平台限制
  - `commands`：子命令及参数定义
- `office/cli/main.py` 根据注册表构建 argparse 解析器，并在分发时延迟导入目标模块。

这种设计让 CLI 的帮助构建过程零依赖，只有真正执行命令时才导入对应 API 模块。

### 依赖管理
- 核心库通过 `office/__init__.py` 实现懒加载，首次访问 `office.pdf`、`office.excel` 等属性时才导入对应模块。
- Skills 层通常是薄封装，直接 `from office.api.<domain> import <function>`，不重复实现逻辑。
- 重型依赖（如 OCR、视频处理）可通过按需导入减少安装成本。

### 版本控制
- 版本号由 `office/__init__.py` 暴露，CLI 通过 `importlib.metadata.version("python-office")` 或 `office.__version__` 获取。
- Skills 本身没有独立版本字段，但可通过 Git 提交记录、`SKILL.md` 变更记录与 `skills/README.md` 索引进行演进追踪。

```mermaid
sequenceDiagram
participant User as "用户"
participant CLI as "office/cli/main.py"
participant Registry as "office/cli/commands.py"
participant API as "office.api.*"
participant Skill as "skills.<category>"
User->>CLI : 执行 po <module> <command> --args
CLI->>Registry : 读取 MODULES 构建解析器
CLI->>CLI : 解析参数并校验平台
CLI->>API : 延迟导入目标模块
CLI->>API : 调用函数并返回结果
Note over CLI,API : Skills 作为薄封装，通常直接复用 API
```

图表来源
- [office/cli/main.py:76-164](file://office/cli/main.py#L76-L164)
- [office/cli/commands.py:1-581](file://office/cli/commands.py#L1-L581)
- [office/__init__.py:7-39](file://office/__init__.py#L7-L39)

章节来源
- [office/cli/commands.py:1-581](file://office/cli/commands.py#L1-L581)
- [office/cli/main.py:1-164](file://office/cli/main.py#L1-L164)
- [office/__init__.py:1-66](file://office/__init__.py#L1-L66)

## 创建新Skill的完整指南
### 步骤概览
1. 在 `skills/<category>/` 下创建新 Skill 目录，例如 `skills/image/my_new_skill/`。
2. 编写 `__init__.py`，从 `office.api.<domain>` 导入真实函数并暴露给外部。
3. 编写 `SKILL.md`，包含名称、描述、参数、返回值、示例与原始函数。
4. 如需 CLI 支持，在 `office/cli/commands.py` 的 `MODULES` 中添加命令。
5. 在 `examples/` 中添加使用示例。
6. 更新 `skills/README.md` 索引。
7. 提交 PR 并补充测试。

```mermaid
flowchart TD
A["创建 skills/<category>/<skill_name>/ 目录"] --> B["编写 __init__.py 暴露接口"]
B --> C["编写 SKILL.md 文档"]
C --> D{"是否需要 CLI 支持？"}
D --> |是| E["在 commands.py 添加 MODULES 条目"]
D --> |否| F["跳过 CLI 注册"]
E --> G["在 examples/ 添加使用示例"]
F --> G
G --> H["更新 skills/README.md 索引"]
H --> I["提交 PR 并补充测试"]
```

图表来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)
- [office/cli/commands.py:27-581](file://office/cli/commands.py#L27-L581)

### 代码模板与文档规范
- `__init__.py` 模板要点：
  - 简短模块说明
  - 从 `office.api.<domain>` 导入函数
  - 通过 `__all__` 暴露函数名
- `SKILL.md` 模板要点：
  - YAML front matter：`name`、`description`
  - 功能描述与所属分类
  - 调用方式与参数表格
  - 返回值与使用示例
  - 原始函数引用

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)

## 与核心库的集成方式
Skills 层对核心库的集成遵循“薄封装 + 强文档”原则：
- `skills/<category>/<skill_name>/__init__.py` 通常只做一次导入，例如 `from office.api.excel import fake2excel`。
- 业务逻辑集中在 `office.api.*`，Skills 层不重复实现。
- `SKILL.md` 明确指向原始函数，便于 AI 工具与开发者溯源。

```mermaid
graph LR
SkillInit["skills/<category>/<skill_name>/__init__.py"] --> APIImport["from office.api.<domain> import <function>"]
APIImport --> APIModule["office.api.<domain>"]
APIModule --> ThirdParty["第三方库封装"]
SKILLMD["SKILL.md"] --> OriginalRef["原始函数引用"]
OriginalRef --> APIModule
```

图表来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/fake2excel/SKILL.md:59-62](file://skills/excel/fake2excel/SKILL.md#L59-L62)

章节来源
- [skills/README.md:259-272](file://skills/README.md#L259-L272)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-150](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L150)

## 通过命令行和GUI调用Skills
### 命令行调用
`po` 命令通过 `office/cli/main.py` 启动，使用 `office/cli/commands.py` 的声明式注册表构建子命令。典型用法：
- `po pdf pdf2docx input.pdf output.docx`
- `po excel fake2excel --columns name phone --rows 100`
- `po image add_watermark test.png python-office`

CLI 特性：
- 延迟导入：只在分发时导入目标模块，避免污染 stdout。
- 平台守卫：Windows-only 模块在非 Windows 平台给出清晰错误。
- JSON 输出：`--json` 模式返回机器可读状态行。
- 参数过滤：使用 `inspect.signature` 过滤多余参数，确保只传入 API 函数接受的形参。

```mermaid
sequenceDiagram
participant Shell as "Shell"
participant Main as "office/cli/main.py"
participant Commands as "office/cli/commands.py"
participant API as "office.api.*"
Shell->>Main : po <module> <command> --args
Main->>Commands : build_parser(MODULES)
Main->>Main : parse_args()
Main->>Main : dispatch(module, command, args)
Main->>API : import_module(module_path)
Main->>API : func(**kwargs)
Main-->>Shell : emit_result(result)
```

图表来源
- [office/cli/main.py:76-164](file://office/cli/main.py#L76-L164)
- [office/cli/commands.py:27-581](file://office/cli/commands.py#L27-L581)

### GUI界面调用
GUI 部分并非 Skills 系统的直接入口，而是基于 PyQt/PySide 或其他 UI 框架的应用。当前仓库中的 GUI 示例更多展示窗口架构、主题、组件与业务集成，而不是直接绑定 Skills 目录。若要在 GUI 中调用 Skills，推荐：
- 在 GUI 控制器中调用 `skills.<category>.<skill>` 或 `office.api.<domain>.<function>`。
- 将 `SKILL.md` 中的参数映射为表单字段。
- 将 `SKILL.md` 中的示例作为默认配置或帮助文案。

章节来源
- [office/cli/main.py:1-164](file://office/cli/main.py#L1-L164)
- [office/cli/commands.py:1-581](file://office/cli/commands.py#L1-L581)

## 依赖关系分析
```mermaid
graph TB
SkillsRoot["skills/"] --> CategoryModules["各分类模块"]
CategoryModules --> SkillPackages["每个 Skill 包"]
SkillPackages --> InitFiles["__init__.py"]
InitFiles --> OfficeAPI["office.api.*"]
OfficeAPI --> CoreLibs["核心库与第三方依赖"]
CLIMain["office/cli/main.py"] --> CLICommands["office/cli/commands.py"]
CLICommands --> OfficeAPI
OfficeInit["office/__init__.py"] --> LazyLoad["懒加载 office.api.*"]
```

图表来源
- [skills/__init__.py:1-17](file://skills/__init__.py#L1-L17)
- [office/__init__.py:7-39](file://office/__init__.py#L7-L39)
- [office/cli/main.py:76-164](file://office/cli/main.py#L76-L164)
- [office/cli/commands.py:27-581](file://office/cli/commands.py#L27-L581)

章节来源
- [office/__init__.py:1-66](file://office/__init__.py#L1-L66)
- [office/cli/commands.py:1-581](file://office/cli/commands.py#L1-L581)
- [office/cli/main.py:1-164](file://office/cli/main.py#L1-L164)

## 性能与可维护性建议
- 保持 Skills 层薄封装，避免重复实现逻辑，降低维护成本。
- 使用 `SKILL.md` 统一模板，提升 AI 工具识别准确率。
- 在 `office/api/*` 中集中处理兼容性与错误提示，Skills 层专注语义表达。
- CLI 注册表保持声明式结构，新增命令只需修改 `commands.py`。
- 通过懒加载减少首次导入开销，避免一次性引入重型依赖。
- 为每个分类模块编写导入测试，确保 `__all__` 暴露的函数均可调用。

[本节为通用建议，不直接分析具体文件]

## 故障排查
常见问题与解决思路：
- Skill 导入失败：确认已安装对应子库，例如 `popdf`、`povideo` 等。
- Windows 专用 Skill 不可用：wechat、word、ppt 分类下的 Skill 仅在 Windows 上可用。
- CLI 报错“command not found”：检查 `commands.py` 是否注册了对应模块与命令。
- CLI 报错平台不符：检查 `platforms` 字段是否与当前系统匹配。
- AI 工具无法识别 Skill：检查 `SKILL.md` 是否包含 `name`、`description`、参数表格与示例。

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-150](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L150)
- [office/cli/main.py:117-137](file://office/cli/main.py#L117-L137)

## 结论
Python-Office 的 Skills 系统通过“细粒度 Skill + 标准化 SKILL.md + 薄封装 + 声明式 CLI 注册”实现了面向 AI 工具的可发现、可组合、可维护的办公自动化能力。与传统 API 相比，Skills 更强调语义表达与自动识别；与传统 CLI 相比，Skills 更强调文档驱动与 AI 友好。未来可在以下方向持续优化：
- 扩展更多分类与 Skill，覆盖更广泛的办公场景。
- 增强 `SKILL.md` 的结构化字段，提升 AI 工具解析精度。
- 完善 GUI 与 Skills 的映射关系，提供更直观的交互体验。
- 引入版本化与变更日志，便于团队协作与贡献者协作。

[本节为总结性内容，不直接分析具体文件]