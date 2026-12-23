# DOC与DOCX格式互转

<cite>
**本文引用的文件**   
- [office/api/word.py](file://office/api/word.py)
- [examples/poword/doc和docx互转.py](file://examples/poword/doc和docx互转.py)
- [skills/word/doc2docx/SKILL.md](file://skills/word/doc2docx/SKILL.md)
- [skills/word/docx2doc/SKILL.md](file://skills/word/docx2doc/SKILL.md)
- [office/api/word.py](file://office/api/word.py)
- [office/api/word.py](file://office/api/word.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与兼容性](#性能与兼容性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：批量转换示例](#附录批量转换示例)

## 简介
本文件聚焦于 Word 文档的两种主流格式之间的相互转换：旧版 .doc 与新版 .docx。文档围绕两个核心函数展开：
- doc2docx：将 .doc 转换为 .docx
- docx2doc：将 .docx 转换为 .doc

内容涵盖参数配置、路径处理、编码与环境要求、差异与兼容性说明、错误处理机制，以及常见问题的解决方案（如字体丢失、格式错乱等）。同时提供完整的批量转换思路与示例路径，帮助你在生产环境中稳定使用。

## 项目结构
与 DOC/DOCX 互转直接相关的代码主要位于以下位置：
- 对外 API：office/api/word.py
- 技能文档：skills/word/doc2docx/SKILL.md、skills/word/docx2doc/SKILL.md
- 示例脚本：examples/poword/doc和docx互转.py
- 贡献者实现（历史参考）：office/api/word.py、office/api/word.py

```mermaid
graph TB
A["用户脚本<br/>examples/poword/doc和docx互转.py"] --> B["API层<br/>office/api/word.py"]
B --> C["底层实现<br/>powordWindows + Microsoft Word"]
B -.-> D["技能文档<br/>skills/word/doc2docx/SKILL.md"]
B -.-> E["技能文档<br/>skills/word/docx2doc/SKILL.md"]
F["历史实现参考<br/>office/api/word.py"] -.-> C
G["历史实现参考<br/>office/api/word.py"] -.-> C
```

图表来源
- [office/api/word.py:67-103](file://office/api/word.py#L67-L103)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
- [skills/word/doc2docx/SKILL.md:1-68](file://skills/word/doc2docx/SKILL.md#L1-L68)
- [skills/word/docx2doc/SKILL.md:1-52](file://skills/word/docx2doc/SKILL.md#L1-L52)
- [office/api/word.py:16-67](file://office/api/word.py)
- [office/api/word.py:17-74](file://office/api/word.py)

章节来源
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)

## 核心组件
本节重点解析两个对外暴露的核心函数：doc2docx 与 docx2doc。

- doc2docx(input_path, output_path='./', output_name=None)
  - 功能：将 .doc 转换为 .docx
  - 参数：
    - input_path：输入 .doc 文件路径
    - output_path：输出目录或完整 .docx 文件路径；当传入完整 .docx 路径时，会自动解析为“目录+文件名”
    - output_name：输出文件名；未指定时使用原文件名
  - 返回值：无
  - 行为要点：
    - 延迟加载 poword 模块，避免在非 Windows 环境导入时报错
    - 支持将 output_path 作为完整 .docx 路径传入，内部自动拆分目录与文件名

- docx2doc(input_path, output_path='./', output_name=None)
  - 功能：将 .docx 转换为 .doc
  - 参数：
    - input_path：输入 .docx 文件路径
    - output_path：输出目录或完整 .doc 文件路径
    - output_name：输出文件名；未指定时使用原文件名
  - 返回值：无
  - 行为要点：
    - 同样采用延迟加载 poword 的方式

章节来源
- [office/api/word.py:67-86](file://office/api/word.py#L67-L86)
- [office/api/word.py:89-103](file://office/api/word.py#L89-L103)

## 架构总览
Word 互转能力通过 office.api.word 暴露给用户，实际转换由底层 poword 完成，而 poword 在 Windows 环境下调用 Microsoft Word COM 接口进行高保真转换。

```mermaid
sequenceDiagram
participant U as "用户脚本"
participant API as "office.api.word"
participant P as "poword(底层)"
participant W as "Microsoft Word(COM)"
U->>API : 调用 doc2docx / docx2doc
API->>API : _load_poword() 延迟加载
API->>P : 转发参数(input_path, output_path, output_name)
P->>W : 打开源文档并执行 SaveAs 转换
W-->>P : 生成目标文档
P-->>API : 返回结果
API-->>U : 完成
```

图表来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [office/api/word.py:67-103](file://office/api/word.py#L67-L103)

## 详细组件分析

### doc2docx 函数详解
- 参数与路径处理
  - 支持将 output_path 设置为完整 .docx 文件路径，此时会提取父目录作为输出目录，并将文件名作为 output_name
  - 若仅传入目录，则默认使用原文件名作为输出名
- 依赖加载
  - 通过 _load_poword() 延迟加载 poword，避免在非 Windows 环境导入 office 包时触发 ModuleNotFoundError
- 典型用法
  - 单文件转换：传入单个 .doc 路径与输出目录或完整 .docx 路径
  - 批量转换：结合遍历逻辑（见附录）对多个 .doc 文件逐一调用

```mermaid
flowchart TD
Start(["进入 doc2docx"]) --> CheckOut["检查 output_path 是否为 .docx 文件路径"]
CheckOut --> |是| SplitPath["拆分目录与文件名"]
CheckOut --> |否| UseDir["保持目录形式"]
SplitPath --> LoadPoword["_load_poword() 加载 poword"]
UseDir --> LoadPoword
LoadPoword --> CallPoword["调用 poword.doc2docx(...)"]
CallPoword --> End(["返回"])
```

图表来源
- [office/api/word.py:67-86](file://office/api/word.py#L67-L86)

章节来源
- [office/api/word.py:67-86](file://office/api/word.py#L67-L86)
- [skills/word/doc2docx/SKILL.md:18-47](file://skills/word/doc2docx/SKILL.md#L18-L47)

### docx2doc 函数详解
- 参数与路径处理
  - 支持将 output_path 设置为完整 .doc 文件路径或目录
  - 未指定 output_name 时，默认使用原文件名
- 依赖加载
  - 同样通过 _load_poword() 延迟加载 poword
- 典型用法
  - 单文件转换：传入单个 .docx 路径与输出目录或完整 .doc 路径
  - 批量转换：结合遍历逻辑（见附录）对多个 .docx 文件逐一调用

```mermaid
flowchart TD
Start(["进入 docx2doc"]) --> LoadPoword["_load_poword() 加载 poword"]
LoadPoword --> CallPoword["调用 poword.docx2doc(...)"]
CallPoword --> End(["返回"])
```

图表来源
- [office/api/word.py:89-103](file://office/api/word.py#L89-L103)

章节来源
- [office/api/word.py:89-103](file://office/api/word.py#L89-L103)
- [skills/word/docx2doc/SKILL.md:18-36](file://skills/word/docx2doc/SKILL.md#L18-L36)

### 历史实现参考（贡献者版本）
贡献者提供的实现展示了基于 win32com 直接调用 Word COM 的批量转换思路：
- doc2docx：遍历文件或目录，收集 .doc 文件，逐个调用 Word 的 SaveAs 保存为 .docx
- docx2doc：遍历文件或目录，收集 .docx 文件，逐个调用 Word 的 SaveAs 保存为 .doc

这些实现可作为理解底层行为的参考，但当前官方 API 已封装为更简洁的接口并通过 poword 管理依赖与平台差异。

章节来源
- [office/api/word.py:16-67](file://office/api/word.py)
- [office/api/word.py:17-74](file://office/api/word.py)

## 依赖关系分析
- 外部依赖
  - Windows 环境 + Microsoft Word：用于 COM 调用，保证高保真转换
  - poword：Python 侧封装，负责与 Word COM 交互
- 模块耦合
  - office.api.word 仅做轻量封装与参数预处理，核心逻辑下沉到 poword
  - 通过延迟加载降低非 Windows 环境的导入成本

```mermaid
graph LR
API["office.api.word"] --> POWORD["poword"]
POWORD --> WORDCOM["Microsoft Word COM"]
```

图表来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [office/api/word.py:67-103](file://office/api/word.py#L67-L103)

章节来源
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)

## 性能与兼容性
- 性能特征
  - 转换过程依赖 Word COM，适合中小规模批量任务；大规模场景建议分批处理并结合日志记录
  - 建议在批量转换中控制并发度，避免同时启动过多 Word 进程导致资源竞争
- 兼容性考虑
  - 仅在 Windows 且安装 Microsoft Word 的环境下可用
  - 非 Windows 环境导入 office 包不会立即报错，但在调用 Word 相关功能时会抛出 ModuleNotFoundError，提示缺少 poword 或 Word 环境

章节来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)

## 故障排查指南
- 常见问题与定位
  - 找不到 poword 或 Word：确认运行环境为 Windows 且已安装 Microsoft Word；检查是否成功安装 poword
  - 路径无效或权限不足：确保输入路径存在且可读取，输出目录存在且有写入权限
  - 转换失败或结果异常：检查源文件是否损坏、是否包含受保护内容或复杂对象
- 建议的处理策略
  - 捕获异常并记录详细信息（时间戳、函数名、文件路径），便于回溯
  - 对于临时性错误（如文件锁定、资源不足），可实现重试机制（指数退避）
  - 对于格式问题，尝试降级处理或跳过有问题的部分，继续处理其他文件
- 参考实践
  - 异常装饰器与兼容性提示可用于统一错误信息展示与诊断指引

章节来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)

## 结论
- office.api.word 提供了简洁稳定的 doc2docx 与 docx2doc 接口，屏蔽了底层 poword 与 Word COM 的复杂性
- 推荐在生产环境中使用这两个函数进行格式转换，并结合批量处理与日志记录提升稳定性
- 注意环境依赖（Windows + Microsoft Word + poword），并在非目标环境中做好错误提示与降级方案

## 附录：批量转换示例
以下示例展示如何在 Python 脚本中批量转换 .doc 与 .docx 文件。你可以参考示例脚本的结构，结合自己的业务逻辑扩展。

- 基础调用示例
  - 参考：[examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
  - 说明：演示如何调用 office.word.docx2doc 与 office.word.doc2doc

- 批量转换思路
  - 遍历目标目录，筛选 .doc 或 .docx 文件
  - 对每个文件调用对应转换函数，指定输出目录或完整输出路径
  - 记录转换结果与异常信息，便于后续审计与修复

- 参考实现（历史贡献者版本）
  - 批量 .doc 转 .docx：[office/api/word.py:36-67](file://office/api/word.py)
  - 批量 .docx 转 .doc：[office/api/word.py:40-74](file://office/api/word.py)

章节来源
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
- [office/api/word.py:36-67](file://office/api/word.py)
- [office/api/word.py:40-74](file://office/api/word.py)