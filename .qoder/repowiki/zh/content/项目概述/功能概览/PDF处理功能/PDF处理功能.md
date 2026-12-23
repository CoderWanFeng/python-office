# PDF处理功能

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [skills/pdf/__init__.py](file://skills/pdf/__init__.py)
- [examples/popdf/pdf_demo.py](file://examples/popdf/pdf_demo.py)
- [office/lib/pdf/add_watermark_service.py](file://office/lib/pdf/add_watermark_service.py)
- [office/lib/ppt/ppt2pdf_service.py](file://office/lib/ppt/ppt2pdf_service.py)
- [office/lib/utils/pandas_mem.py](file://office/lib/utils/pandas_mem.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与使用建议](#性能与使用建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本章节面向Python-Office的PDF处理模块，系统梳理并说明其提供的PDF相关能力：pdf2docx（PDF转Word）、pdf2imgs（PDF转图片）、txt2pdf（文本转PDF）、encrypt4pdf（PDF加密）、decrypt4pdf（PDF解密）、split4pdf（PDF拆分）、del4pdf（删除页面）、add_text_watermark（文字水印）、add_img_water（图片水印）、merge2pdf（合并PDF）等。文档围绕API接口、参数配置与实际应用场景展开，帮助读者快速上手并正确调用各能力。

## 项目结构
PDF处理功能在仓库中采用“API层 + Skills层”的组织方式：
- API层：统一对外暴露函数，封装参数兼容与默认值处理，最终委托底层popdf库执行具体逻辑。
- Skills层：以独立子包形式对每个技能进行再导出，便于按功能维度导入与组织。

```mermaid
graph TB
subgraph "API层"
api_pdf["office/api/pdf.py<br/>统一PDF处理API"]
end
subgraph "Skills层"
s_all["skills/pdf/__init__.py<br/>统一导出所有PDF技能"]
s_pdf2docx["skills/pdf/pdf2docx/__init__.py"]
s_pdf2imgs["skills/pdf/pdf2imgs/__init__.py"]
s_txt2pdf["skills/pdf/txt2pdf/__init__.py"]
s_encrypt["skills/pdf/encrypt4pdf/__init__.py"]
s_decrypt["skills/pdf/decrypt4pdf/__init__.py"]
s_split["skills/pdf/split4pdf/__init__.py"]
s_del["skills/pdf/del4pdf/__init__.py"]
s_text_wm["skills/pdf/add_text_watermark/__init__.py"]
s_img_wm["skills/pdf/add_img_water/__init__.py"]
s_merge["skills/pdf/merge2pdf/__init__.py"]
s_add_wm["skills/pdf/add_watermark/__init__.py"]
s_add_mark["skills/pdf/add_mark/__init__.py"]
s_add_params["skills/pdf/add_watermark_by_parameters/__init__.py"]
end
api_pdf --> s_all
s_all --> s_pdf2docx
s_all --> s_pdf2imgs
s_all --> s_txt2pdf
s_all --> s_encrypt
s_all --> s_decrypt
s_all --> s_split
s_all --> s_del
s_all --> s_text_wm
s_all --> s_img_wm
s_all --> s_merge
s_all --> s_add_wm
s_all --> s_add_mark
s_all --> s_add_params
```

图表来源
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

章节来源
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 核心组件
本节概述PDF处理模块的核心API函数及其职责边界。所有函数均位于API层，负责参数校验、兼容性处理与默认值设置，并将实际工作委托给底层popdf库。

- pdf2docx：将PDF转换为Word文档；支持多种输入输出路径组合，兼容旧版参数。当仅传入input_file时，默认在同目录生成同名.docx文件。
- pdf2imgs：将PDF逐页或合并为图片；支持是否合并为一张图的开关。
- txt2pdf：将纯文本文件转换为PDF；提供默认输出文件名。
- encrypt4pdf：为PDF设置用户密码进行加密。
- decrypt4pdf：使用密码对受保护的PDF进行解密。
- split4pdf：按页码范围拆分PDF。
- del4pdf：删除指定页码的页面。
- add_text_watermark：添加文本水印，支持位置、字体、字号、颜色等参数。
- add_img_water：添加图片水印。
- merge2pdf：合并多个PDF文件；兼容旧版参数。
- add_watermark：旧版别名，内部转发到add_text_watermark。
- add_mark / add_watermark_by_parameters：带参数的水印添加入口，内部收敛到同一实现。

章节来源
- [office/api/pdf.py:48-464](file://office/api/pdf.py#L48-L464)

## 架构总览
下图展示了从外部调用到内部实现的完整流程：上层通过API层函数调用，API层完成参数兼容与默认值处理后，调用底层popdf库执行具体操作。

```mermaid
sequenceDiagram
participant User as "用户代码"
participant API as "office.api.pdf"
participant Popdf as "popdf(底层库)"
User->>API : 调用任意PDF处理函数(如pdf2docx/pdf2imgs/...)
API->>API : 参数兼容处理/默认值设置
API->>Popdf : 调用对应实现函数
Popdf-->>API : 返回执行结果
API-->>User : 返回None或执行状态
```

图表来源
- [office/api/pdf.py:48-464](file://office/api/pdf.py#L48-L464)

## 详细组件分析

### pdf2docx（PDF转Word）
- 功能：将PDF转换为Word文档。
- 关键参数：
  - input_file：PDF文件路径
  - output_path：输出Word文件所在目录（与input_file组合生成输出文件名）
  - output_file：直接指定输出Word文件路径
  - file_path：已弃用，兼容旧版本自动映射到input_file
- 行为要点：
  - 当同时传入input_file与output_path时，自动拼接输出文件名。
  - 优先单个识别模式（input_file + output_file）。
  - 当仅传入input_file时，默认在同目录生成同名.docx文件。
  - 也支持批量路径模式（input_path + output_path）。
- 典型场景：
  - 将扫描版或排版复杂的PDF转为可编辑的Word文档，便于二次加工。

```mermaid
flowchart TD
Start(["进入 pdf2docx"]) --> CheckDeprecated["检查弃用参数 file_path"]
CheckDeprecated --> ModeA{"是否传入 input_file 且 output_path ?"}
ModeA --> |是| BuildOut["根据 input_file 名称构建 output_file"]
BuildOut --> CallPopdfA["调用 popdf.pdf2docx(input_file, output_file)"]
ModeA --> |否| ModeB{"是否传入 input_file 且 output_file ?"}
ModeB --> |是| CallPopdfB["调用 popdf.pdf2docx(input_file, output_file)"]
ModeB --> |否| ModeC{"是否仅传入 input_file ?"}
ModeC --> |是| DefaultOut["默认输出到同目录同名 .docx"]
DefaultOut --> CallPopdfD["调用 popdf.pdf2docx(input_file, output_file)"]
ModeC --> |否| ModeD{"是否传入 input_path 且 output_path ?"}
ModeD --> |是| CallPopdfC["调用 popdf.pdf2docx(input_path, output_path)"]
ModeD --> |否| End(["结束"])
```

图表来源
- [office/api/pdf.py:48-92](file://office/api/pdf.py#L48-L92)

章节来源
- [office/api/pdf.py:48-92](file://office/api/pdf.py#L48-L92)

### pdf2imgs（PDF转图片）
- 功能：将PDF转换为图片，可选择是否合并为一张图。
- 关键参数：
  - input_file：PDF文件路径
  - output_file：输出图片路径（目录或文件前缀）
  - merge：是否合并为一张图片
  - pdf_path/out_dir：已弃用，分别映射到input_file/output_file
- 典型场景：
  - 将PDF每页导出为PNG/JPG，用于预览、归档或进一步图像处理。

```mermaid
flowchart TD
Start(["进入 pdf2imgs"]) --> DeprecatedPdfPath["检查弃用参数 pdf_path"]
DeprecatedPdfPath --> DeprecatedOutDir["检查弃用参数 out_dir"]
DeprecatedOutDir --> CallPopdf["调用 popdf.pdf2imgs(input_file, output_path, merge)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:90-126](file://office/api/pdf.py#L90-L126)

章节来源
- [office/api/pdf.py:90-126](file://office/api/pdf.py#L90-L126)

### txt2pdf（文本转PDF）
- 功能：将纯文本文件转换为PDF。
- 关键参数：
  - input_file：文本文件路径
  - output_file：输出PDF路径（默认txt2pdf.pdf）
- 典型场景：
  - 将日志、报告草稿等文本内容快速生成PDF以便分发。

```mermaid
flowchart TD
Start(["进入 txt2pdf"]) --> DefaultOut["若未指定 output_file 则设为默认值"]
DefaultOut --> CallPopdf["调用 popdf.txt2pdf(input_file, output_file)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:128-146](file://office/api/pdf.py#L128-L146)

章节来源
- [office/api/pdf.py:128-146](file://office/api/pdf.py#L128-L146)

### split4pdf（PDF拆分）
- 功能：按页码范围拆分PDF。
- 关键参数：
  - input_file：PDF文件路径
  - output_file：输出拆分后的PDF路径（默认./output_path/split_pdf.pdf）
  - from_page/to_page：起始页与结束页（-1表示首尾）
- 典型场景：
  - 将长文档按章节拆分为多份PDF，便于分发给不同读者。

```mermaid
flowchart TD
Start(["进入 split4pdf"]) --> DefaultOut["若未指定 output_file 则设为默认值"]
DefaultOut --> CallPopdf["调用 popdf.split4pdf(input_file, output_file, from_page, to_page)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:148-169](file://office/api/pdf.py#L148-L169)

章节来源
- [office/api/pdf.py:148-169](file://office/api/pdf.py#L148-L169)

### encrypt4pdf（PDF加密）
- 功能：为PDF设置用户密码进行加密。
- 关键参数：
  - password：加密密码
  - input_file/output_file：输入/输出PDF路径
  - input_path/output_path：全路径形式的输入/输出路径
- 典型场景：
  - 保护敏感PDF不被未授权访问。

```mermaid
flowchart TD
Start(["进入 encrypt4pdf"]) --> CallPopdf["调用 popdf.encrypt4pdf(password, input_file, output_file, input_path, output_path)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:171-195](file://office/api/pdf.py#L171-L195)

章节来源
- [office/api/pdf.py:171-195](file://office/api/pdf.py#L171-L195)

### decrypt4pdf（PDF解密）
- 功能：使用密码对受保护的PDF进行解密。
- 关键参数：
  - password：解密密码
  - input_file/output_file：输入/输出PDF路径
  - input_path/output_path：全路径形式的输入/输出路径
- 典型场景：
  - 批量解锁历史加密PDF，便于后续处理。

```mermaid
flowchart TD
Start(["进入 decrypt4pdf"]) --> CallPopdf["调用 popdf.decrypt4pdf(password, input_file, output_file, input_path, output_path)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:197-216](file://office/api/pdf.py#L197-L216)

章节来源
- [office/api/pdf.py:197-216](file://office/api/pdf.py#L197-L216)

### add_text_watermark（文字水印）
- 功能：在PDF中添加文本水印。
- 关键参数：
  - input_file：PDF文件路径
  - point：水印坐标（默认(30,30)）
  - text：水印文本（默认python-office）
  - output_file：输出PDF路径（默认./pdf_watermark.pdf）
  - fontname/fontsize/color：字体名、字号、颜色
- 典型场景：
  - 为合同、报表等文档添加版权或机密标识。

```mermaid
flowchart TD
Start(["进入 add_text_watermark"]) --> Defaults["设置默认 output_file 与 point"]
Defaults --> CallPopdf["调用 popdf.add_text_watermark(...)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:218-248](file://office/api/pdf.py#L218-L248)

章节来源
- [office/api/pdf.py:218-248](file://office/api/pdf.py#L218-L248)

### add_img_water（图片水印）
- 功能：为PDF添加图片水印。
- 关键参数：
  - input_file：PDF文件路径
  - mark_file：水印图片路径
  - output_file：输出PDF路径
  - pdf_file_in/pdf_file_mark/pdf_file_out：已弃用，分别映射到input_file/mark_file/output_file
- 典型场景：
  - 为PDF添加企业Logo或防伪标记。

```mermaid
flowchart TD
Start(["进入 add_img_water"]) --> DeprecatedParams["检查弃用参数并映射到新参数"]
DeprecatedParams --> CallPopdf["调用 popdf.add_img_water(pdf_file_in, pdf_file_mark, pdf_file_out)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:310-353](file://office/api/pdf.py#L310-L353)

章节来源
- [office/api/pdf.py:310-353](file://office/api/pdf.py#L310-L353)

### merge2pdf（合并PDF）
- 功能：合并多个PDF文件。
- 关键参数：
  - input_file_list：PDF文件路径列表
  - output_file：合并后输出PDF路径（默认./merged.pdf）
  - one_by_one/output：已弃用，分别映射到input_file_list/output_file
- 典型场景：
  - 将多份PDF合并为一份，便于归档或发送。

```mermaid
flowchart TD
Start(["进入 merge2pdf"]) --> DeprecatedParams["检查弃用参数并映射到新参数"]
DeprecatedParams --> DefaultOut["若未指定 output_file 则设为默认值"]
DefaultOut --> CallPopdf["调用 popdf.merge2pdf(input_file_list, output_file)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:250-289](file://office/api/pdf.py#L250-289)

章节来源
- [office/api/pdf.py:250-289](file://office/api/pdf.py#L250-289)

### del4pdf（删除页面）
- 功能：删除PDF中的指定页面。
- 关键参数：
  - input_file：PDF文件路径
  - output_file：输出PDF路径
  - page_nums：要删除的页码列表
- 典型场景：
  - 移除多余封面、附录或空白页。

```mermaid
flowchart TD
Start(["进入 del4pdf"]) --> CallPopdf["调用 popdf.del4pdf(page_nums, input_file, output_file)"]
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:291-308](file://office/api/pdf.py#L291-L308)

章节来源
- [office/api/pdf.py:291-308](file://office/api/pdf.py#L291-L308)

### add_watermark（旧版别名）
- 功能：旧版水印接口，内部转发到add_text_watermark。
- 关键参数：与add_text_watermark一致。
- 注意：该函数会发出弃用警告，建议使用add_text_watermark。

```mermaid
flowchart TD
Start(["进入 add_watermark"]) --> Warn["发出弃用警告"]
Warn --> Delegate["转发到 add_text_watermark(...)"]
Delegate --> End(["结束"])
```

图表来源
- [office/api/pdf.py:355-383](file://office/api/pdf.py#L355-L383)

章节来源
- [office/api/pdf.py:355-383](file://office/api/pdf.py#L355-L383)

### add_mark / add_watermark_by_parameters（带参数水印）
- 功能：提供带参数的水印添加入口，内部统一收敛到add_watermark_by_parameters。
- 关键参数：
  - input_file：PDF文件路径
  - mark_str：水印文本
  - output_path：保存目录
  - output_file：输出文件名
  - pdf_file/output_file_name：已弃用，分别映射到input_file/output_file
- 典型场景：
  - 需要更灵活地控制水印输出路径与文件名的场景。

```mermaid
flowchart TD
Start(["进入 add_mark"]) --> DeprecatedParams["检查弃用参数并映射到新参数"]
DeprecatedParams --> Delegate["转发到 add_watermark_by_parameters(...)"]
Delegate --> End(["结束"])
```

图表来源
- [office/api/pdf.py:387-424](file://office/api/pdf.py#L387-L424)
- [office/api/pdf.py:428-464](file://office/api/pdf.py#L428-L464)

章节来源
- [office/api/pdf.py:387-424](file://office/api/pdf.py#L387-L424)
- [office/api/pdf.py:428-464](file://office/api/pdf.py#L428-L464)

## 依赖关系分析
- API层依赖：
  - 所有PDF处理函数均依赖popdf库执行具体逻辑。
- Skills层依赖：
  - skills/pdf/__init__.py统一导出所有PDF技能，每个子包仅做简单重导出。
- 示例引用：
  - examples/popdf/pdf_demo.py演示了通过office.pdf调用水印功能的用法。

```mermaid
graph LR
Example["examples/popdf/pdf_demo.py"] --> OfficeApi["office.api.pdf"]
OfficeApi --> Popdf["popdf(底层库)"]
SkillsInit["skills/pdf/__init__.py"] --> OfficeApi
```

图表来源
- [examples/popdf/pdf_demo.py:1-7](file://examples/popdf/pdf_demo.py#L1-L7)
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

章节来源
- [examples/popdf/pdf_demo.py:1-7](file://examples/popdf/pdf_demo.py#L1-L7)
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 性能与使用建议
- 批量处理：
  - 对于大量PDF转换或合并任务，建议先收集路径列表，再批量调用API，减少重复初始化开销。
- 内存占用：
  - 大PDF转图片或合并时可能产生较大临时数据，建议在服务器端分配足够内存，并避免并发过高导致OOM。
- 路径与权限：
  - 确保输出目录存在且有写入权限；必要时在调用前创建目录。
- 弃用参数：
  - 尽量避免使用被标记为弃用的参数，以减少未来升级带来的兼容性问题。
- 加密PDF处理：
  - 当对加密PDF进行水印等操作时，若密码错误，底层服务会返回False而非抛出异常，调用方应基于返回值判断是否需要重试或提示用户重新输入密码。
- PPT转PDF资源释放：
  - ppt2pdf在PowerPoint打开或另存失败时也会退出程序，避免遗留隐藏的PowerPoint进程。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 常见错误与定位：
  - 参数弃用警告：当使用pdf_path、out_dir、one_by_one、output、pdf_file_in、pdf_file_mark、pdf_file_out、pdf_file、output_file_name等旧参数时会触发DeprecationWarning。请迁移至新参数。
  - 输出路径为空：部分函数在未显式指定output_file时会使用默认路径，确认默认路径是否符合预期。
  - 水印位置异常：add_text_watermark默认point为(30,30)，如需调整位置请显式传入point。
  - 加密PDF解密失败：当对加密PDF进行水印等操作时，若密码错误，底层服务会返回False。调用方应捕获该情况并提示用户重新输入密码。
  - PPT转PDF残留进程：ppt2pdf已通过try/finally确保无论成功失败都会退出PowerPoint应用，避免遗留隐藏进程。
- 调试建议：
  - 逐步缩小问题范围：先验证输入文件是否存在且可读，再检查输出路径是否可写。
  - 单独调用底层popdf函数：若API层正常但结果异常，可尝试直接调用popdf对应函数以定位是否为第三方库问题。
  - 检查可选依赖：PDF水印功能依赖reportlab、PyPDF2和tqdm，缺失时将抛出MissingDependencyError，请按提示安装依赖。

章节来源
- [office/api/pdf.py:48-464](file://office/api/pdf.py#L48-L464)
- [office/lib/pdf/add_watermark_service.py:24-37](file://office/lib/pdf/add_watermark_service.py#L24-L37)
- [office/lib/pdf/add_watermark_service.py:101-111](file://office/lib/pdf/add_watermark_service.py#L101-L111)
- [office/lib/ppt/ppt2pdf_service.py:20-36](file://office/lib/ppt/ppt2pdf_service.py#L20-L36)

## 结论
Python-Office的PDF处理模块通过统一的API层与清晰的Skills层组织，提供了覆盖格式转换、安全操作、页面管理与水印添加的完整能力集。API层对历史参数做了良好兼容，降低了迁移成本；Skills层则便于按功能维度复用与扩展。在实际项目中，建议优先使用新版参数与函数名，并结合业务场景选择合适的处理策略，以获得稳定高效的PDF处理能力。针对加密PDF的水印操作，当前实现会在密码错误时返回False，调用方应据此进行错误处理与用户提示。