# Skills系统架构

<cite>
**本文引用的文件**   
- [skills/README.md](file://skills/README.md)
- [skills/__init__.py](file://skills/__init__.py)
- [skills/excel/__init__.py](file://skills/excel/__init__.py)
- [skills/file/__init__.py](file://skills/file/__init__.py)
- [skills/image/__init__.py](file://skills/image/__init__.py)
- [skills/pdf/__init__.py](file://skills/pdf/__init__.py)
- [skills/ppt/__init__.py](file://skills/ppt/__init__.py)
- [skills/video/__init__.py](file://skills/video/__init__.py)
- [skills/wechat/__init__.py](file://skills/wechat/__init__.py)
- [skills/word/__init__.py](file://skills/word/__init__.py)
- [skills/excel/fake2excel/__init__.py](file://skills/excel/fake2excel/__init__.py)
- [skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- [skills/pdf/add_watermark/__init__.py](file://skills/pdf/add_watermark/__init__.py)
- [skills/pdf/add_watermark/SKILL.md](file://skills/pdf/add_watermark/SKILL.md)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/pdf.py](file://office/api/pdf.py)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与可维护性](#性能与可维护性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：SKILL.md规范与自定义Skill开发指南](#附录skillmd规范与自定义skill开发指南)

## 简介
Skills系统是将python-office库的众多方法封装为独立、可单独导入的“技能（Skill）”的体系。每个Skill是一个独立子目录，包含暴露接口的`__init__.py`和面向AI工具可读的`SKILL.md`文档。该设计使传统Python开发者可通过API层调用，同时让AI工具通过读取SKILL.md自动识别并调用对应Skill，形成“API面向人，Skills面向AI”的双通道能力。

## 项目结构
Skills目录采用“分类目录 + 具体Skill子目录”的组织方式。每个分类目录下有一个聚合`__init__.py`，统一导出该分类下的所有Skill函数；每个具体Skill子目录包含：
- `__init__.py`：薄封装，从`office.api.*`导入真实实现，再向上暴露
- `SKILL.md`：标准化文档，描述功能、参数、返回值、示例、注意事项等

```mermaid
graph TB
subgraph "Skills根"
S_ROOT["skills/"]
end
S_ROOT --> EXCEL["excel/"]
S_ROOT --> FILE["file/"]
S_ROOT --> IMAGE["image/"]
S_ROOT --> PDF["pdf/"]
S_ROOT --> PPT["ppt/"]
S_ROOT --> VIDEO["video/"]
S_ROOT --> WECHAT["wechat/"]
S_ROOT --> WORD["word/"]
S_ROOT --> TOOLS["tools/"]
S_ROOT --> OCR["ocr/"]
S_ROOT --> FINANCE["finance/"]
S_ROOT --> MARKDOWN["markdown/"]
S_ROOT --> WEB["web/"]
S_ROOT --> RUIMING["ruiming/"]
```

图表来源
- [skills/README.md:1-23](file://skills/README.md#L1-L23)

章节来源
- [skills/README.md:1-23](file://skills/README.md#L1-L23)

## 核心组件
- 分类聚合包：如`skills/excel/__init__.py`、`skills/pdf/__init__.py`等，负责将本分类下各Skill函数集中导出，便于`from skills.<category> import <func>`使用。
- Skill实现包：如`skills/excel/fake2excel/__init__.py`，仅做薄封装，从`office.api.excel.fake2excel`导入真实逻辑，保证Skill与API解耦。
- SKILL.md：每个Skill的标准化文档，供AI工具解析触发条件、参数、返回值与示例。
- API层：`office/api/*`提供真实业务实现，Skills作为其稳定对外接口。

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/api/pdf.py:1-200](file://office/api/pdf.py#L1-L200)

## 架构总览
Skills系统整体由三层构成：
- 调用方：用户脚本或AI工具
- Skills层：按分类组织，提供稳定、细粒度的函数入口
- API层：真实实现，可能依赖第三方库（如popdf、poexcel）

```mermaid
graph TB
U["调用方<br/>用户脚本/AI工具"] --> SKILLS["Skills层<br/>skills/<category>/<skill>/"]
SKILLS --> API["API层<br/>office/api/*"]
API --> LIBS["第三方库<br/>popdf / poexcel / ..."]
```

图表来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)

## 详细组件分析

### 分类聚合包与职责划分
- Excel处理：数据模拟、合并拆分、格式转换、统计与差异对比等
- 文件管理：批量重命名、搜索、分组、输出列表到Excel等
- 图像处理：压缩、转GIF、水印、卡通化、下载、词云、铅笔风、二维码解码等
- PDF处理：转换、拆分、加密解密、水印、合并、删除页面等
- PPT处理：转PDF、转图片、合并
- 视频处理：音视频转换、剪辑、字幕提取等
- 微信自动化：发消息、定时发送、群发、接收消息、关键词聊天、智能聊天等
- Word处理：doc/docx互转、转PDF、合并、提取图片等
- 其他分类：OCR、金融计算、Markdown、网页、测试API等

章节来源
- [skills/README.md:53-256](file://skills/README.md#L53-L256)

### __init__.py组织模式
- 分类级`__init__.py`：集中import各Skill函数，并通过`__all__`明确对外暴露集合，确保IDE提示与静态检查友好。
- Skill级`__init__.py`：仅从`office.api.*`导入真实实现，不引入额外逻辑，保持薄封装与高内聚。

```mermaid
classDiagram
class ExcelPackage {
"+fake2excel()"
"+merge2excel()"
"+sheet2excel()"
"+merge2sheet()"
"+find_excel_data()"
"+split_excel_by_column()"
"+excel2pdf()"
"+excel_diff()"
"+excel_dedupe()"
"+excel_column_stats()"
"+excel2json()"
"+excel2csv()"
}
class Fake2excelSkill {
"+fake2excel()"
}
class ExcelAPI {
"+fake2excel(columns, rows, path, language)"
"+merge2excel(dir_path, output_file)"
"+sheet2excel(file_path, output_path)"
"+merge2sheet(dir_path, output_sheet_name, output_excel_name)"
"+find_excel_data(search_key, target_dir)"
"+split_excel_by_column(filepath, column, worksheet_name)"
"+excel2pdf(excel_path, pdf_path, sheet_id)"
}
ExcelPackage --> Fake2excelSkill : "导入"
Fake2excelSkill --> ExcelAPI : "薄封装调用"
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [office/api/excel.py:39-170](file://office/api/excel.py#L39-L170)

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [office/api/excel.py:39-170](file://office/api/excel.py#L39-L170)

### SKILL.md文档规范
每个Skill的`SKILL.md`通常包含：
- 元信息：name、description（用于AI触发）
- 功能描述：用途与适用场景
- 所属分类：路径定位
- 调用方式：标准导入与调用示例
- 参数说明：名称、类型、是否必填、默认值、含义
- 返回值：返回类型与含义
- 使用示例：可直接运行的代码片段
- 原始函数：指向`office.api.*`中的真实函数

以两个典型Skill为例：
- fake2excel：生成Excel模拟数据，支持列名、行数、语言等参数
- add_watermark（PDF交互加水印）：无参交互模式

章节来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)

### 与传统API的区别
- API层（`office/api/*`）：直接对接底层第三方库，参数较多且版本演进时可能变更，适合传统Python开发者。
- Skills层：对API进行稳定封装，并提供统一的SKILL.md文档，便于AI工具自动识别与调用。两者功能等价，但Skills更强调“可发现性”和“可解释性”。

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)

### 扩展机制与自定义Skill开发指南
新增一个Skill的标准流程：
1. 在`skills/<category>/`下创建新子目录，命名为Skill名
2. 编写`__init__.py`：从`office.api.<category>`导入真实函数并暴露
3. 编写`SKILL.md`：按规范填写元信息、参数、返回值、示例等
4. 在`office/api/<category>.py`中实现或完善对应API函数
5. 在`examples/`中添加使用示例
6. 更新`skills/README.md`索引
7. 提交PR

```mermaid
flowchart TD
A["创建目录<br/>skills/<category>/<skill>/"] --> B["编写__init__.py<br/>从office.api.*导入"]
B --> C["编写SKILL.md<br/>描述触发与参数"]
C --> D["在office/api/*实现API"]
D --> E["添加examples示例"]
E --> F["更新skills/README.md索引"]
F --> G["提交PR"]
```

图表来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)

### 数据流与调用序列（以PDF加水印为例）
```mermaid
sequenceDiagram
participant User as "调用方"
participant Skill as "skills/pdf/add_watermark/__init__.py"
participant API as "office/api/pdf.py"
participant Lib as "popdf"
User->>Skill : 调用add_watermark()
Skill->>API : 转发至office.api.pdf.add_watermark
API->>Lib : 调用popdf相关能力
Lib-->>API : 完成处理
API-->>Skill : 返回结果
Skill-->>User : 返回None/结果
```

图表来源
- [skills/pdf/add_watermark/__init__.py:1-6](file://skills/pdf/add_watermark/__init__.py#L1-L6)
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)

章节来源
- [skills/pdf/add_watermark/__init__.py:1-6](file://skills/pdf/add_watermark/__init__.py#L1-L6)
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)

## 依赖关系分析
- Skills层对API层单向依赖，避免反向耦合
- API层依赖第三方库（如popdf、poexcel），Skills层不直接依赖这些库
- 分类聚合包通过`__all__`显式声明对外接口，提升可维护性与可测试性

```mermaid
graph LR
SKILLS_EXCEL["skills/excel/__init__.py"] --> API_EXCEL["office/api/excel.py"]
SKILLS_PDF["skills/pdf/__init__.py"] --> API_PDF["office/api/pdf.py"]
API_EXCEL --> POEXCEL["poexcel"]
API_PDF --> POPDF["popdf"]
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)
- [office/api/excel.py:36-58](file://office/api/excel.py#L36-L58)
- [office/api/pdf.py:42-88](file://office/api/pdf.py#L42-L88)

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)
- [office/api/excel.py:36-58](file://office/api/excel.py#L36-L58)
- [office/api/pdf.py:42-88](file://office/api/pdf.py#L42-L88)

## 性能与可维护性
- 薄封装策略：Skills层只做导入与转发，不引入额外计算开销
- 按需导入：分类聚合包仅在需要时加载对应Skill，减少冷启动成本
- 文档驱动：SKILL.md规范化降低理解与维护成本，利于AI工具集成
- 向后兼容：API层对旧参数进行映射与弃用警告，保障平滑升级

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 导入失败：确认已安装对应子库（例如popdf、poexcel）
- 平台限制：部分Skill（如微信、Word、PPT）仅在Windows可用
- 参数弃用：注意API层对旧参数的DeprecationWarning，迁移到新参数
- AI无法识别：检查SKILL.md的name/description与参数说明是否完整

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-149](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L149)
- [office/api/pdf.py:68-88](file://office/api/pdf.py#L68-L88)

## 结论
Skills系统通过“分类目录+薄封装+标准化文档”的设计，既保持了API层的灵活与强大，又为AI工具提供了稳定、可发现的调用入口。13个分类覆盖办公自动化常见场景，配合SKILL.md规范与清晰的扩展流程，使得团队可以高效地沉淀、复用与演进能力。

[本节为总结性内容，不直接分析具体文件]

## 附录：SKILL.md规范与自定义Skill开发指南

### SKILL.md字段约定
- name：Skill唯一标识
- description：触发描述，帮助AI匹配意图
- 功能描述：用途与适用场景
- 所属分类：目录路径
- 调用方式：标准导入与调用示例
- 参数说明：名称、类型、是否必填、默认值、含义
- 返回值：类型与含义
- 使用示例：可直接运行
- 原始函数：指向`office.api.*`的真实函数

章节来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)

### 快速上手：从零创建一个Skill
- 步骤一：在`skills/<category>/`下新建目录，例如`skills/tools/mytool/`
- 步骤二：编写`__init__.py`，从`office.api.tools`导入你的函数并暴露
- 步骤三：编写`SKILL.md`，按规范填写触发词、参数、示例
- 步骤四：在`office/api/tools.py`中实现函数逻辑
- 步骤五：在`examples/`中添加示例脚本
- 步骤六：更新`skills/README.md`索引
- 步骤七：提交PR并等待审查

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)