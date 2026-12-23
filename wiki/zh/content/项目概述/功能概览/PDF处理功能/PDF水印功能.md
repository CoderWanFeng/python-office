# PDF水印功能

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [skills/pdf/add_text_watermark/__init__.py](file://skills/pdf/add_text_watermark/__init__.py)
- [skills/pdf/add_img_water/__init__.py](file://skills/pdf/add_img_water/__init__.py)
- [skills/pdf/add_watermark/__init__.py](file://skills/pdf/add_watermark/__init__.py)
- [skills/pdf/add_mark/__init__.py](file://skills/pdf/add_mark/__init__.py)
- [skills/pdf/add_watermark_by_parameters/__init__.py](file://skills/pdf/add_watermark_by_parameters/__init__.py)
- [examples/popdf/PDF加水印.py](file://examples/popdf/PDF加水印.py)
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
本文件面向需要为PDF添加水印的开发者与业务用户，系统梳理并说明以下能力：
- add_text_watermark（文字水印）
- add_img_water（图片水印）
- add_watermark（通用水印，已弃用，内部转发到 add_text_watermark）
- add_mark（标记添加，统一收敛到参数化接口）
- add_watermark_by_parameters（参数化水印）

文档将解释各接口的职责、参数含义、样式定制选项、位置布局控制方式，以及批量处理思路与最佳实践。所有实现均基于 office.api.pdf 模块对外暴露的统一API，并由底层 popdf 库完成具体PDF操作。

## 项目结构
围绕PDF水印功能的代码组织如下：
- skills/pdf/*：以“技能”形式封装对外入口，便于通过统一命名空间调用
- office/api/pdf.py：PDF相关能力的API层，集中定义水印函数签名与参数校验/兼容逻辑
- examples/popdf/PDF加水印.py：示例脚本，演示如何使用 add_mark 进行批量或单文件水印

```mermaid
graph TB
subgraph "技能层"
S1["add_text_watermark<br/>skills/pdf/add_text_watermark"]
S2["add_img_water<br/>skills/pdf/add_img_water"]
S3["add_watermark<br/>skills/pdf/add_watermark"]
S4["add_mark<br/>skills/pdf/add_mark"]
S5["add_watermark_by_parameters<br/>skills/pdf/add_watermark_by_parameters"]
end
subgraph "API层"
A["office/api/pdf.py<br/>统一API定义"]
end
subgraph "示例"
E["examples/popdf/PDF加水印.py"]
end
S1 --> A
S2 --> A
S3 --> A
S4 --> A
S5 --> A
E --> A
```

图表来源
- [office/api/pdf.py:218-463](file://office/api/pdf.py#L218-L463)
- [skills/pdf/add_text_watermark/__init__.py:1-6](file://skills/pdf/add_text_watermark/__init__.py#L1-L6)
- [skills/pdf/add_img_water/__init__.py:1-6](file://skills/pdf/add_img_water/__init__.py#L1-L6)
- [skills/pdf/add_watermark/__init__.py:1-6](file://skills/pdf/add_watermark/__init__.py#L1-L6)
- [skills/pdf/add_mark/__init__.py:1-6](file://skills/pdf/add_mark/__init__.py#L1-L6)
- [skills/pdf/add_watermark_by_parameters/__init__.py:1-6](file://skills/pdf/add_watermark_by_parameters/__init__.py#L1-L6)
- [examples/popdf/PDF加水印.py:1-7](file://examples/popdf/PDF加水印.py#L1-L7)

章节来源
- [office/api/pdf.py:1-40](file://office/api/pdf.py#L1-L40)
- [examples/popdf/PDF加水印.py:1-7](file://examples/popdf/PDF加水印.py#L1-L7)

## 核心组件
本节聚焦五个水印技能与其在API层的对应实现。

- add_text_watermark（文字水印）
  - 作用：在PDF指定坐标处插入文本水印
  - 关键参数：input_file、point、text、output_file、fontname、fontsize、color
  - 默认行为：未提供 point 时采用(30, 30)，未提供 output_file 时写入 ./pdf_watermark.pdf
  - 底层调用：popdf.add_text_watermark

- add_img_water（图片水印）
  - 作用：将图片作为水印叠加到PDF
  - 关键参数：input_file、mark_file、output_file
  - 底层调用：popdf.add_img_water

- add_watermark（通用水印，已弃用）
  - 作用：旧版别名，内部转发到 add_text_watermark
  - 行为：发出弃用警告，随后调用 add_text_watermark

- add_mark（标记添加）
  - 作用：给PDF添加水印内容
  - 关键参数：input_file、mark_str、output_path、output_file
  - 实现策略：直接转发到 add_watermark_by_parameters

- add_watermark_by_parameters（参数化水印）
  - 作用：以参数方式添加水印，支持自定义输出路径与文件名
  - 关键参数：input_file、mark_str、output_path、output_file
  - 底层调用：popdf.add_watermark_by_parameters

章节来源
- [office/api/pdf.py:218-247](file://office/api/pdf.py#L218-L247)
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)
- [office/api/pdf.py:355-382](file://office/api/pdf.py#L355-L382)
- [office/api/pdf.py:387-423](file://office/api/pdf.py#L387-L423)
- [office/api/pdf.py:428-463](file://office/api/pdf.py#L428-L463)

## 架构总览
下图展示从“技能层”到“API层”，再到“底层popdf库”的调用链路，以及示例脚本如何驱动整个流程。

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant Skill as "skills/pdf/*"
participant API as "office/api/pdf.py"
participant Popdf as "popdf库"
User->>Skill : 调用 add_text_watermark / add_img_water / add_mark / add_watermark_by_parameters
Skill->>API : 导入并转发至对应函数
API->>Popdf : 调用底层实现
Popdf-->>API : 返回执行结果
API-->>User : 完成写入输出文件
```

图表来源
- [office/api/pdf.py:218-463](file://office/api/pdf.py#L218-L463)
- [skills/pdf/add_text_watermark/__init__.py:1-6](file://skills/pdf/add_text_watermark/__init__.py#L1-L6)
- [skills/pdf/add_img_water/__init__.py:1-6](file://skills/pdf/add_img_water/__init__.py#L1-L6)
- [skills/pdf/add_mark/__init__.py:1-6](file://skills/pdf/add_mark/__init__.py#L1-L6)
- [skills/pdf/add_watermark_by_parameters/__init__.py:1-6](file://skills/pdf/add_watermark_by_parameters/__init__.py#L1-L6)

## 详细组件分析

### add_text_watermark（文字水印）
- 功能要点
  - 在PDF指定坐标插入文本水印
  - 支持字体名称、字号、颜色等样式定制
  - 未指定坐标时使用默认(30, 30)
  - 未指定输出文件时默认写入 ./pdf_watermark.pdf
- 参数说明
  - input_file：输入PDF路径
  - point：水印位置坐标(x, y)
  - text：水印文本内容
  - output_file：输出PDF路径
  - fontname：字体名，如 Helvetica
  - fontsize：字号
  - color：颜色三元组，如红色(1, 0, 0)
- 典型用法
  - 单页/多页PDF均可；如需全页覆盖，可在外部循环逐页设置不同坐标
- 注意事项
  - 该函数直接委托 popdf.add_text_watermark 完成实际写入

```mermaid
flowchart TD
Start(["进入 add_text_watermark"]) --> CheckPoint["检查 point 是否为空"]
CheckPoint --> |为空| SetDefaultPoint["设置默认点 (30, 30)"]
CheckPoint --> |不为空| UseProvidedPoint["使用传入点"]
SetDefaultPoint --> CallPopdf["调用 popdf.add_text_watermark"]
UseProvidedPoint --> CallPopdf
CallPopdf --> End(["完成"])
```

图表来源
- [office/api/pdf.py:218-247](file://office/api/pdf.py#L218-L247)

章节来源
- [office/api/pdf.py:218-247](file://office/api/pdf.py#L218-L247)

### add_img_water（图片水印）
- 功能要点
  - 将图片作为水印叠加到PDF
  - 适合Logo、公司标识等图形类水印
- 参数说明
  - input_file：输入PDF路径
  - mark_file：水印图片路径
  - output_file：输出PDF路径
- 典型用法
  - 可结合外部循环对多个PDF或图片进行批量处理
- 注意事项
  - 图片尺寸与透明度等细节由底层 popdf.add_img_water 决定

```mermaid
flowchart TD
Start(["进入 add_img_water"]) --> ValidateParams["校验输入/水印/输出路径"]
ValidateParams --> CallPopdf["调用 popdf.add_img_water"]
CallPopdf --> End(["完成"])
```

图表来源
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)

章节来源
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)

### add_watermark（通用水印，已弃用）
- 功能要点
  - 旧版别名，内部转发到 add_text_watermark
  - 调用时会发出弃用警告，提示迁移到 add_text_watermark
- 参数说明
  - 与 add_text_watermark 一致
- 迁移建议
  - 新代码请直接使用 add_text_watermark

```mermaid
flowchart TD
Start(["进入 add_watermark"]) --> Warn["发出弃用警告"]
Warn --> Forward["转发到 add_text_watermark"]
Forward --> End(["完成"])
```

图表来源
- [office/api/pdf.py:355-382](file://office/api/pdf.py#L355-L382)

章节来源
- [office/api/pdf.py:355-382](file://office/api/pdf.py#L355-L382)

### add_mark（标记添加）
- 功能要点
  - 为PDF添加水印内容
  - 内部直接转发到 add_watermark_by_parameters
- 参数说明
  - input_file：输入PDF路径
  - mark_str：水印文本内容
  - output_path：保存目录
  - output_file：输出文件名
- 适用场景
  - 快速为PDF添加简单文本水印，无需关心底层实现

```mermaid
flowchart TD
Start(["进入 add_mark"]) --> Forward["转发到 add_watermark_by_parameters"]
Forward --> End(["完成"])
```

图表来源
- [office/api/pdf.py:387-423](file://office/api/pdf.py#L387-L423)

章节来源
- [office/api/pdf.py:387-423](file://office/api/pdf.py#L387-L423)

### add_watermark_by_parameters（参数化水印）
- 功能要点
  - 以参数方式添加水印，支持自定义输出路径与文件名
  - 是 add_mark 的统一实现目标
- 参数说明
  - input_file：输入PDF路径
  - mark_str：水印文本内容
  - output_path：保存目录
  - output_file：输出文件名
- 典型用法
  - 适合批量处理场景，配合外部循环遍历PDF列表与水印模板

```mermaid
flowchart TD
Start(["进入 add_watermark_by_parameters"]) --> ValidateParams["校验输入/水印/输出参数"]
ValidateParams --> CallPopdf["调用 popdf.add_watermark_by_parameters"]
CallPopdf --> End(["完成"])
```

图表来源
- [office/api/pdf.py:428-463](file://office/api/pdf.py#L428-L463)

章节来源
- [office/api/pdf.py:428-463](file://office/api/pdf.py#L428-L463)

## 依赖关系分析
- 技能层（skills/pdf/*）仅做轻量封装，统一从 office.api.pdf 导入对应函数
- API层（office/api/pdf.py）负责：
  - 参数兼容与弃用警告
  - 统一转发到底层 popdf 库
- 示例脚本（examples/popdf/PDF加水印.py）演示了如何通过 add_mark 调用API

```mermaid
graph LR
Skills["skills/pdf/*"] --> API["office/api/pdf.py"]
Examples["examples/popdf/PDF加水印.py"] --> API
API --> Popdf["popdf库"]
```

图表来源
- [office/api/pdf.py:218-463](file://office/api/pdf.py#L218-L463)
- [skills/pdf/add_text_watermark/__init__.py:1-6](file://skills/pdf/add_text_watermark/__init__.py#L1-L6)
- [skills/pdf/add_img_water/__init__.py:1-6](file://skills/pdf/add_img_water/__init__.py#L1-L6)
- [skills/pdf/add_watermark/__init__.py:1-6](file://skills/pdf/add_watermark/__init__.py#L1-L6)
- [skills/pdf/add_mark/__init__.py:1-6](file://skills/pdf/add_mark/__init__.py#L1-L6)
- [skills/pdf/add_watermark_by_parameters/__init__.py:1-6](file://skills/pdf/add_watermark_by_parameters/__init__.py#L1-L6)
- [examples/popdf/PDF加水印.py:1-7](file://examples/popdf/PDF加水印.py#L1-L7)

章节来源
- [office/api/pdf.py:1-40](file://office/api/pdf.py#L1-L40)
- [examples/popdf/PDF加水印.py:1-7](file://examples/popdf/PDF加水印.py#L1-L7)

## 性能与使用建议
- 批量处理
  - 建议在外部循环中遍历PDF文件列表，分别调用 add_text_watermark 或 add_watermark_by_parameters
  - 对于图片水印，可预先准备多张水印图，按规则匹配到不同PDF
- 样式定制
  - 文字水印可通过 fontname、fontsize、color 调整外观
  - 图片水印的尺寸与透明度由底层实现决定，建议在外部预处理图片以获得更稳定效果
- 位置布局
  - 文字水印支持 point 坐标定位；如需全页平铺，可在外部循环计算多点位后逐页写入
- 输出管理
  - 明确指定 output_file 或 output_path + output_file，避免默认路径造成文件覆盖

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 弃用警告
  - add_watermark 会发出弃用警告，请迁移到 add_text_watermark
- 参数兼容性
  - 多个函数包含对历史参数的兼容处理（如 pdf_file_in、pdf_file_mark、pdf_file_out、pdf_file、output_file_name），建议使用新参数以避免未来版本移除
- 路径问题
  - 确保 input_file、mark_file、output_file/output_path 路径存在且可写
- 字体与颜色
  - 若出现乱码或颜色异常，检查 fontname 是否可用，color 是否为合法RGB三元组

章节来源
- [office/api/pdf.py:355-382](file://office/api/pdf.py#L355-L382)
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)
- [office/api/pdf.py:387-463](file://office/api/pdf.py#L387-L463)

## 结论
本项目为PDF水印提供了清晰、统一的API层与技能封装，涵盖文字水印、图片水印、参数化水印等多种场景。推荐在新代码中优先使用 add_text_watermark 与 add_watermark_by_parameters，避免使用已弃用的 add_watermark。通过外部循环可实现批量处理与复杂布局，结合样式参数可满足大多数业务需求。

[本节为总结性内容，不直接分析具体文件]