# PDF操作示例

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [examples/popdf/PDF加密.py](file://examples/popdf/PDF加密.py)
- [examples/popdf/PDF解密.py](file://examples/popdf/PDF解密.py)
- [examples/popdf/pdf转word.py](file://examples/popdf/pdf转word.py)
- [examples/popdf/pdf转图片.py](file://examples/popdf/pdf转图片.py)
- [examples/popdf/TXT转PDF.py](file://examples/popdf/TXT转PDF.py)
- [examples/popdf/合并PDF.py](file://examples/popdf/合并PDF.py)
- [examples/popdf/PDF加水印.py](file://examples/popdf/PDF加水印.py)
- [office/lib/pdf/add_watermark_service.py](file://office/lib/pdf/add_watermark_service.py)
- [tests/test_code/test_pdf_add_watermark_behavior.py](file://tests/test_code/test_pdf_add_watermark_behavior.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与稳定性建议](#性能与稳定性建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：参数速查表](#附录参数速查表)

## 简介
本教程围绕 Python Office 的 PDF 处理能力，提供一套完整、可复现的操作示例，覆盖以下高频场景：
- PDF 加密与解密
- PDF 转 Word（pdf2docx）
- PDF 转图片（pdf2imgs）
- TXT 转 PDF（txt2pdf）
- 多 PDF 合并（merge2pdf）
- 添加水印（文本水印、图片水印、参数化水印）

每个示例均包含：
- 调用方式与参数说明
- 错误处理与边界条件
- 实际应用场景与最佳实践

## 项目结构
本项目将 PDF 相关能力集中在 office.api.pdf 模块中，对外暴露统一函数；示例脚本位于 examples/popdf 下，便于直接运行验证。

```mermaid
graph TB
subgraph "示例脚本"
E1["examples/popdf/PDF加密.py"]
E2["examples/popdf/PDF解密.py"]
E3["examples/popdf/pdf转word.py"]
E4["examples/popdf/pdf转图片.py"]
E5["examples/popdf/TXT转PDF.py"]
E6["examples/popdf/合并PDF.py"]
E7["examples/popdf/PDF加水印.py"]
end
subgraph "API层"
A["office/api/pdf.py"]
end
subgraph "实现层"
L["popdf (外部库)"]
W["office/lib/pdf/add_watermark_service.py"]
end
E1 --> A
E2 --> A
E3 --> A
E4 --> A
E5 --> A
E6 --> A
E7 --> A
A --> L
A --> W
```

**图示来源**
- [office/api/pdf.py:48-463](file://office/api/pdf.py#L48-L463)
- [examples/popdf/PDF加密.py:27-31](file://examples/popdf/PDF加密.py#L27-L31)
- [examples/popdf/PDF解密.py:3-7](file://examples/popdf/PDF解密.py#L3-L7)
- [examples/popdf/pdf转word.py:27-39](file://examples/popdf/pdf转word.py#L27-L39)
- [examples/popdf/pdf转图片.py:3-13](file://examples/popdf/pdf转图片.py#L3-L13)
- [examples/popdf/TXT转PDF.py:3-7](file://examples/popdf/TXT转PDF.py#L3-L7)
- [examples/popdf/合并PDF.py:21-25](file://examples/popdf/合并PDF.py#L21-L25)
- [examples/popdf/PDF加水印.py:3-7](file://examples/popdf/PDF加水印.py#L3-L7)

**章节来源**
- [office/api/pdf.py:1-463](file://office/api/pdf.py#L1-L463)
- [examples/popdf/PDF加密.py:1-31](file://examples/popdf/PDF加密.py#L1-L31)
- [examples/popdf/PDF解密.py:1-7](file://examples/popdf/PDF解密.py#L1-L7)
- [examples/popdf/pdf转word.py:1-40](file://examples/popdf/pdf转word.py#L1-L40)
- [examples/popdf/pdf转图片.py:1-13](file://examples/popdf/pdf转图片.py#L1-L13)
- [examples/popdf/TXT转PDF.py:1-7](file://examples/popdf/TXT转PDF.py#L1-L7)
- [examples/popdf/合并PDF.py:1-25](file://examples/popdf/合并PDF.py#L1-L25)
- [examples/popdf/PDF加水印.py:1-7](file://examples/popdf/PDF加水印.py#L1-L7)

## 核心组件
- API 入口：office.api.pdf 提供统一的 PDF 处理函数，内部委托 popdf 或专用服务完成具体逻辑。
- 关键函数：
  - pdf2docx：PDF 转 Word
  - pdf2imgs：PDF 转图片
  - txt2pdf：TXT 转 PDF
  - encrypt4pdf / decrypt4pdf：PDF 加密/解密
  - merge2pdf：合并多个 PDF
  - add_text_watermark / add_img_water / add_mark / add_watermark_by_parameters：多种水印方式

**章节来源**
- [office/api/pdf.py:48-463](file://office/api/pdf.py#L48-L463)

## 架构总览
下图展示了从示例脚本到 API 再到实现层的调用链路，以及水印处理的内部流程。

```mermaid
sequenceDiagram
participant Ex as "示例脚本"
participant API as "office/api/pdf.py"
participant Pop as "popdf(外部库)"
participant Svc as "add_watermark_service.py"
Note over Ex,API : 常规转换/合并/加密封解
Ex->>API : 调用对应函数(如 pdf2docx/pdf2imgs/txt2pdf/encrypt4pdf/decrypt4pdf/merge2pdf)
API->>Pop : 转发参数并执行
Pop-->>API : 返回结果/写入文件
Note over Ex,API : 水印处理
Ex->>API : add_mark / add_watermark_by_parameters
API->>Svc : 调用水印服务
Svc->>Svc : 读取输入PDF/水印PDF<br/>循环每页合并水印
Svc-->>Ex : 输出带水印PDF
```

**图示来源**
- [office/api/pdf.py:48-463](file://office/api/pdf.py#L48-L463)
- [office/lib/pdf/add_watermark_service.py:87-122](file://office/lib/pdf/add_watermark_service.py#L87-L122)

## 详细组件分析

### PDF 加密与解密
- 功能要点
  - 加密：为 PDF 设置用户密码，打开时需输入密码。
  - 解密：使用正确密码移除保护，生成无密码版本。
- 调用方式
  - 加密：参考示例脚本调用方式与参数。
  - 解密：参考示例脚本调用方式与参数。
- 参数说明
  - password：必填，用于加密或解密。
  - input_file / output_file：可选，指定输入/输出文件名（含路径）。
  - input_path / output_path：可选，指定输入/输出目录。
- 错误处理
  - 解密失败时，应捕获异常并提示密码错误或文件损坏。
  - 加密前建议校验输入文件存在且可读。
- 实际应用
  - 对敏感文档进行分发前加密。
  - 批量解密历史归档 PDF 以便后续处理。

```mermaid
flowchart TD
Start([开始]) --> CheckEncrypted{"是否已加密?"}
CheckEncrypted --> |是| GetPwd["获取密码"]
GetPwd --> TryDecrypt["尝试解密"]
TryDecrypt --> Success{"成功?"}
Success --> |是| WriteOut["写出无密码PDF"]
Success --> |否| ErrPwd["提示密码错误"]
CheckEncrypted --> |否| DirectOpen["直接访问内容"]
WriteOut --> End([结束])
ErrPwd --> End
DirectOpen --> End
```

**图示来源**
- [office/lib/pdf/add_watermark_service.py:96-107](file://office/lib/pdf/add_watermark_service.py#L96-L107)

**章节来源**
- [examples/popdf/PDF加密.py:27-31](file://examples/popdf/PDF加密.py#L27-L31)
- [examples/popdf/PDF解密.py:3-7](file://examples/popdf/PDF解密.py#L3-L7)
- [office/api/pdf.py:171-215](file://office/api/pdf.py#L171-L215)

### PDF 转 Word（pdf2docx）
- 功能要点
  - 将 PDF 转换为可编辑的 Word 文档。
  - 支持 Windows/macOS/Linux 不同平台用法差异。
- 调用方式
  - 通过 office.pdf.pdf2docx 传入输入 PDF 与输出目录。
- 参数说明
  - input_file / file_path：输入 PDF 路径（兼容旧参数）。
  - output_path：输出目录，默认在当前目录生成同名 docx。
- 注意事项
  - Mac/Linux 用户可直接使用 popdf 库进行转换。
  - 复杂排版可能无法完全还原，需人工校对。

```mermaid
flowchart TD
Start([开始]) --> ReadPDF["读取PDF"]
ReadPDF --> Convert["解析并重建Word结构"]
Convert --> WriteDOCX["写出.docx文件"]
WriteDOCX --> End([结束])
```

**图示来源**
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)

**章节来源**
- [examples/popdf/pdf转word.py:27-39](file://examples/popdf/pdf转word.py#L27-L39)
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)

### PDF 转图片（pdf2imgs）
- 功能要点
  - 将 PDF 的每一页渲染为图片，可选择合并为一张长图。
- 调用方式
  - 通过 office.pdf.pdf2imgs 传入 PDF 路径与输出目录。
- 参数说明
  - input_file / pdf_path：输入 PDF 路径（兼容旧参数）。
  - output_file / out_dir：输出图片目录（兼容旧参数）。
  - merge：是否合并为一张图片。
- 注意事项
  - 大尺寸 PDF 转图会占用较多内存与磁盘空间。
  - 分辨率与清晰度受渲染引擎影响。

```mermaid
flowchart TD
Start([开始]) --> LoadPDF["加载PDF"]
LoadPDF --> RenderPages["逐页渲染为图片"]
RenderPages --> MergeOpt{"是否合并?"}
MergeOpt --> |是| MergeImg["拼接为单张长图"]
MergeOpt --> |否| SaveEach["保存每页图片"]
MergeImg --> End([结束])
SaveEach --> End
```

**图示来源**
- [office/api/pdf.py:90-125](file://office/api/pdf.py#L90-L125)

**章节来源**
- [examples/popdf/pdf转图片.py:3-13](file://examples/popdf/pdf转图片.py#L3-L13)
- [office/api/pdf.py:90-125](file://office/api/pdf.py#L90-L125)

### TXT 转 PDF（txt2pdf）
- 功能要点
  - 将纯文本文件转换为 PDF。
- 调用方式
  - 通过 office.pdf.txt2pdf 传入文本路径与输出 PDF 路径。
- 参数说明
  - input_file：输入 TXT 路径。
  - output_file：输出 PDF 路径，默认 txt2pdf.pdf。
- 注意事项
  - 文本编码需与系统一致，避免乱码。
  - 长文本分页由渲染器自动处理。

```mermaid
flowchart TD
Start([开始]) --> ReadTxt["读取TXT文本"]
ReadTxt --> Layout["按段落/换行布局"]
Layout --> RenderPDF["渲染为PDF"]
RenderPDF --> End([结束])
```

**图示来源**
- [office/api/pdf.py:128-145](file://office/api/pdf.py#L128-L145)

**章节来源**
- [examples/popdf/TXT转PDF.py:3-7](file://examples/popdf/TXT转PDF.py#L3-L7)
- [office/api/pdf.py:128-145](file://office/api/pdf.py#L128-L145)

### 合并 PDF（merge2pdf）
- 功能要点
  - 将多个 PDF 按顺序合并为一个 PDF。
- 调用方式
  - 通过 office.pdf.merge2pdf 传入文件列表与输出文件名。
- 参数说明
  - input_file_list / one_by_one：待合并的 PDF 路径列表（兼容旧参数）。
  - output_file / output：输出 PDF 文件名（必填，若未传则使用默认名）。
- 注意事项
  - 合并顺序即列表顺序。
  - 大文件合并需注意内存与临时空间。

```mermaid
flowchart TD
Start([开始]) --> ValidateList["校验文件列表"]
ValidateList --> OpenFiles["依次打开PDF"]
OpenFiles --> Concat["拼接页面流"]
Concat --> WriteMerged["写出合并后的PDF"]
WriteMerged --> End([结束])
```

**图示来源**
- [office/api/pdf.py:250-288](file://office/api/pdf.py#L250-L288)

**章节来源**
- [examples/popdf/合并PDF.py:21-25](file://examples/popdf/合并PDF.py#L21-L25)
- [office/api/pdf.py:250-288](file://office/api/pdf.py#L250-L288)

### 添加水印
- 功能要点
  - 支持文本水印、图片水印与参数化水印。
  - 文本水印可配置字体、字号、颜色与位置。
  - 图片水印会将水印页叠加至目标 PDF 每一页。
- 调用方式
  - 文本水印：office.pdf.add_text_watermark
  - 图片水印：office.pdf.add_img_water
  - 参数化水印：office.pdf.add_mark 或 office.pdf.add_watermark_by_parameters
- 参数说明
  - add_text_watermark：point/text/fontname/fontsize/color/output_file/input_file
  - add_img_water：input_file/mark_file/output_file
  - add_mark/add_watermark_by_parameters：input_file/mark_str/output_path/output_file
- 错误处理与健壮性
  - 水印服务在遇到加密 PDF 时会提示输入密码并尝试解密。
  - 空页水印 PDF 会被拒绝，避免 IndexError。
  - 文件流在异常路径也会关闭，防止资源泄漏。

```mermaid
classDiagram
class WatermarkService {
+read_input_pdf()
+read_watermark_pdf()
+check_encrypted()
+loop_pages()
+merge_and_compress()
+write_output()
}
class AddTextWatermark {
+set_font()
+set_position()
+render_text()
}
class AddImageWatermark {
+load_image_page()
+overlay_per_page()
}
WatermarkService <.. AddTextWatermark : "组合使用"
WatermarkService <.. AddImageWatermark : "组合使用"
```

**图示来源**
- [office/lib/pdf/add_watermark_service.py:87-122](file://office/lib/pdf/add_watermark_service.py#L87-L122)
- [office/api/pdf.py:218-247](file://office/api/pdf.py#L218-L247)
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)
- [office/api/pdf.py:387-463](file://office/api/pdf.py#L387-L463)

**章节来源**
- [examples/popdf/PDF加水印.py:3-7](file://examples/popdf/PDF加水印.py#L3-L7)
- [office/api/pdf.py:218-247](file://office/api/pdf.py#L218-L247)
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)
- [office/api/pdf.py:387-463](file://office/api/pdf.py#L387-L463)
- [office/lib/pdf/add_watermark_service.py:87-122](file://office/lib/pdf/add_watermark_service.py#L87-L122)
- [tests/test_code/test_pdf_add_watermark_behavior.py:1-54](file://tests/test_code/test_pdf_add_watermark_behavior.py#L1-L54)

## 依赖关系分析
- 外部依赖
  - popdf：承担大部分 PDF 转换、加密解密、合并等底层能力。
  - PyPDF2/reportlab/tqdm：在水印服务中被动态加载，用于 PDF 读写与进度显示。
- 耦合与内聚
  - office.api.pdf 作为薄封装层，职责清晰，内聚度高。
  - 水印服务独立于通用转换逻辑，便于扩展与维护。
- 潜在风险
  - 第三方库版本差异可能导致行为不一致，建议在 CI 中固定依赖版本。
  - 大文件处理需关注内存峰值与 I/O 瓶颈。

```mermaid
graph LR
API["office/api/pdf.py"] --> Pop["popdf"]
API --> Svc["add_watermark_service.py"]
Svc --> PyPDF2["PyPDF2"]
Svc --> ReportLab["reportlab"]
Svc --> TQDM["tqdm"]
```

**图示来源**
- [office/api/pdf.py:42-46](file://office/api/pdf.py#L42-L46)
- [office/lib/pdf/add_watermark_service.py:87-122](file://office/lib/pdf/add_watermark_service.py#L87-L122)

**章节来源**
- [office/api/pdf.py:42-46](file://office/api/pdf.py#L42-L46)
- [office/lib/pdf/add_watermark_service.py:87-122](file://office/lib/pdf/add_watermark_service.py#L87-L122)

## 性能与稳定性建议
- 批量处理
  - 合并与转图建议使用分块/批处理策略，避免一次性加载超大 PDF。
- 内存管理
  - 转图时控制并发度，限制同时渲染页数。
  - 水印处理尽量复用对象，减少重复 IO。
- 文件系统
  - 确保输出目录存在且有写权限。
  - 使用临时目录存放中间产物，完成后清理。
- 兼容性
  - 针对 Windows/Mac/Linux 的平台差异，优先使用跨平台 API。
  - 对旧参数保持兼容的同时，逐步迁移到新参数。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 解密失败
  - 现象：提示密码错误或无法访问内容。
  - 排查：确认密码是否正确；检查文件是否损坏；查看水印服务中的解密异常分支。
- 水印为空或报错
  - 现象：空页水印导致索引越界或输出异常。
  - 排查：确保水印 PDF 至少包含一页；参考测试用例中对空页的处理。
- 文件流未关闭
  - 现象：长时间运行后出现句柄泄露。
  - 排查：确认所有打开的文件流在正常与异常路径均被关闭。
- 路径与权限
  - 现象：找不到文件或写入失败。
  - 排查：检查路径是否存在、大小写与分隔符；确认输出目录权限。

**章节来源**
- [office/lib/pdf/add_watermark_service.py:96-107](file://office/lib/pdf/add_watermark_service.py#L96-L107)
- [tests/test_code/test_pdf_add_watermark_behavior.py:1-54](file://tests/test_code/test_pdf_add_watermark_behavior.py#L1-L54)

## 结论
通过 office.api.pdf 提供的统一接口，结合 examples/popdf 下的示例脚本，可以快速完成 PDF 的加密解密、格式转换、合并与水印等常见任务。遵循本文的参数说明、错误处理与性能建议，可在生产环境中稳定高效地处理各类 PDF 需求。

[本节为总结性内容，不直接分析具体文件]

## 附录：参数速查表
- pdf2docx
  - 输入：input_file/file_path
  - 输出：output_path
- pdf2imgs
  - 输入：input_file/pdf_path
  - 输出：output_file/out_dir
  - 选项：merge
- txt2pdf
  - 输入：input_file
  - 输出：output_file
- encrypt4pdf / decrypt4pdf
  - 必填：password
  - 可选：input_file/output_file/input_path/output_path
- merge2pdf
  - 输入：input_file_list/one_by_one
  - 输出：output_file/output
- add_text_watermark
  - 输入：input_file
  - 水印：text/fontname/fontsize/color/point
  - 输出：output_file
- add_img_water
  - 输入：input_file/mark_file
  - 输出：output_file
- add_mark / add_watermark_by_parameters
  - 输入：input_file/mark_str
  - 输出：output_path/output_file

**章节来源**
- [office/api/pdf.py:48-463](file://office/api/pdf.py#L48-L463)