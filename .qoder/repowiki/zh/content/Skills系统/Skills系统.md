# Skills系统

<cite>
**本文引用的文件**   
- [skills/README.md](file://skills/README.md)
- [skills/__init__.py](file://skills/__init__.py)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md)
- [office/api/pdf.py](file://office/api/pdf.py)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/image.py](file://office/api/image.py)
- [office/api/wechat.py](file://office/api/wechat.py)
- [skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- [skills/pdf/merge2pdf/SKILL.md](file://skills/pdf/merge2pdf/SKILL.md)
- [skills/image/add_watermark/SKILL.md](file://skills/image/add_watermark/SKILL.md)
- [skills/wechat/send_message/SKILL.md](file://skills/wechat/send_message/SKILL.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与导入优化](#性能与导入优化)
8. [故障排查](#故障排查)
9. [结论](#结论)
10. [附录：SKILL.md规范与新增Skill指南](#附录skillmd规范与新增skill指南)

## 简介
Python-Office 的 Skills 系统将库的方法封装为独立可导入的技能模块，每个 Skill 是一个子目录，包含 `__init__.py`（暴露接口）和 `SKILL.md`（AI 可读文档）。该设计使 AI 工具（如 Codex、Claude、Cursor 等）能够自动识别用户意图并调用正确的 Skill。Skills 系统与 API 聚合层互补：API 面向传统 Python 开发者，Skills 面向 AI 工具用户。

**章节来源**
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:19-21](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L19-L21)
- [skills/README.md:1-6](file://skills/README.md#L1-L6)

## 项目结构
Skills 根目录提供统一入口与索引说明；每个分类目录下按“技能名”组织子目录，内部遵循统一的 SKILL.md + __init__.py 结构。

```mermaid
graph TB
ROOT["skills/"] --> EXCEL["excel/ (12)"]
ROOT --> FILE["file/ (10)"]
ROOT --> IMAGE["image/ (9)"]
ROOT --> PDF["pdf/ (13)"]
ROOT --> WECHAT["wechat/ (7)"]
ROOT --> WORD["word/ (5)"]
ROOT --> PPT["ppt/ (3)"]
ROOT --> VIDEO["video/ (5)"]
ROOT --> TOOLS["tools/ (10)"]
ROOT --> OCR["ocr/ (1)"]
ROOT --> FINANCE["finance/ (1)"]
ROOT --> MARKDOWN["markdown/ (1)"]
ROOT --> WEB["web/ (1)"]
ROOT --> RUIMING["ruiming/ (3)"]
```

图表来源
- [skills/README.md:275-293](file://skills/README.md#L275-L293)

**章节来源**
- [skills/README.md:259-293](file://skills/README.md#L259-L293)

## 核心组件
- skills 包入口：提供使用说明与示例路径，便于直接导入任意 Skill。
- 各分类下的 Skill 子目录：每个 Skill 暴露一个或多个函数，并通过 SKILL.md 描述触发条件、参数、返回值与示例。
- 与 office.api 的关系：Skill 是对 office.api 的薄封装，功能等价，额外提供独立导入与标准化文档。

**章节来源**
- [skills/__init__.py:1-16](file://skills/__init__.py#L1-L16)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-149](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L149)

## 架构总览
Skills 系统位于应用层之上，作为 AI 工具友好的能力集合；底层通过 office.api 聚合第三方库或业务逻辑。典型调用链：用户/AI → skills.<category>.<skill> → office.api.<module>.<function> → 第三方库/业务实现。

```mermaid
graph TB
subgraph "调用方"
USER["用户 / AI 工具"]
end
subgraph "Skills 层"
S_EXCEL["skills.excel.*"]
S_PDF["skills.pdf.*"]
S_IMAGE["skills.image.*"]
S_WECHAT["skills.wechat.*"]
end
subgraph "API 聚合层"
A_EXCEL["office.api.excel"]
A_PDF["office.api.pdf"]
A_IMAGE["office.api.image"]
A_WECHAT["office.api.wechat"]
end
subgraph "第三方/业务实现"
LIBS["popdf / pdf2docx / PIL / wxauto 等"]
end
USER --> S_EXCEL
USER --> S_PDF
USER --> S_IMAGE
USER --> S_WECHAT
S_EXCEL --> A_EXCEL
S_PDF --> A_PDF
S_IMAGE --> A_IMAGE
S_WECHAT --> A_WECHAT
A_EXCEL --> LIBS
A_PDF --> LIBS
A_IMAGE --> LIBS
A_WECHAT --> LIBS
```

图表来源
- [office/api/pdf.py](file://office/api/pdf.py)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/image.py](file://office/api/image.py)
- [office/api/wechat.py](file://office/api/wechat.py)

## 详细组件分析

### Excel 类 Skill（12个）
- 覆盖场景：模拟数据生成、合并/拆分 sheet、导出 PDF、列统计、去重、差异对比、查询数据等。
- 典型代表：fake2excel（模拟数据）、merge2excel/sheet2excel（合并/拆分）、excel_column_stats（列统计）、excel_dedupe（去重）、excel_diff（差异对比）、find_excel_data（内容检索）、split_excel_by_column（按列拆分）、excel2pdf（转PDF）。
- 使用方式：`from skills.excel import <skill>` 后直接调用。

```mermaid
sequenceDiagram
participant U as "调用方"
participant S as "skills.excel.fake2excel"
participant API as "office.api.excel.fake2excel"
participant LIB as "第三方Excel库"
U->>S : 调用 fake2excel(columns, rows, path, language)
S->>API : 转发参数
API->>LIB : 创建/写入Excel
LIB-->>API : 完成
API-->>S : None
S-->>U : None
```

图表来源
- [office/api/excel.py](file://office/api/excel.py)

**章节来源**
- [skills/README.md:53-70](file://skills/README.md#L53-L70)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)

### PDF 类 Skill（13个）
- 覆盖场景：PDF 转 Word/图片、文本转 PDF、拆分/合并、加密/解密、添加文本/图片水印、删除页面等。
- 典型代表：pdf2docx、pdf2imgs、txt2pdf、split4pdf、encrypt4pdf、decrypt4pdf、add_text_watermark、merge2pdf、del4pdf、add_img_water、add_watermark、add_mark、add_watermark_by_parameters。
- 调用流程：skills.pdf.<skill> → office.api.pdf.<function> → popdf/pdf2docx 等第三方库。

```mermaid
sequenceDiagram
participant U as "调用方"
participant S as "skills.pdf.merge2pdf"
participant API as "office.api.pdf.merge2pdf"
participant LIB as "popdf/pdf2docx"
U->>S : merge2pdf(input_file_list, output_file)
S->>API : 转发参数
API->>LIB : 执行合并
LIB-->>API : 成功
API-->>S : None
S-->>U : None
```

图表来源
- [office/api/pdf.py](file://office/api/pdf.py)
- [skills/pdf/merge2pdf/SKILL.md:1-59](file://skills/pdf/merge2pdf/SKILL.md#L1-L59)

**章节来源**
- [skills/README.md:148-165](file://skills/README.md#L148-L165)
- [skills/pdf/merge2pdf/SKILL.md:1-59](file://skills/pdf/merge2pdf/SKILL.md#L1-L59)

### Image 类 Skill（9个）
- 覆盖场景：压缩、GIF 转换、加水印/去水印、下载图片、词云、铅笔画、二维码解码等。
- 典型代表：compress_image、image2gif、add_watermark、img2Cartoon、down4img、txt2wordcloud、pencil4img、decode_qrcode、del_watermark。
- 调用流程：skills.image.<skill> → office.api.image.<function> → PIL/OpenCV 等。

```mermaid
sequenceDiagram
participant U as "调用方"
participant S as "skills.image.add_watermark"
participant API as "office.api.image.add_watermark"
participant LIB as "PIL/OpenCV"
U->>S : add_watermark(file, mark, ...)
S->>API : 转发参数
API->>LIB : 绘制水印并保存
LIB-->>API : 成功
API-->>S : None
S-->>U : None
```

图表来源
- [office/api/image.py](file://office/api/image.py)
- [skills/image/add_watermark/SKILL.md:1-62](file://skills/image/add_watermark/SKILL.md#L1-L62)

**章节来源**
- [skills/README.md:110-129](file://skills/README.md#L110-L129)
- [skills/image/add_watermark/SKILL.md:1-62](file://skills/image/add_watermark/SKILL.md#L1-L62)

### File 类 Skill（10个）
- 覆盖场景：批量改名、文件名前后缀/插入内容、按类型搜索/列出文件、输出文件列表到 Excel、按名称分组、按类型添加行等。
- 典型代表：replace4filename、file_name_insert_content、file_name_add_prefix、file_name_add_postfix、output_file_list_to_excel、add_line_by_type、search_specify_type_file、group_by_name、get_files。

**章节来源**
- [skills/README.md:73-92](file://skills/README.md#L73-L92)

### WeChat 类 Skill（7个）
- 覆盖场景：发送消息/文件、定时发送、群发、关键词自动聊天、接收消息、智能聊天等。
- 典型代表：send_message、send_message_by_time、group_send、receive_message、chat_by_keywords、send_file、chat_robot。
- 调用流程：skills.wechat.<skill> → office.api.wechat.<function> → wxauto/微信自动化库。

```mermaid
sequenceDiagram
participant U as "调用方"
participant S as "skills.wechat.send_message"
participant API as "office.api.wechat.send_message"
participant WX as "wxauto/微信客户端"
U->>S : send_message(who, message)
S->>API : 转发参数
API->>WX : 发送消息
WX-->>API : 成功
API-->>S : None
S-->>U : None
```

图表来源
- [office/api/wechat.py](file://office/api/wechat.py)
- [skills/wechat/send_message/SKILL.md:1-47](file://skills/wechat/send_message/SKILL.md#L1-L47)

**章节来源**
- [skills/README.md:223-234](file://skills/README.md#L223-L234)
- [skills/wechat/send_message/SKILL.md:1-47](file://skills/wechat/send_message/SKILL.md#L1-L47)

### 其他分类概览
- Word（5个）：docx2pdf、merge4docx、doc2docx、docx2doc、docx4imgs
- PPT（3个）：ppt2pdf、ppt2img、merge4ppt
- Video（5个）：video2mp3、audio2txt、mark2video、txt2mp3、video_edit
- Tools（10个）：transtools、qrcodetools、passwordtools、weather、url2ip、lottery8ticket、create_article、pwd4wifi、net_speed_test、course
- OCR（1个）：VatInvoiceOCR2Excel
- Finance（1个）：t0
- Markdown（1个）：excel2markdown
- Web（1个）：url2ebook
- Ruiming（3个）：screen_unmarked_image、change_label_in_xml、screen_without_label_json_file

**章节来源**
- [skills/README.md:168-256](file://skills/README.md#L168-L256)

## 依赖关系分析
- Skills 层对 office.api 存在单向依赖，用于复用已有能力与兼容性处理。
- office.api 再依赖第三方库（如 popdf、pdf2docx、PIL、wxauto 等），Skills 不直接耦合第三方实现细节。
- 这种分层降低了耦合度，提升了可测试性与可替换性。

```mermaid
graph LR
SKILLS["skills.*"] --> API["office.api.*"]
API --> THIRD["第三方库/业务实现"]
```

图表来源
- [office/api/pdf.py](file://office/api/pdf.py)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/image.py](file://office/api/image.py)
- [office/api/wechat.py](file://office/api/wechat.py)

**章节来源**

## 性能与导入优化
- 按需导入：优先使用 `from skills.<category> import <skill>`，避免一次性导入整个分类模块，减少内存占用与启动时间。
- 延迟加载：对于重型依赖（如图像处理、PDF 转换、微信自动化），建议在函数体内进行惰性导入，避免冷启动开销。
- 批处理优化：对大文件/大批量任务，尽量使用流式处理、分块读写与并发控制，避免一次性加载全部数据到内存。
- 缓存策略：对重复计算结果（如词云、二维码解析）可使用本地缓存，减少重复 IO 与 CPU 消耗。
- 平台差异：部分 Skill 仅在 Windows 可用（如 wechat、word、ppt 相关），在跨平台部署时需做条件判断与降级策略。

[本节为通用建议，无需具体文件引用]

## 故障排查
- 导入失败：确认已安装对应子库（例如 popdf、pdf2docx、wxauto 等），并在环境中正确安装。
- 平台限制：wechat、word、ppt 分类下的 Skill 仅在 Windows 上可用；在非 Windows 环境需跳过或提供替代方案。
- 参数兼容：部分 Skill 保留旧参数名以兼容历史用法，请优先使用新参数名，避免弃用警告。
- 权限问题：涉及文件写入/读取时，确保目标路径存在且具备写权限。
- 网络依赖：天气、翻译、网页转电子书等 Skill 需要网络访问，检查代理与域名白名单。

**章节来源**
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-149](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L149)

## 结论
Skills 系统通过标准化的目录结构与 SKILL.md 文档，将 python-office 的能力以“可被 AI 识别”的方式对外暴露。它既保持了与 office.api 的功能一致性，又提供了更友好的 AI 集成体验。通过合理的导入与依赖管理，可以在保证性能的同时，快速扩展新的 Skill。

[本节为总结性内容，无需具体文件引用]

## 附录：SKILL.md规范与新增Skill指南

### SKILL.md 文档规范
每个 Skill 的 `SKILL.md` 应包含：
- 元信息：name、description（触发条件）
- 功能描述：用途与适用场景
- 所属分类：所在目录路径
- 调用方式：标准导入与函数调用示例
- 参数说明：参数名、类型、是否必填、默认值、说明
- 返回值：返回类型与含义
- 使用示例：可直接运行的代码片段
- 注意事项：平台限制、依赖要求、已知问题
- 原始函数：对应的 office.api 函数路径

```mermaid
flowchart TD
A["开始"] --> B["填写 name/description"]
B --> C["编写功能描述与所属分类"]
C --> D["给出调用方式与示例"]
D --> E["列出参数说明与返回值"]
E --> F["补充注意事项与原始函数"]
F --> G["结束"]
```

图表来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/merge2pdf/SKILL.md:1-59](file://skills/pdf/merge2pdf/SKILL.md#L1-L59)
- [skills/image/add_watermark/SKILL.md:1-62](file://skills/image/add_watermark/SKILL.md#L1-L62)
- [skills/wechat/send_message/SKILL.md:1-47](file://skills/wechat/send_message/SKILL.md#L1-L47)

**章节来源**
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)

### 添加新 Skill 的开发指南
1. 在 `skills/<category>/` 下创建子目录 `<skill_name>/`
2. 编写 `__init__.py` 暴露接口函数
3. 编写 `SKILL.md` 文档（遵循上述规范）
4. 在 `office/api/` 中添加对应 API 函数（若尚未存在）
5. 在 `examples/` 中添加使用示例
6. 更新 `skills/README.md` 索引
7. 提交 PR 并完善测试

```mermaid
flowchart TD
A["创建目录 skills/<category>/<skill_name>/"] --> B["编写 __init__.py 暴露接口"]
B --> C["编写 SKILL.md 文档"]
C --> D["在 office/api/ 中添加 API 函数"]
D --> E["在 examples/ 中添加使用示例"]
E --> F["更新 skills/README.md 索引"]
F --> G["提交 PR"]
```

图表来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-142](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L142)

**章节来源**
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-142](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L142)