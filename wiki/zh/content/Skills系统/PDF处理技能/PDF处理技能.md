# PDF处理技能

<cite>
**本文引用的文件**   
- [skills/pdf/__init__.py](file://skills/pdf/__init__.py)
- [skills/pdf/pdf2docx/SKILL.md](file://skills/pdf/pdf2docx/SKILL.md)
- [skills/pdf/pdf2imgs/SKILL.md](file://skills/pdf/pdf2imgs/SKILL.md)
- [skills/pdf/txt2pdf/SKILL.md](file://skills/pdf/txt2pdf/SKILL.md)
- [skills/pdf/encrypt4pdf/SKILL.md](file://skills/pdf/encrypt4pdf/SKILL.md)
- [skills/pdf/decrypt4pdf/SKILL.md](file://skills/pdf/decrypt4pdf/SKILL.md)
- [skills/pdf/split4pdf/SKILL.md](file://skills/pdf/split4pdf/SKILL.md)
- [skills/pdf/del4pdf/SKILL.md](file://skills/pdf/del4pdf/SKILL.md)
- [skills/pdf/add_text_watermark/SKILL.md](file://skills/pdf/add_text_watermark/SKILL.md)
- [skills/pdf/add_img_water/SKILL.md](file://skills/pdf/add_img_water/SKILL.md)
- [skills/pdf/add_watermark/SKILL.md](file://skills/pdf/add_watermark/SKILL.md)
- [skills/pdf/add_mark/SKILL.md](file://skills/pdf/add_mark/SKILL.md)
- [skills/pdf/add_watermark_by_parameters/SKILL.md](file://skills/pdf/add_watermark_by_parameters/SKILL.md)
- [skills/pdf/merge2pdf/SKILL.md](file://skills/pdf/merge2pdf/SKILL.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与最佳实践](#性能与最佳实践)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件系统化文档化 PDF 处理的 13 个 Skills，覆盖格式转换、安全操作、页面操作、水印添加与文件合并等核心能力。每个 Skill 均给出参数说明、调用方式与使用示例，并附带原始函数路径以便进一步查阅实现细节。

## 项目结构
PDF 相关 Skills 统一位于 skills/pdf 目录下，并通过包级 __init__.py 暴露公共接口，便于从 skills.pdf 直接导入使用。

```mermaid
graph TB
subgraph "PDF Skills 包"
A["pdf2docx"]
B["pdf2imgs"]
C["txt2pdf"]
D["encrypt4pdf"]
E["decrypt4pdf"]
F["split4pdf"]
G["del4pdf"]
H["add_text_watermark"]
I["add_img_water"]
J["add_watermark"]
K["add_mark"]
L["add_watermark_by_parameters"]
M["merge2pdf"]
end
Root["skills/pdf/__init__.py"] --> A
Root --> B
Root --> C
Root --> D
Root --> E
Root --> F
Root --> G
Root --> H
Root --> I
Root --> J
Root --> K
Root --> L
Root --> M
```

图表来源
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

章节来源
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 核心组件
本节汇总 13 个 PDF Skills 的功能定位、输入输出与典型用法要点。

- pdf2docx：将 PDF 转换为 Word（.docx），支持单文件与批量转换。
- pdf2imgs：将 PDF 转换为图片，支持合并为一张长图或多张图。
- txt2pdf：将文本文件（.txt）转换为 PDF。
- encrypt4pdf：对 PDF 设置密码进行加密保护。
- decrypt4pdf：对已加密的 PDF 进行解密。
- split4pdf：按页码范围拆分 PDF。
- del4pdf：删除 PDF 中指定页码。
- add_text_watermark：添加文字水印，支持字体、字号、颜色、位置等。
- add_img_water：添加图片水印（如 logo）。
- add_watermark：交互模式添加水印（无参）。
- add_mark：简化接口添加文字水印。
- add_watermark_by_parameters：参数化方式添加文字水印。
- merge2pdf：将多个 PDF 合并为一个 PDF。

章节来源
- [skills/pdf/pdf2docx/SKILL.md:10-40](file://skills/pdf/pdf2docx/SKILL.md#L10-L40)
- [skills/pdf/pdf2imgs/SKILL.md:10-39](file://skills/pdf/pdf2imgs/SKILL.md#L10-L39)
- [skills/pdf/txt2pdf/SKILL.md:10-35](file://skills/pdf/txt2pdf/SKILL.md#L10-L35)
- [skills/pdf/encrypt4pdf/SKILL.md:10-39](file://skills/pdf/encrypt4pdf/SKILL.md#L10-L39)
- [skills/pdf/decrypt4pdf/SKILL.md:10-39](file://skills/pdf/decrypt4pdf/SKILL.md#L10-L39)
- [skills/pdf/split4pdf/SKILL.md:10-39](file://skills/pdf/split4pdf/SKILL.md#L10-L39)
- [skills/pdf/del4pdf/SKILL.md:10-37](file://skills/pdf/del4pdf/SKILL.md#L10-L37)
- [skills/pdf/add_text_watermark/SKILL.md:10-45](file://skills/pdf/add_text_watermark/SKILL.md#L10-L45)
- [skills/pdf/add_img_water/SKILL.md:10-40](file://skills/pdf/add_img_water/SKILL.md#L10-L40)
- [skills/pdf/add_watermark/SKILL.md:10-29](file://skills/pdf/add_watermark/SKILL.md#L10-L29)
- [skills/pdf/add_mark/SKILL.md:10-40](file://skills/pdf/add_mark/SKILL.md#L10-L40)
- [skills/pdf/add_watermark_by_parameters/SKILL.md:10-40](file://skills/pdf/add_watermark_by_parameters/SKILL.md#L10-L40)
- [skills/pdf/merge2pdf/SKILL.md:10-37](file://skills/pdf/merge2pdf/SKILL.md#L10-L37)

## 架构总览
所有 PDF Skills 通过统一的入口模块对外暴露，用户可从 skills.pdf 直接导入对应函数。各 Skill 的“原始函数”指向 office.api.pdf 下的具体实现，便于扩展与维护。

```mermaid
graph LR
User["应用代码"] --> API["skills.pdf.__init__"]
API --> S1["pdf2docx"]
API --> S2["pdf2imgs"]
API --> S3["txt2pdf"]
API --> S4["encrypt4pdf"]
API --> S5["decrypt4pdf"]
API --> S6["split4pdf"]
API --> S7["del4pdf"]
API --> S8["add_text_watermark"]
API --> S9["add_img_water"]
API --> S10["add_watermark"]
API --> S11["add_mark"]
API --> S12["add_watermark_by_parameters"]
API --> S13["merge2pdf"]
```

图表来源
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 详细组件分析

### 格式转换类

#### pdf2docx（PDF 转 Word）
- 功能：将 PDF 转换为 .docx，支持单文件与批量转换。
- 关键参数：input_file、output_file、input_path、output_path；file_path 已弃用。
- 返回值：None
- 原始函数：office.api.pdf.pdf2docx

```mermaid
flowchart TD
Start(["开始"]) --> CheckInput["校验输入<br/>input_file+output_file 或 input_path+output_path"]
CheckInput --> |有效| Convert["执行转换"]
CheckInput --> |无效| Error["抛出参数错误"]
Convert --> End(["结束"])
Error --> End
```

图表来源
- [skills/pdf/pdf2docx/SKILL.md:30-40](file://skills/pdf/pdf2docx/SKILL.md#L30-L40)

章节来源
- [skills/pdf/pdf2docx/SKILL.md:10-60](file://skills/pdf/pdf2docx/SKILL.md#L10-L60)

#### pdf2imgs（PDF 转图片）
- 功能：将 PDF 转为图片，可合并为一张大图或多张图。
- 关键参数：input_file、output_file、merge；pdf_path/out_dir 已弃用。
- 返回值：None
- 原始函数：office.api.pdf.pdf2imgs

```mermaid
flowchart TD
Start(["开始"]) --> ReadPDF["读取 PDF"]
ReadPDF --> RenderPages["渲染每页为图片"]
RenderPages --> MergeCheck{"是否合并?"}
MergeCheck --> |是| MergeImg["拼接为长图"]
MergeCheck --> |否| SaveEach["逐页保存图片"]
MergeImg --> End(["结束"])
SaveEach --> End
```

图表来源
- [skills/pdf/pdf2imgs/SKILL.md:30-39](file://skills/pdf/pdf2imgs/SKILL.md#L30-L39)

章节来源
- [skills/pdf/pdf2imgs/SKILL.md:10-58](file://skills/pdf/pdf2imgs/SKILL.md#L10-L58)

#### txt2pdf（文本转 PDF）
- 功能：将 .txt 文本文件转换为 PDF。
- 关键参数：input_file、output_file（默认 'txt2pdf.pdf'）。
- 返回值：None
- 原始函数：office.api.pdf.txt2pdf

章节来源
- [skills/pdf/txt2pdf/SKILL.md:10-54](file://skills/pdf/txt2pdf/SKILL.md#L10-L54)

### 安全操作类

#### encrypt4pdf（PDF 加密）
- 功能：为 PDF 设置密码进行加密保护。
- 关键参数：password（必填）、input_file/output_file 或 input_path/output_path。
- 返回值：None
- 原始函数：office.api.pdf.encrypt4pdf

```mermaid
sequenceDiagram
participant U as "调用方"
participant SK as "encrypt4pdf"
participant Core as "office.api.pdf.encrypt4pdf"
U->>SK : 传入 password + 输入/输出路径
SK->>Core : 调用加密实现
Core-->>SK : 返回结果
SK-->>U : None
```

图表来源
- [skills/pdf/encrypt4pdf/SKILL.md:30-39](file://skills/pdf/encrypt4pdf/SKILL.md#L30-L39)

章节来源
- [skills/pdf/encrypt4pdf/SKILL.md:10-58](file://skills/pdf/encrypt4pdf/SKILL.md#L10-L58)

#### decrypt4pdf（PDF 解密）
- 功能：对已加密的 PDF 进行解密。
- 关键参数：password（必填）、input_file/output_file 或 input_path/output_path。
- 返回值：None
- 原始函数：office.api.pdf.decrypt4pdf

```mermaid
sequenceDiagram
participant U as "调用方"
participant SK as "decrypt4pdf"
participant Core as "office.api.pdf.decrypt4pdf"
U->>SK : 传入 password + 输入/输出路径
SK->>Core : 调用解密实现
Core-->>SK : 返回结果
SK-->>U : None
```

图表来源
- [skills/pdf/decrypt4pdf/SKILL.md:30-39](file://skills/pdf/decrypt4pdf/SKILL.md#L30-L39)

章节来源
- [skills/pdf/decrypt4pdf/SKILL.md:10-58](file://skills/pdf/decrypt4pdf/SKILL.md#L10-L58)

### 页面操作类

#### split4pdf（按页码范围拆分）
- 功能：根据 from_page 与 to_page 拆分 PDF。
- 关键参数：input_file、output_file、from_page、to_page。
- 返回值：None
- 原始函数：office.api.pdf.split4pdf

```mermaid
flowchart TD
Start(["开始"]) --> ParseRange["解析页码范围<br/>from_page/to_page"]
ParseRange --> Extract["提取指定页"]
Extract --> WriteOut["写入新 PDF"]
WriteOut --> End(["结束"])
```

图表来源
- [skills/pdf/split4pdf/SKILL.md:31-39](file://skills/pdf/split4pdf/SKILL.md#L31-L39)

章节来源
- [skills/pdf/split4pdf/SKILL.md:10-59](file://skills/pdf/split4pdf/SKILL.md#L10-L59)

#### del4pdf（删除指定页）
- 功能：删除 PDF 中的指定页码列表。
- 关键参数：input_file、output_file、page_nums。
- 返回值：None
- 原始函数：office.api.pdf.del4pdf

```mermaid
flowchart TD
Start(["开始"]) --> LoadPDF["加载 PDF"]
LoadPDF --> RemovePages["移除 page_nums 指定的页"]
RemovePages --> SaveNew["保存新 PDF"]
SaveNew --> End(["结束"])
```

图表来源
- [skills/pdf/del4pdf/SKILL.md:31-37](file://skills/pdf/del4pdf/SKILL.md#L31-L37)

章节来源
- [skills/pdf/del4pdf/SKILL.md:10-57](file://skills/pdf/del4pdf/SKILL.md#L10-L57)

### 水印添加类

#### add_text_watermark（文字水印，参数丰富）
- 功能：在 PDF 中添加文字水印，支持位置、字体、字号、颜色等。
- 关键参数：input_file、point、text、output_file、fontname、fontsize、color。
- 返回值：None
- 原始函数：office.api.pdf.add_text_watermark

```mermaid
flowchart TD
Start(["开始"]) --> Prepare["准备水印样式<br/>字体/字号/颜色/位置"]
Prepare --> Overlay["叠加到 PDF 页面"]
Overlay --> Save["保存输出 PDF"]
Save --> End(["结束"])
```

图表来源
- [skills/pdf/add_text_watermark/SKILL.md:34-45](file://skills/pdf/add_text_watermark/SKILL.md#L34-L45)

章节来源
- [skills/pdf/add_text_watermark/SKILL.md:10-64](file://skills/pdf/add_text_watermark/SKILL.md#L10-L64)

#### add_img_water（图片水印）
- 功能：将图片作为水印添加到 PDF。
- 关键参数：input_file、mark_file、output_file；旧参数已弃用。
- 返回值：None
- 原始函数：office.api.pdf.add_img_water

章节来源
- [skills/pdf/add_img_water/SKILL.md:10-59](file://skills/pdf/add_img_water/SKILL.md#L10-L59)

#### add_watermark（交互模式）
- 功能：通过交互方式添加水印（无参）。
- 关键参数：无
- 返回值：None
- 原始函数：office.api.pdf.add_watermark

章节来源
- [skills/pdf/add_watermark/SKILL.md:10-44](file://skills/pdf/add_watermark/SKILL.md#L10-L44)

#### add_mark（简化接口）
- 功能：简化接口添加文字水印。
- 关键参数：input_file、mark_str、output_path、output_file；旧参数已弃用。
- 返回值：None
- 原始函数：office.api.pdf.add_mark

章节来源
- [skills/pdf/add_mark/SKILL.md:10-56](file://skills/pdf/add_mark/SKILL.md#L10-L56)

#### add_watermark_by_parameters（参数化水印）
- 功能：参数化方式添加文字水印，与 add_mark 类似。
- 关键参数：input_file、mark_str、output_path、output_file；旧参数已弃用。
- 返回值：None
- 原始函数：office.api.pdf.add_watermark_by_parameters

章节来源
- [skills/pdf/add_watermark_by_parameters/SKILL.md:10-56](file://skills/pdf/add_watermark_by_parameters/SKILL.md#L10-L56)

### 文件合并类

#### merge2pdf（合并多个 PDF）
- 功能：将多个 PDF 合并为一个 PDF。
- 关键参数：input_file_list、output_file；旧参数已弃用。
- 返回值：None
- 原始函数：office.api.pdf.merge2pdf

```mermaid
flowchart TD
Start(["开始"]) --> ValidateList["校验输入文件列表"]
ValidateList --> Concat["顺序合并 PDF"]
Concat --> WriteOut["写出合并后的 PDF"]
WriteOut --> End(["结束"])
```

图表来源
- [skills/pdf/merge2pdf/SKILL.md:31-37](file://skills/pdf/merge2pdf/SKILL.md#L31-L37)

章节来源
- [skills/pdf/merge2pdf/SKILL.md:10-59](file://skills/pdf/merge2pdf/SKILL.md#L10-L59)

## 依赖关系分析
- 入口聚合：skills/pdf/__init__.py 集中导出 13 个函数，保证外部调用的一致性。
- 向后兼容：部分 Skill 保留旧参数名（如 file_path、pdf_path、out_dir、pdf_file_in 等），但明确标注为已弃用，建议迁移到新参数。
- 实现解耦：每个 Skill 的“原始函数”指向 office.api.pdf 下对应实现，便于独立测试与演进。

```mermaid
graph LR
Init["skills/pdf/__init__.py"] --> P2D["pdf2docx"]
Init --> P2I["pdf2imgs"]
Init --> T2P["txt2pdf"]
Init --> ENC["encrypt4pdf"]
Init --> DEC["decrypt4pdf"]
Init --> SPL["split4pdf"]
Init --> DEL["del4pdf"]
Init --> WTM["add_text_watermark"]
Init --> IMGW["add_img_water"]
Init --> INTW["add_watermark"]
Init --> MK["add_mark"]
Init --> PMKW["add_watermark_by_parameters"]
Init --> MER["merge2pdf"]
```

图表来源
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

章节来源
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 性能与最佳实践
- 批量转换优先使用文件夹参数（如 input_path/output_path），减少重复调用开销。
- 大 PDF 转图片时，按需选择 merge=True 生成单张长图，避免过多小图 IO。
- 水印添加建议先评估页面数量与分辨率，必要时分批处理以降低内存峰值。
- 加密/解密流程应确保密码安全存储与传输，避免明文日志记录。
- 合并 PDF 前检查文件大小与页数，必要时分片合并后二次合并，提升稳定性。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 参数缺失或冲突
  - 现象：未提供必要参数（如 encrypt4pdf/decrypt4pdf 缺少 password）或同时提供新旧参数导致歧义。
  - 处理：遵循各 Skill 的参数表，仅使用当前推荐参数，忽略已弃用字段。
- 路径问题
  - 现象：输入/输出路径不存在或权限不足。
  - 处理：确保父目录存在且可写；批量任务中统一校验路径有效性。
- 页码越界
  - 现象：split4pdf/del4pdf 的页码超出实际页数。
  - 处理：在执行前获取 PDF 页数并进行边界校验。
- 水印不可见
  - 现象：add_text_watermark 颜色过浅或位置不当。
  - 处理：调整 color 与 point，并在预览模式下验证效果。
- 合并失败
  - 现象：merge2pdf 因某个 PDF 损坏而中断。
  - 处理：逐个校验 PDF 完整性，隔离异常文件后重试。

[本节为通用指导，不直接分析具体文件]

## 结论
本仓库的 PDF Skills 覆盖了常见的 PDF 处理场景，提供一致的导入入口与清晰的参数契约。通过合理选择各 Skill 的参数与组合调用，可以高效完成格式转换、安全加固、页面编辑、水印标注与文件合并等任务。建议在工程实践中结合批量处理与错误校验，以获得更稳定与高性能的处理体验。

[本节为总结性内容，不直接分析具体文件]