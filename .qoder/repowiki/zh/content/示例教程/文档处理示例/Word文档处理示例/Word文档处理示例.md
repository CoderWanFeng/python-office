# Word文档处理示例

<cite>
**本文引用的文件**   
- [examples/poword/doc和docx互转.py](file://examples/poword/doc和docx互转.py)
- [examples/poword/word转PDF.py](file://examples/poword/word转PDF.py)
- [examples/poword/合并word.py](file://examples/poword/合并word.py)
- [office/api/word.py](file://office/api/word.py)
- [skills/word/doc2docx/__init__.py](file://skills/word/doc2docx/__init__.py)
- [skills/word/docx2doc/__init__.py](file://skills/word/docx2doc/__init__.py)
- [skills/word/docx2pdf/__init__.py](file://skills/word/docx2pdf/__init__.py)
- [skills/word/merge4docx/__init__.py](file://skills/word/merge4docx/__init__.py)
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
10. [附录：常用参数与路径配置](#附录常用参数与路径配置)

## 简介
本教程面向需要批量处理Word文档的用户，围绕以下核心场景提供完整示例与最佳实践：
- doc与docx格式互转
- Word文档转换为PDF（支持单文件与文件夹批量）
- 多个Word文档合并为一个文件

本仓库通过统一的API层对外暴露能力，底层由第三方库poword实现，借助Microsoft Word的COM接口完成高保真转换与合并。

## 项目结构
与Word处理直接相关的代码主要分布在以下位置：
- examples/poword：官方示例脚本，演示如何调用API进行互转、转PDF与合并
- office/api/word.py：对外统一API入口，负责参数校验与委托给poword
- skills/word/*：技能封装模块，将API方法以“技能”形式导出，便于扩展与复用

```mermaid
graph TB
subgraph "示例"
EX1["examples/poword/doc和docx互转.py"]
EX2["examples/poword/word转PDF.py"]
EX3["examples/poword/合并word.py"]
end
subgraph "API层"
APIW["office/api/word.py"]
end
subgraph "技能封装"
SK1["skills/word/doc2docx/__init__.py"]
SK2["skills/word/docx2doc/__init__.py"]
SK3["skills/word/docx2pdf/__init__.py"]
SK4["skills/word/merge4docx/__init__.py"]
end
EX1 --> APIW
EX2 --> APIW
EX3 --> APIW
SK1 --> APIW
SK2 --> APIW
SK3 --> APIW
SK4 --> APIW
```

图表来源
- [office/api/word.py:33-103](file://office/api/word.py#L33-L103)
- [examples/poword/doc和docx互转.py:4-9](file://examples/poword/doc和docx互转.py#L4-L9)
- [examples/poword/word转PDF.py:23-28](file://examples/poword/word转PDF.py#L23-L28)
- [examples/poword/合并word.py:4-7](file://examples/poword/合并word.py#L4-L7)

章节来源
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)

## 核心组件
- 统一API入口：office.api.word
  - docx2pdf：Word转PDF，支持文件夹批量
  - merge4docx：合并多个Docx为单个文件
  - doc2docx：doc转docx
  - docx2doc：docx转doc
  - docx4imgs：从Word中提取图片（本教程不展开）
- 技能封装：skills/word/*
  - 将上述API方法以技能方式导出，便于在更高层或CLI中复用

章节来源
- [office/api/word.py:33-119](file://office/api/word.py#L33-L119)
- [skills/word/doc2docx/__init__.py:1-6](file://skills/word/doc2docx/__init__.py#L1-L6)
- [skills/word/docx2doc/__init__.py:1-6](file://skills/word/docx2doc/__init__.py#L1-L6)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)
- [skills/word/merge4docx/__init__.py:1-6](file://skills/word/merge4docx/__init__.py#L1-L6)

## 架构总览
Word处理采用“示例 → API层 → 第三方库”的分层架构。API层负责参数规范化与错误提示，实际转换逻辑委托给poword，后者基于Microsoft Word COM接口实现高保真输出。

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant API as "office.api.word"
participant Poword as "poword(第三方)"
participant Word as "Microsoft Word(COM)"
User->>API : 调用 docx2pdf / merge4docx / doc2docx / docx2doc
API->>API : 参数校验与路径处理
API->>Poword : 委托具体实现
Poword->>Word : 通过COM执行转换/合并
Word-->>Poword : 返回结果
Poword-->>API : 返回结果
API-->>User : 完成
```

图表来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [office/api/word.py:33-103](file://office/api/word.py#L33-L103)

## 详细组件分析

### 1) doc与docx互转
- 功能说明
  - doc2docx：将旧版.doc转换为新版.docx
  - docx2doc：将.docx转换为旧版.doc
- 关键行为
  - 当output_path为.docx文件路径时，会自动解析父目录作为输出目录，并提取文件名作为输出名称
  - 所有转换均委托给poword，依赖Windows环境下的Microsoft Word与poword库
- 典型用法
  - 参考示例脚本中的调用方式，传入输入路径与输出路径即可

```mermaid
flowchart TD
Start(["开始"]) --> CheckOut["判断output_path是否为.docx文件"]
CheckOut --> |是| ParsePath["解析父目录与文件名"]
CheckOut --> |否| UseAsDir["直接使用output_path作为目录"]
ParsePath --> CallPoword["调用poword.doc2docx/docx2doc"]
UseAsDir --> CallPoword
CallPoword --> End(["结束"])
```

图表来源
- [office/api/word.py:67-86](file://office/api/word.py#L67-L86)
- [office/api/word.py:89-103](file://office/api/word.py#L89-L103)

章节来源
- [examples/poword/doc和docx互转.py:4-9](file://examples/poword/doc和docx互转.py#L4-L9)
- [office/api/word.py:67-103](file://office/api/word.py#L67-L103)

### 2) Word转PDF
- 功能说明
  - docx2pdf：支持单文件或文件夹批量转换，自动创建输出目录
- 关键行为
  - 若未指定output_path，默认使用path作为输出目录
  - 内部委托poword执行转换
- 典型用法
  - 示例脚本展示了如何传入文件夹路径与输出目录

```mermaid
sequenceDiagram
participant Script as "示例脚本"
participant API as "office.api.word.docx2pdf"
participant Poword as "poword"
participant Word as "Microsoft Word(COM)"
Script->>API : docx2pdf(path, output_path)
API->>API : 若output_path为空则设为path
API->>Poword : 委托转换
Poword->>Word : 调用ExportAsFixedFormat等接口
Word-->>Poword : 生成PDF
Poword-->>API : 返回成功
API-->>Script : 完成
```

图表来源
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)
- [examples/poword/word转PDF.py:23-28](file://examples/poword/word转PDF.py#L23-L28)

章节来源
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)

### 3) 多个Word文档合并
- 功能说明
  - merge4docx：将多个Docx合并为一个文件，支持输入为单文件或文件夹
- 关键行为
  - 可自定义合并后新文件的名称
  - 内部委托poword执行合并
- 典型用法
  - 示例脚本展示了如何传入输入目录与输出目录

```mermaid
flowchart TD
S(["开始"]) --> InputType{"输入是单文件还是文件夹"}
InputType --> |单文件| Single["读取单个Docx"]
InputType --> |文件夹| Batch["遍历文件夹内Docx"]
Single --> Merge["合并到目标文档"]
Batch --> Merge
Merge --> Save["保存为新Word文件"]
Save --> E(["结束"])
```

图表来源
- [office/api/word.py:50-64](file://office/api/word.py#L50-L64)
- [examples/poword/合并word.py:4-7](file://examples/poword/合并word.py#L4-L7)

章节来源
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)
- [office/api/word.py:50-64](file://office/api/word.py#L50-L64)

## 依赖关系分析
- 外部依赖
  - poword：提供实际的Word处理能力，依赖Microsoft Word COM接口
  - Windows + Microsoft Word：必需运行环境
- 内部依赖
  - office.api.word：统一对外API，负责参数处理与委托
  - skills/word/*：对API方法进行技能化封装

```mermaid
graph LR
Examples["示例脚本"] --> APIW["office/api/word.py"]
Skills["skills/word/*"] --> APIW
APIW --> Poword["poword(第三方)"]
Poword --> WordCOM["Microsoft Word(COM)"]
```

图表来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [office/api/word.py:33-103](file://office/api/word.py#L33-L103)

章节来源
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)

## 性能与兼容性
- 性能特性
  - 基于Microsoft Word COM接口，转换质量高但速度受限于Word进程启动与渲染开销
  - 批量转换建议按文件夹组织输入，减少重复初始化成本
- 兼容性
  - 仅支持Windows平台且需安装Microsoft Word与poword
  - .doc/.docx互转可能因版本差异导致样式微调，建议在最终设备上复核
- 优化建议
  - 批量任务尽量在同一进程中顺序执行，避免频繁启停Word实例
  - 大文档合并时，合理拆分批次，避免内存峰值过高
  - 输出路径提前创建，减少IO异常风险

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 常见错误
  - ModuleNotFoundError: 缺少poword依赖
    - 现象：导入或使用Word相关API时报错提示缺少poword
    - 原因：未安装poword或未正确安装Microsoft Word
    - 解决：安装poword并确保Windows已安装Microsoft Word
- 定位要点
  - 检查API层的依赖加载逻辑，确认是否抛出明确的缺失依赖提示
  - 核对示例脚本中的路径是否正确，尤其是相对路径与绝对路径混用问题

章节来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)

## 结论
通过本仓库提供的统一API与示例脚本，用户可以快速实现Word文档的格式互转、转PDF以及多文档合并。由于底层依赖Microsoft Word COM接口，建议在Windows环境下部署，并结合批量策略与路径管理提升效率与稳定性。

[本节为总结性内容，不直接分析具体文件]

## 附录：常用参数与路径配置
- docx2pdf
  - path：Word文件或文件夹路径；支持批量
  - output_path：可选；输出目录，不存在时自动创建；未指定时使用path
- merge4docx
  - input_path：输入文件或文件夹路径
  - output_path：合并后的输出路径
  - new_word_name：可选；合并后新文件名称，默认merge4docx
- doc2docx / docx2doc
  - input_path：输入文件路径
  - output_path：输出目录或文件路径；当为.docx文件路径时，会解析父目录与文件名
  - output_name：可选；输出文件名；未指定时使用原文件名

章节来源
- [office/api/word.py:33-103](file://office/api/word.py#L33-L103)