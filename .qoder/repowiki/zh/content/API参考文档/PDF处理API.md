# PDF处理API

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [examples/popdf/pdf转word.py](file://examples/popdf/pdf转word.py)
- [examples/popdf/pdf转图片.py](file://examples/popdf/pdf转图片.py)
- [examples/popdf/TXT转PDF.py](file://examples/popdf/TXT转PDF.py)
- [examples/popdf/合并PDF.py](file://examples/popdf/合并PDF.py)
- [examples/popdf/PDF加密.py](file://examples/popdf/PDF加密.py)
- [examples/popdf/PDF解密.py](file://examples/popdf/PDF解密.py)
- [examples/popdf/PDF加水印.py](file://examples/popdf/PDF加水印.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与优化建议](#性能与优化建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件为 python-office 库中 PDF 处理 API 的完整参考文档，覆盖以下函数：pdf2docx、pdf2imgs、txt2pdf、split4pdf、encrypt4pdf、decrypt4pdf、add_text_watermark、merge2pdf、del4pdf。每个函数均提供参数类型、默认值、返回值、使用示例与注意事项，并包含错误处理与性能优化建议。

该模块对外暴露统一的 Python API，内部委托给第三方库 popdf 完成具体实现。所有函数返回 None，通过写入目标文件表达执行结果。

## 项目结构
- 公共 API 入口位于 office/api/pdf.py，负责参数校验、兼容旧参数名、默认值处理，并调用 popdf 的实际实现。
- 示例脚本位于 examples/popdf，演示各函数的典型用法。

```mermaid
graph TB
A["用户代码<br/>examples/popdf/*.py"] --> B["office.api.pdf<br/>统一API封装"]
B --> C["popdf<br/>底层PDF能力"]
```

图表来源
- [office/api/pdf.py:1-474](file://office/api/pdf.py#L1-L474)
- [examples/popdf/pdf转word.py:27-31](file://examples/popdf/pdf转word.py#L27-L31)
- [examples/popdf/pdf转图片.py:4-10](file://examples/popdf/pdf转图片.py#L4-L10)
- [examples/popdf/TXT转PDF.py:4-6](file://examples/popdf/TXT转PDF.py#L4-L6)
- [examples/popdf/合并PDF.py:22-25](file://examples/popdf/合并PDF.py#L22-L25)
- [examples/popdf/PDF加密.py:27-31](file://examples/popdf/PDF加密.py#L27-L31)
- [examples/popdf/PDF解密.py:4-7](file://examples/popdf/PDF解密.py#L4-L7)
- [examples/popdf/PDF加水印.py:3-6](file://examples/popdf/PDF加水印.py#L3-L6)

章节来源
- [office/api/pdf.py:1-474](file://office/api/pdf.py#L1-L474)

## 核心组件
- pdf2docx：将 PDF 转换为 Word（.docx）。
- pdf2imgs：将 PDF 每页转为图片，可选择合并为一张图。
- txt2pdf：将文本文件转换为 PDF。
- split4pdf：按页码范围拆分 PDF。
- encrypt4pdf：为 PDF 设置打开密码进行加密。
- decrypt4pdf：对受密码保护的 PDF 进行解密。
- add_text_watermark：在 PDF 指定位置添加文本水印。
- merge2pdf：合并多个 PDF 为一个文件。
- del4pdf：删除 PDF 中的指定页面。

章节来源
- [office/api/pdf.py:48-474](file://office/api/pdf.py#L48-L474)

## 架构总览
下图展示从用户代码到 popdf 的调用链路，以及各 API 的职责边界。

```mermaid
sequenceDiagram
participant U as "用户代码"
participant API as "office.api.pdf"
participant P as "popdf"
U->>API : 调用任意PDF函数(如pdf2docx)
API->>API : 参数兼容/默认值处理
API->>P : 转发至底层实现
P-->>API : 写入文件/无返回值
API-->>U : 返回None
```

图表来源
- [office/api/pdf.py:48-474](file://office/api/pdf.py#L48-L474)

## 详细组件分析

### pdf2docx（PDF转Word）
- 功能：将 PDF 转换为可编辑的 Word 文档。
- 参数
  - input_file: str，可选。PDF 输入路径。
  - input_path: str，可选。批量转换的 PDF 目录。
  - output_path: str，可选。输出 Word 文件路径或目录；未指定时与输入同目录。
  - file_path: str，可选。已弃用，向后兼容映射到 input_file。
- 默认值：当仅传入 input_file 时，自动以原文件名生成 .docx；批量模式 input_path 非空时，output_path 默认为 input_path。
- 返回值：None。
- 行为说明
  - 优先支持单个 input_file + output_file 或 input_file + output_path 两种模式。
  - 兼容旧版参数组合，自动推导输出路径。
  - 批量转换条件放宽为 input_path is not None，未指定 output_path 时默认输出到输入目录，与单文件行为保持一致。
- 使用示例
  - 见 [examples/popdf/pdf转word.py:27-31](file://examples/popdf/pdf转word.py#L27-L31)。
- 注意事项
  - 使用 file_path 会触发弃用警告，建议改用 input_file。
  - 输出路径不存在时需确保有写权限。
- 错误处理
  - 参数不合法或路径不可写时，由 popdf 抛出异常；建议在调用处捕获并提示。
- 性能建议
  - 大文档转换耗时较长，建议避免并发大量转换任务。

```mermaid
flowchart TD
Start(["进入pdf2docx"]) --> CheckDeprecated["检查是否传入file_path"]
CheckDeprecated --> |是| Warn1["发出弃用警告"] --> MapInput["将file_path映射到input_file"]
CheckDeprecated --> |否| Next1["继续"]
MapInput --> Next1
Next1 --> Mode{"参数模式"}
Mode --> |input_file+output_path| AutoOut["根据input_file生成输出文件名"]
Mode --> |input_file+output_file| DirectOut["直接使用output_file"]
Mode --> |input_file(仅)| SameDir["输出到输入同目录同名.docx"]
Mode --> |input_path(批量)| BatchOut["批量转换，output_path默认为input_path"]
AutoOut --> CallPopdf["调用popdf.pdf2docx"]
DirectOut --> CallPopdf
SameDir --> CallPopdf
BatchOut --> CallPopdf
CallPopdf --> End(["返回None"])
```

图表来源
- [office/api/pdf.py:48-94](file://office/api/pdf.py#L48-L94)

章节来源
- [office/api/pdf.py:48-94](file://office/api/pdf.py#L48-L94)
- [examples/popdf/pdf转word.py:27-31](file://examples/popdf/pdf转word.py#L27-L31)

### pdf2imgs（PDF转图片）
- 功能：将 PDF 每页导出为图片，支持合并为单张图。
- 参数
  - input_file: str，可选。PDF 输入路径。
  - output_file: str，可选。图片输出目录或合并后的图片路径。
  - merge: bool，可选。是否合并为一张图片，默认 False。
  - pdf_path: str，可选。已弃用，映射到 input_file。
  - out_dir: str，可选。已弃用，映射到 output_file。
- 默认值：merge=False；当 output_file 未提供时，合并模式默认 './pdf2imgs.png'，目录模式默认 './'。
- 返回值：None。
- 使用示例
  - 见 [examples/popdf/pdf转图片.py:4-10](file://examples/popdf/pdf转图片.py#L4-L10)。
- 注意事项
  - 使用 pdf_path/out_dir 会触发弃用警告，建议改用 input_file/output_file。
  - 合并为一张图时，输出通常为图片文件而非目录。
  - 修复了之前因参数名不一致导致的崩溃问题，现在统一使用 output_file 参数。
- 错误处理
  - 输入文件不存在或输出路径不可写时会抛错，请捕获并提示。
- 性能建议
  - 高分辨率或大图合并会显著增加内存占用，建议按需调整分辨率或避免合并超大文档。

```mermaid
flowchart TD
S(["进入pdf2imgs"]) --> DepCheck["检查pdf_path/out_dir是否传入"]
DepCheck --> |是| Warn["发出弃用警告并映射到新参数"]
DepCheck --> |否| Next["继续"]
Next --> DefOut{"output_file是否为空"}
DefOut --> |是| SetDefault["合并模式设为./pdf2imgs.png<br/>目录模式设为./"]
DefOut --> |否| UseProvided["使用提供的output_file"]
SetDefault --> Call["调用popdf.pdf2imgs(input_file, output_file, merge)"]
UseProvided --> Call
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:96-136](file://office/api/pdf.py#L96-L136)

章节来源
- [office/api/pdf.py:96-136](file://office/api/pdf.py#L96-L136)
- [examples/popdf/pdf转图片.py:4-10](file://examples/popdf/pdf转图片.py#L4-L10)

### txt2pdf（文本转PDF）
- 功能：将文本文件转换为 PDF。
- 参数
  - input_file: str，可选。文本文件路径。
  - output_file: str，可选。输出 PDF 路径，默认 'txt2pdf.pdf'。
- 默认值：output_file='txt2pdf.pdf'。
- 返回值：None。
- 使用示例
  - 见 [examples/popdf/TXT转PDF.py:4-6](file://examples/popdf/TXT转PDF.py#L4-L6)。
- 注意事项
  - 未显式指定 output_file 时，会在当前工作目录生成默认文件。
- 错误处理
  - 输入文件不存在或编码异常时，由 popdf 抛出异常。
- 性能建议
  - 超大文本文件建议分块处理或预处理后再转换。

```mermaid
flowchart TD
S(["进入txt2pdf"]) --> DefOut["若未提供output_file则设为'txt2pdf.pdf'"]
DefOut --> Call["调用popdf.txt2pdf"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:138-156](file://office/api/pdf.py#L138-L156)

章节来源
- [office/api/pdf.py:138-156](file://office/api/pdf.py#L138-L156)
- [examples/popdf/TXT转PDF.py:4-6](file://examples/popdf/TXT转PDF.py#L4-L6)

### split4pdf（拆分PDF）
- 功能：按页码范围拆分 PDF。
- 参数
  - input_file: str，可选。PDF 输入路径。
  - output_file: str，可选。输出 PDF 路径，默认 './output_path/split_pdf.pdf'。
  - from_page: int，可选。起始页，默认 -1（表示从第一页开始）。
  - to_page: int，可选。结束页，默认 -1（表示到最后一页结束）。
- 默认值：output_file='./output_path/split_pdf.pdf'，from_page=-1，to_page=-1。
- 返回值：None。
- 使用示例
  - 仓库未提供直接示例，但可通过修改 output_file/from_page/to_page 控制拆分范围。
- 注意事项
  - 页码为 -1 时表示“首尾”语义，需结合 popdf 的具体实现理解。
- 错误处理
  - 页码越界或输入文件损坏会抛错，建议先校验页数。
- 性能建议
  - 仅拆分小范围页段可减少 I/O 开销。

```mermaid
flowchart TD
S(["进入split4pdf"]) --> DefOut["若未提供output_file则设为默认路径"]
DefOut --> Call["调用popdf.split4pdf(from_page,to_page)"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:158-179](file://office/api/pdf.py#L158-L179)

章节来源
- [office/api/pdf.py:158-179](file://office/api/pdf.py#L158-L179)

### encrypt4pdf（加密PDF）
- 功能：为 PDF 设置用户密码进行加密。
- 参数
  - password: str，必填。加密密码。
  - input_file: str，可选。输入 PDF 路径。
  - output_file: str，可选。输出加密 PDF 路径。
  - input_path: str，可选。输入文件完整路径。
  - output_path: str，可选。输出文件完整路径。
- 默认值：无。
- 返回值：None。
- 使用示例
  - 见 [examples/popdf/PDF加密.py:27-31](file://examples/popdf/PDF加密.py#L27-L31)。
- 注意事项
  - 密码不能为空，建议使用强密码。
  - 加密后打开需要输入密码。
- 错误处理
  - 密码为空或输入文件不存在会抛错。
- 性能建议
  - 加密过程较快，主要开销在于文件读写。

```mermaid
flowchart TD
S(["进入encrypt4pdf"]) --> Call["调用popdf.encrypt4pdf(password,...)"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:181-205](file://office/api/pdf.py#L181-L205)

章节来源
- [office/api/pdf.py:181-205](file://office/api/pdf.py#L181-L205)
- [examples/popdf/PDF加密.py:27-31](file://examples/popdf/PDF加密.py#L27-L31)

### decrypt4pdf（解密PDF）
- 功能：对受密码保护的 PDF 进行解密。
- 参数
  - password: str，必填。解密密码。
  - input_file: str，可选。输入 PDF 路径。
  - output_file: str，可选。输出解密 PDF 路径。
  - input_path: str，可选。输入文件完整路径。
  - output_path: str，可选。输出文件完整路径。
- 默认值：无。
- 返回值：None。
- 使用示例
  - 见 [examples/popdf/PDF解密.py:4-7](file://examples/popdf/PDF解密.py#L4-L7)。
- 注意事项
  - 密码错误会导致解密失败。
- 错误处理
  - 密码错误或文件损坏会抛错。
- 性能建议
  - 解密过程较快，主要开销为文件读写。

```mermaid
flowchart TD
S(["进入decrypt4pdf"]) --> Call["调用popdf.decrypt4pdf(password,...)"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:207-226](file://office/api/pdf.py#L207-L226)

章节来源
- [office/api/pdf.py:207-226](file://office/api/pdf.py#L207-L226)
- [examples/popdf/PDF解密.py:4-7](file://examples/popdf/PDF解密.py#L4-L7)

### add_text_watermark（添加文本水印）
- 功能：在 PDF 指定坐标位置添加文本水印。
- 参数
  - input_file: str，可选。PDF 输入路径。
  - point: tuple，可选。水印坐标 (x, y)，默认 (30, 30)。
  - text: str，可选。水印文本内容，默认 'python-office'。
  - output_file: str，可选。输出 PDF 路径，默认 './pdf_watermark.pdf'。
  - fontname: str，可选。字体名称，默认 'Helvetica'。
  - fontsize: int，可选。字体大小，默认 12。
  - color: tuple，可选。字体颜色，默认 (1, 0, 0) 红色。
- 默认值：point=(30, 30)，text='python-office'，output_file='./pdf_watermark.pdf'，fontname='Helvetica'，fontsize=12，color=(1, 0, 0)。
- 返回值：None。
- 使用示例
  - 仓库未提供直接示例，可参考 add_mark 的使用方式。
- 注意事项
  - 坐标基于 PyMuPDF 的 insert_text 坐标系，左上角为原点。
  - 字体渲染效果取决于系统可用字体。
- 错误处理
  - 字体缺失或坐标非法可能抛错。
- 性能建议
  - 单次添加水印开销较小；批量处理时可考虑批量化调用。

```mermaid
flowchart TD
S(["进入add_text_watermark"]) --> Defaults["设置point/text/output_file等默认值"]
Defaults --> Call["调用popdf.add_text_watermark(...)"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:228-258](file://office/api/pdf.py#L228-L258)

章节来源
- [office/api/pdf.py:228-258](file://office/api/pdf.py#L228-L258)

### merge2pdf（合并PDF）
- 功能：合并多个 PDF 为一个文件。
- 参数
  - input_file_list: list，可选。PDF 路径列表。
  - output_file: str，可选。输出 PDF 路径。
  - one_by_one: list，可选。已弃用，映射到 input_file_list。
  - output: str，可选。已弃用，映射到 output_file。
- 默认值：若未提供 output_file，则为 './merged.pdf'。
- 返回值：None。
- 使用示例
  - 见 [examples/popdf/合并PDF.py:22-25](file://examples/popdf/合并PDF.py#L22-L25)。
- 注意事项
  - 使用 one_by_one/output 会触发弃用警告，建议改用 input_file_list/output_file。
- 错误处理
  - 输入列表为空或文件不存在会抛错。
- 性能建议
  - 合并大量小文件时注意磁盘 I/O；必要时分批合并。

```mermaid
flowchart TD
S(["进入merge2pdf"]) --> DepCheck["检查one_by_one/output是否传入"]
DepCheck --> |是| Warn["发出弃用警告并映射到新参数"]
DepCheck --> |否| Next["继续"]
Next --> DefOut["若未提供output_file则设为'./merged.pdf'"]
DefOut --> Call["调用popdf.merge2pdf(input_file_list,output_file)"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:260-299](file://office/api/pdf.py#L260-L299)

章节来源
- [office/api/pdf.py:260-299](file://office/api/pdf.py#L260-L299)
- [examples/popdf/合并PDF.py:22-25](file://examples/popdf/合并PDF.py#L22-L25)

### del4pdf（删除页面）
- 功能：删除 PDF 中的指定页面。
- 参数
  - input_file: str，可选。PDF 输入路径。
  - output_file: str，可选。输出 PDF 路径。
  - page_nums: list，可选。要删除的页码列表。
- 默认值：无。
- 返回值：None。
- 使用示例
  - 仓库未提供直接示例，可通过传入 page_nums 控制删除范围。
- 注意事项
  - 页码索引规则需与 popdf 保持一致。
- 错误处理
  - 页码越界或输入文件损坏会抛错。
- 性能建议
  - 删除少量页面开销较低；大批量删除建议分批处理。

```mermaid
flowchart TD
S(["进入del4pdf"]) --> Call["调用popdf.del4pdf(page_nums,input_file,output_file)"]
Call --> E(["返回None"])
```

图表来源
- [office/api/pdf.py:301-318](file://office/api/pdf.py#L301-L318)

章节来源
- [office/api/pdf.py:301-318](file://office/api/pdf.py#L301-L318)

### 其他相关函数（补充参考）
- add_img_water：添加图片水印。
- add_watermark：旧接口别名，等价于 add_text_watermark，已标记弃用。
- add_mark / add_watermark_by_parameters：带参数的水印添加，内部统一收敛到后者。

章节来源
- [office/api/pdf.py:320-474](file://office/api/pdf.py#L320-L474)

## 依赖关系分析
- office.api.pdf 作为统一 API 层，负责参数兼容、默认值处理与弃用警告。
- 实际 PDF 处理能力由 popdf 提供，包括格式转换、加密解密、水印、合并、拆分等。

```mermaid
graph LR
API["office.api.pdf"] --> POPDF["popdf"]
EX["examples/popdf/*.py"] --> API
```

图表来源
- [office/api/pdf.py:1-474](file://office/api/pdf.py#L1-L474)

章节来源
- [office/api/pdf.py:1-474](file://office/api/pdf.py#L1-L474)

## 性能与优化建议
- 批量处理
  - 合并、拆分、转换等操作涉及大量 I/O，建议分批处理，避免一次性加载过大文件。
- 资源占用
  - 将 PDF 转为图片时，合并为单张图会显著增加内存占用，建议按需关闭 merge。
- 并发控制
  - 避免在同一进程内并发执行多个重型 PDF 操作，防止 CPU/内存峰值过高。
- 路径与权限
  - 确保输出目录存在且有写权限，减少因权限问题导致的重试与失败。
- 弃用参数
  - 尽快迁移到新参数名，避免弃用警告带来的额外开销与潜在兼容性问题。
- 默认输出路径优化
  - pdf2imgs 现在会自动选择合适的默认输出路径（合并模式 ./pdf2imgs.png，目录模式 ./），减少了手动配置的需要。
  - pdf2docx 批量转换时，未指定 output_path 会自动使用 input_path，与单文件行为保持一致。

[本节为通用指导，无需引用具体文件]

## 故障排查指南
- 常见错误
  - 输入文件不存在：检查路径是否正确，确认文件存在且可读。
  - 输出路径不可写：检查目录权限，确保有写权限。
  - 密码错误：加密/解密时确认密码正确。
  - 字体缺失：添加文本水印时，确认系统安装了所需字体。
  - pdf2imgs 参数错误：确保使用 output_file 而非 output_path 参数。
- 调试建议
  - 捕获异常并打印堆栈，定位具体失败步骤。
  - 逐步缩小参数范围，验证最小可复现用例。
- 兼容性
  - 旧参数（如 file_path、pdf_path、out_dir、one_by_one、output、pdf_file_in 等）仍可使用，但会触发弃用警告，建议替换为新参数。
- 版本更新影响
  - pdf2imgs 现已修复参数名不一致导致的崩溃问题，统一使用 output_file 参数。
  - pdf2docx 批量转换条件已放宽，只要 input_path 非空即可执行，未指定 output_path 时默认使用 input_path。

章节来源
- [office/api/pdf.py:48-474](file://office/api/pdf.py#L48-L474)

## 结论
本 API 层为 PDF 处理提供了简洁一致的调用入口，屏蔽了底层 popdf 的差异，并通过参数兼容与默认值降低使用门槛。推荐在新代码中使用最新参数命名，关注性能与错误处理，以获得更稳定高效的 PDF 处理能力。最近的更新改进了 pdf2imgs 和 pdf2docx 的行为，使其更加健壮和用户友好。

[本节为总结性内容，无需引用具体文件]