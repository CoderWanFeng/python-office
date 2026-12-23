# PDF格式转换

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [examples/popdf/pdf转word.py](file://examples/popdf/pdf转word.py)
- [examples/popdf/pdf转图片.py](file://examples/popdf/pdf转图片.py)
- [examples/popdf/TXT转PDF.py](file://examples/popdf/TXT转PDF.py)
- [skills/pdf/pdf2docx/SKILL.md](file://skills/pdf/pdf2docx/SKILL.md)
- [skills/pdf/pdf2imgs/SKILL.md](file://skills/pdf/pdf2imgs/SKILL.md)
- [skills/pdf/txt2pdf/SKILL.md](file://skills/pdf/txt2pdf/SKILL.md)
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
本章节聚焦于PDF格式转换的三大核心技能：
- pdf2docx（PDF转Word）
- pdf2imgs（PDF转图片）
- txt2pdf（文本转PDF）

文档将系统说明各功能的API接口、参数配置、输出格式支持、典型应用场景，并给出最佳实践、性能优化建议与常见问题解决方案。

## 项目结构
围绕PDF转换能力，仓库提供了三层组织：
- API层：统一对外暴露函数入口，负责参数兼容与转发
- Skills层：面向AI/自动化场景的技能描述与调用约定
- Examples层：面向用户的示例脚本，演示常见用法

```mermaid
graph TB
A["示例脚本<br/>examples/popdf/*"] --> B["API层<br/>office/api/pdf.py"]
B --> C["底层库<br/>popdf"]
D["Skills描述<br/>skills/pdf/*/SKILL.md"] --> B
```

图表来源
- [office/api/pdf.py:48-145](file://office/api/pdf.py#L48-L145)
- [skills/pdf/pdf2docx/SKILL.md:18-40](file://skills/pdf/pdf2docx/SKILL.md#L18-L40)
- [skills/pdf/pdf2imgs/SKILL.md:18-39](file://skills/pdf/pdf2imgs/SKILL.md#L18-L39)
- [skills/pdf/txt2pdf/SKILL.md:18-35](file://skills/pdf/txt2pdf/SKILL.md#L18-L35)

章节来源
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [skills/pdf/pdf2docx/SKILL.md:1-60](file://skills/pdf/pdf2docx/SKILL.md#L1-L60)
- [skills/pdf/pdf2imgs/SKILL.md:1-58](file://skills/pdf/pdf2imgs/SKILL.md#L1-L58)
- [skills/pdf/txt2pdf/SKILL.md:1-54](file://skills/pdf/txt2pdf/SKILL.md#L1-L54)

## 核心组件
本节对三个转换功能进行概览式说明，后续章节再深入展开。

- pdf2docx（PDF转Word）
  - 输入：PDF文件路径或批量输入文件夹
  - 输出：.docx文件路径或批量输出文件夹
  - 关键特性：兼容旧参数；支持单文件与批量模式；默认输出命名规则可定制
- pdf2imgs（PDF转图片）
  - 输入：PDF文件路径
  - 输出：图片目录或合并后的长图
  - 关键特性：支持按页拆分或合并为一张大图；兼容旧参数
- txt2pdf（文本转PDF）
  - 输入：文本文件路径
  - 输出：PDF文件路径（未指定时默认生成txt2pdf.pdf）
  - 关键特性：简单直接，适合日志/报告等纯文本归档

章节来源
- [office/api/pdf.py:48-145](file://office/api/pdf.py#L48-L145)
- [skills/pdf/pdf2docx/SKILL.md:30-40](file://skills/pdf/pdf2docx/SKILL.md#L30-L40)
- [skills/pdf/pdf2imgs/SKILL.md:30-39](file://skills/pdf/pdf2imgs/SKILL.md#L30-L39)
- [skills/pdf/txt2pdf/SKILL.md:29-35](file://skills/pdf/txt2pdf/SKILL.md#L29-L35)

## 架构总览
下图展示了从示例脚本到API再到底层库的调用链路，以及Skills文档如何与API对齐。

```mermaid
sequenceDiagram
participant EX as "示例脚本"
participant API as "office.api.pdf"
participant POPDF as "popdf(底层库)"
participant FS as "文件系统"
EX->>API : 调用转换函数(pdf2docx/pdf2imgs/txt2pdf)
API->>API : 参数校验/兼容处理
API->>POPDF : 转发至底层实现
POPDF->>FS : 读取输入/写入输出
FS-->>POPDF : 返回IO结果
POPDF-->>API : 返回执行结果
API-->>EX : 完成转换
```

图表来源
- [office/api/pdf.py:48-145](file://office/api/pdf.py#L48-L145)
- [examples/popdf/pdf转word.py:28-31](file://examples/popdf/pdf转word.py#L28-L31)
- [examples/popdf/pdf转图片.py:4-10](file://examples/popdf/pdf转图片.py#L4-L10)
- [examples/popdf/TXT转PDF.py:4-6](file://examples/popdf/TXT转PDF.py#L4-L6)

## 详细组件分析

### pdf2docx（PDF转Word）
- API签名与行为
  - 支持参数组合：
    - input_file + output_path：自动以输入文件名作为.docx输出名
    - input_file + output_file：精确控制输出文件
    - input_path + output_path：批量转换
  - 兼容旧参数 file_path，会发出弃用警告并映射到 input_file
- 参数说明
  - input_file：PDF文件路径
  - output_file：输出Word文件路径
  - input_path：批量输入目录
  - output_path：批量输出目录
  - file_path：已弃用，建议使用 input_file
- 返回值
  - None（直接落盘）
- 使用示例
  - 单文件：参考示例脚本调用方式
  - 批量：通过 input_path/output_path 指定目录
- 输出格式
  - .docx（可编辑Word文档）
- 典型场景
  - 合同/报告/手册等PDF转为可编辑Word，便于二次加工
- 最佳实践
  - 优先使用 input_file/output_file 明确输出路径
  - 批量转换时确保输入输出目录存在且权限正确
  - 避免使用已弃用的 file_path 参数

```mermaid
flowchart TD
Start(["进入 pdf2docx"]) --> CheckOld["检查是否传入已弃用参数 file_path"]
CheckOld --> |是| Warn1["发出弃用警告并映射到 input_file"]
CheckOld --> |否| Next1["继续"]
Warn1 --> Next1
Next1 --> Mode{"参数组合判断"}
Mode --> |input_file+output_path| AutoOut["自动生成输出文件名(.docx)"]
Mode --> |input_file+output_file| DirectOut["直接使用指定输出文件"]
Mode --> |input_path+output_path| Batch["批量转换"]
AutoOut --> CallPopdf["调用 popdf.pdf2docx"]
DirectOut --> CallPopdf
Batch --> CallPopdf
CallPopdf --> End(["结束"])
```

图表来源
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)

章节来源
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)
- [examples/popdf/pdf转word.py:28-31](file://examples/popdf/pdf转word.py#L28-L31)
- [skills/pdf/pdf2docx/SKILL.md:30-40](file://skills/pdf/pdf2docx/SKILL.md#L30-L40)

### pdf2imgs（PDF转图片）
- API签名与行为
  - 支持将PDF每页转换为图片，或合并为一张长图
  - 兼容旧参数 pdf_path/out_dir，会发出弃用警告并映射到 input_file/output_file
- 参数说明
  - input_file：PDF文件路径
  - output_file：输出图片目录或合并后图片路径
  - merge：是否合并为一张图片（默认False）
  - pdf_path：已弃用，建议使用 input_file
  - out_dir：已弃用，建议使用 output_file
- 返回值
  - None（直接落盘）
- 使用示例
  - 单页多图：merge=False，输出目录存放多张图片
  - 合并长图：merge=True，输出单张长图
- 输出格式
  - 图片（具体格式由底层渲染决定）
- 典型场景
  - 报表预览、缩略图生成、长文档截图归档
- 最佳实践
  - 大文档建议先评估内存占用，必要时分批次处理
  - 合并长图时注意分辨率与文件大小平衡

```mermaid
flowchart TD
Start(["进入 pdf2imgs"]) --> CheckOld["检查是否传入已弃用参数 pdf_path/out_dir"]
CheckOld --> |是| Warn2["发出弃用警告并映射到 input_file/output_file"]
CheckOld --> |否| Next2["继续"]
Warn2 --> Next2
Next2 --> MergeCheck{"merge是否为True"}
MergeCheck --> |是| MergeMode["合并为一张长图"]
MergeCheck --> |否| SplitMode["按页拆分为多张图片"]
MergeMode --> CallPopdf2["调用 popdf.pdf2imgs"]
SplitMode --> CallPopdf2
CallPopdf2 --> End2(["结束"])
```

图表来源
- [office/api/pdf.py:90-125](file://office/api/pdf.py#L90-L125)

章节来源
- [office/api/pdf.py:90-125](file://office/api/pdf.py#L90-L125)
- [examples/popdf/pdf转图片.py:4-10](file://examples/popdf/pdf转图片.py#L4-L10)
- [skills/pdf/pdf2imgs/SKILL.md:30-39](file://skills/pdf/pdf2imgs/SKILL.md#L30-L39)

### txt2pdf（文本转PDF）
- API签名与行为
  - 将文本文件转换为PDF
  - 未指定输出文件时，默认生成 txt2pdf.pdf
- 参数说明
  - input_file：文本文件路径
  - output_file：输出PDF文件路径（默认 'txt2pdf.pdf'）
- 返回值
  - None（直接落盘）
- 使用示例
  - 简单调用即可生成PDF
- 输出格式
  - .pdf
- 典型场景
  - 日志/清单/通知等纯文本内容归档为PDF
- 最佳实践
  - 明确指定输出路径，避免覆盖默认文件
  - 大批量文本建议分批处理，减少单次I/O压力

```mermaid
flowchart TD
Start3(["进入 txt2pdf"]) --> DefaultOut["若未指定 output_file，则设为默认值"]
DefaultOut --> CallPopdf3["调用 popdf.txt2pdf"]
CallPopdf3 --> End3(["结束"])
```

图表来源
- [office/api/pdf.py:128-145](file://office/api/pdf.py#L128-L145)

章节来源
- [office/api/pdf.py:128-145](file://office/api/pdf.py#L128-L145)
- [examples/popdf/TXT转PDF.py:4-6](file://examples/popdf/TXT转PDF.py#L4-L6)
- [skills/pdf/txt2pdf/SKILL.md:29-35](file://skills/pdf/txt2pdf/SKILL.md#L29-L35)

## 依赖关系分析
- 模块耦合
  - office.api.pdf 作为统一入口，封装参数兼容逻辑，并委托给 popdf 底层库
  - Skills文档与API保持一致的参数语义，便于AI/自动化场景识别与调用
- 外部依赖
  - popdf：提供实际的PDF处理能力（转换、加密解密、水印等）
- 潜在循环依赖
  - 当前结构清晰，未见循环导入风险

```mermaid
graph LR
API["office.api.pdf"] --> POPDF["popdf(底层库)"]
SKILLS["skills/pdf/* SKILL.md"] --> API
EXAMPLES["examples/popdf/*"] --> API
```

图表来源
- [office/api/pdf.py:48-145](file://office/api/pdf.py#L48-L145)
- [skills/pdf/pdf2docx/SKILL.md:55-59](file://skills/pdf/pdf2docx/SKILL.md#L55-L59)
- [skills/pdf/pdf2imgs/SKILL.md:55-57](file://skills/pdf/pdf2imgs/SKILL.md#L55-L57)
- [skills/pdf/txt2pdf/SKILL.md:51-53](file://skills/pdf/txt2pdf/SKILL.md#L51-L53)

章节来源
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)

## 性能与优化建议
- pdf2docx
  - 批量转换时，尽量使用 input_path/output_path 一次性处理，减少Python层循环开销
  - 合理设置输出目录，避免频繁磁盘抖动
- pdf2imgs
  - 大文档转图片时，根据需求选择 merge=True/False：
    - merge=True：适合长图展示，但可能产生超大图片文件
    - merge=False：便于分页浏览，但会产生大量小文件
  - 如需高分辨率，建议在业务层控制渲染质量（由底层库实现）
- txt2pdf
  - 文本量大时，建议分批写入不同PDF，降低单次内存占用
- 通用建议
  - 避免在高频循环中重复创建临时对象
  - 对并发任务进行限流，防止I/O瓶颈

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 弃用参数告警
  - 现象：运行时报 DeprecationWarning
  - 原因：使用了已弃用参数（如 file_path、pdf_path、out_dir 等）
  - 解决：替换为推荐参数（input_file、output_file 等）
- 输出路径问题
  - 现象：转换失败或输出为空
  - 原因：输出目录不存在或无写权限
  - 解决：提前创建目录并确保权限正确
- 默认输出覆盖
  - 现象：txt2pdf 生成 txt2pdf.pdf 覆盖已有文件
  - 解决：显式指定 output_file
- 批量转换异常
  - 现象：部分文件未转换
  - 原因：输入路径下包含非PDF文件或权限不足
  - 解决：过滤无效文件并检查权限

章节来源
- [office/api/pdf.py:68-88](file://office/api/pdf.py#L68-L88)
- [office/api/pdf.py:107-125](file://office/api/pdf.py#L107-L125)
- [office/api/pdf.py:142-145](file://office/api/pdf.py#L142-L145)

## 结论
- pdf2docx、pdf2imgs、txt2pdf 提供了简洁一致的API，屏蔽了底层差异，并通过参数兼容策略保证向后兼容
- 在实际使用中，建议遵循以下原则：
  - 明确指定输入输出路径，避免默认值带来的不确定性
  - 批量处理时优先使用目录级参数
  - 关注弃用参数告警并及时迁移到新参数
  - 根据业务场景选择合适的渲染/合并策略，平衡质量与性能

[本节为总结性内容，不直接分析具体文件]