# Word处理API

<cite>
**本文引用的文件**   
- [office/api/word.py](file://office/api/word.py)
- [skills/word/doc2docx/__init__.py](file://skills/word/doc2docx/__init__.py)
- [skills/word/docx2doc/__init__.py](file://skills/word/docx2doc/__init__.py)
- [skills/word/docx2pdf/__init__.py](file://skills/word/docx2pdf/__init__.py)
- [skills/word/merge4docx/__init__.py](file://skills/word/merge4docx/__init__.py)
- [skills/word/docx4imgs/__init__.py](file://skills/word/docx4imgs/__init__.py)
- [skills/word/docx_replace/__init__.py](file://skills/word/docx_replace/__init__.py)
- [skills/word/docx_replace/SKILL.md](file://skills/word/docx_replace/SKILL.md)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)
- [examples/poword/doc和docx互转.py](file://examples/poword/doc和docx互转.py)
- [examples/poword/word转PDF.py](file://examples/poword/word转PDF.py)
- [examples/poword/合并word.py](file://examples/poword/合并word.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介
本文件为 python-office 的 Word 处理 API 文档，覆盖以下函数：
- doc2docx：将 .doc 转换为 .docx
- docx2doc：将 .docx 转换为 .doc
- docx2pdf：将 Word（.docx）转换为 PDF
- merge4docx：合并多个 .docx 为一个文件
- docx4imgs：从 Word 文档中提取图片
- docx_replace：在单个 Word 文档中查找并替换文字（保留格式，支持跨 run）
- docx_batch_replace：按文件夹批量执行 Word 查找替换

前五个函数通过 `_load_poword` 延迟导入 poword 实现（Windows 下依赖 Microsoft Word）；`docx_replace` 与 `docx_batch_replace` 的实现位于 `office/lib/word/docx_replace.py`，只依赖 `python-docx`，跨平台可用。

## 项目结构
Word 相关能力集中在 office.api.word 模块中，并通过 skills/word 下的子模块进行统一导出；示例位于 examples/poword。

```mermaid
graph TB
subgraph "API层"
WAPI["office/api/word.py"]
end
subgraph "Skills导出层"
S1["skills/word/doc2docx/__init__.py"]
S2["skills/word/docx2doc/__init__.py"]
S3["skills/word/docx2pdf/__init__.py"]
S4["skills/word/merge4docx/__init__.py"]
S5["skills/word/docx4imgs/__init__.py"]
end
subgraph "示例"
E1["examples/poword/doc和docx互转.py"]
E2["examples/poword/word转PDF.py"]
E3["examples/poword/合并word.py"]
end
subgraph "底层实现"
P["poword"]
end
WAPI --> P
S1 --> WAPI
S2 --> WAPI
S3 --> WAPI
S4 --> WAPI
S5 --> WAPI
E1 --> WAPI
E2 --> WAPI
E3 --> WAPI
```

图示来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [skills/word/doc2docx/__init__.py:1-6](file://skills/word/doc2docx/__init__.py#L1-L6)
- [skills/word/docx2doc/__init__.py:1-6](file://skills/word/docx2doc/__init__.py#L1-L6)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)
- [skills/word/merge4docx/__init__.py:1-6](file://skills/word/merge4docx/__init__.py#L1-L6)
- [skills/word/docx4imgs/__init__.py:1-6](file://skills/word/docx4imgs/__init__.py#L1-L6)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)

本节来源
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [skills/word/doc2docx/__init__.py:1-6](file://skills/word/doc2docx/__init__.py#L1-L6)
- [skills/word/docx2doc/__init__.py:1-6](file://skills/word/docx2doc/__init__.py#L1-L6)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)
- [skills/word/merge4docx/__init__.py:1-6](file://skills/word/merge4docx/__init__.py#L1-L6)
- [skills/word/docx4imgs/__init__.py:1-6](file://skills/word/docx4imgs/__init__.py#L1-L6)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)

## 核心组件
- doc2docx：将 .doc 转为 .docx，支持指定输出目录或目标文件名。
- docx2doc：将 .docx 转为 .doc，支持指定输出目录或目标文件名。
- docx2pdf：将 .docx 转为 PDF，支持批量转换文件夹中的文件。
- merge4docx：合并多个 .docx 为一个文件，输入可为单文件或文件夹。
- docx4imgs：从 .docx 中提取图片到指定目录，自动按文档名创建子目录。
- docx_replace：在单个 .docx 中查找并替换文字，支持规则字典、页眉页脚与跨 run 替换，返回替换次数。
- docx_batch_replace：在文件夹（或单个文件）中批量查找替换，支持递归子目录，返回逐文件明细。

本节来源
- [office/api/word.py:33-119](file://office/api/word.py#L33-L119)

## 架构总览
Word 处理 API 采用“薄封装 + 底层实现”的分层设计：
- API 层：office.api.word 提供简洁函数接口
- Skills 层：skills/word/* 将 API 重新导出，便于按功能组织
- 底层实现：poword 负责具体格式转换、合并、提取等操作

```mermaid
sequenceDiagram
participant U as "用户代码"
participant API as "office.api.word"
participant SK as "skills/word/*"
participant P as "poword"
U->>SK : 调用对应函数(如 docx2pdf)
SK->>API : 转发至统一API
API->>P : 执行具体转换/合并/提取
P-->>API : 返回结果
API-->>U : 完成
```

图示来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)

## 详细组件分析

### doc2docx（.doc → .docx）
- 功能：将 .doc 文件转换为 .docx。
- 参数
  - input_path: str，输入 .doc 路径
  - output_path: str，可选，输出目录或 .docx 文件路径；默认当前目录
  - output_name: str，可选，输出文件名；默认使用原文件名
- 行为说明
  - 当 output_path 以 .docx 结尾时，会将其视为目标文件路径，并自动解析父目录与文件名作为 output_path 与 output_name。
- 返回值：无
- 兼容性
  - 需要安装 Microsoft Word 与 poword，仅在 Windows 环境可用。
- 使用示例
  - 参考：[examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)

```mermaid
flowchart TD
Start(["进入 doc2docx"]) --> CheckOut["判断output_path是否为.docx后缀"]
CheckOut --> |是| ParsePath["解析父目录与文件名<br/>设置output_path, output_name"]
CheckOut --> |否| KeepPath["保持原output_path与output_name"]
ParsePath --> LoadPoword["加载poword"]
KeepPath --> LoadPoword
LoadPoword --> CallImpl["调用poword.doc2docx(...)"]
CallImpl --> End(["结束"])
```

图示来源
- [office/api/word.py:67-86](file://office/api/word.py#L67-L86)

本节来源
- [office/api/word.py:67-86](file://office/api/word.py#L67-L86)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)

### docx2doc（.docx → .doc）
- 功能：将 .docx 文件转换为 .doc。
- 参数
  - input_path: str，输入 .docx 路径
  - output_path: str，可选，输出目录；默认当前目录
  - output_name: str，可选，输出文件名；默认使用原文件名
- 返回值：无
- 兼容性
  - 需要安装 Microsoft Word 与 poword，仅在 Windows 环境可用。
- 使用示例
  - 参考：[examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)

本节来源
- [office/api/word.py:89-103](file://office/api/word.py#L89-L103)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)

### docx2pdf（.docx → PDF）
- 功能：将 .docx 转换为 PDF，支持批量处理文件夹。
- 参数
  - path: str，Word 文件路径或文件夹路径
  - output_path: str，可选，输出位置；不存在会自动创建
- 返回值：无
- 兼容性
  - 需要安装 Microsoft Word 与 poword，仅在 Windows 环境可用。
- 使用示例
  - 参考：[examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)

```mermaid
sequenceDiagram
participant U as "用户代码"
participant API as "office.api.word.docx2pdf"
participant P as "poword.docx2pdf"
U->>API : 传入path, output_path
API->>API : 若output_path为空则设为path
API->>P : 执行转换(支持批量)
P-->>API : 完成
API-->>U : 返回
```

图示来源
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)
- [examples/poword/word转PDF.py:22-29](file://examples/poword/word转PDF.py#L22-L29)

本节来源
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)

### merge4docx（合并 .docx）
- 功能：将多个 .docx 合并为一个文件。
- 参数
  - input_path: str，输入路径，可为单个文件或文件夹
  - output_path: str，合并后文件的输出路径
  - new_word_name: str，可选，合并后的新文件名；默认 'merge4docx'
- 返回值：无
- 兼容性
  - 需要安装 Microsoft Word 与 poword，仅在 Windows 环境可用。
- 使用示例
  - 参考：[examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)

```mermaid
flowchart TD
Start(["进入 merge4docx"]) --> LoadPoword["加载poword"]
LoadPoword --> CallImpl["调用poword.merge4docx(input_path, output_path, new_word_name)"]
CallImpl --> End(["结束"])
```

图示来源
- [office/api/word.py:50-64](file://office/api/word.py#L50-L64)
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)

本节来源
- [office/api/word.py:50-64](file://office/api/word.py#L50-L64)
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)

### docx4imgs（从 .docx 提取图片）
- 功能：从 Word 文档中提取图片。
- 参数
  - word_path: str，Word 文档路径
  - img_path: str，图片存储位置；会自动根据 Word 名称在该目录下生成一个子目录
- 返回值：无
- 兼容性
  - 需要安装 Microsoft Word 与 poword，仅在 Windows 环境可用。

```mermaid
flowchart TD
Start(["进入 docx4imgs"]) --> LoadPoword["加载poword"]
LoadPoword --> CallImpl["调用poword.docx4imgs(word_path, img_path)"]
CallImpl --> End(["结束"])
```

图示来源
- [office/api/word.py:105-118](file://office/api/word.py#L105-L118)

本节来源
- [office/api/word.py:105-118](file://office/api/word.py#L105-L118)

### docx_replace 与 docx_batch_replace（查找替换）
- 功能概述
  - `docx_replace`：在单个 `.docx` 内查找并替换文字，尽量保留原有格式，支持跨 run 替换
  - `docx_batch_replace`：在文件夹（或单个文件）中批量执行同样的查找替换
- 关键实现要点
  - 定义位于 `office/api/word.py`，实现位于 `office/lib/word/docx_replace.py`，只依赖 `python-docx`
  - 在函数内部延迟导入实现，未安装 `python-docx` 时不影响模块加载
  - `old_text` 既可以是单个字符串，也可以是 `{旧文本: 新文本}` 规则字典
  - 默认原地修改；传入 `output_file` / `output_dir` 时输出到指定位置
  - 可通过 `include_headers` / `include_footers` 控制是否处理页眉与页脚
- 参数说明
  - `docx_replace(input_file, old_text, new_text=None, output_file=None, include_headers=True, include_footers=True) -> int`：返回替换次数
  - `docx_batch_replace(input_path, old_text, new_text=None, output_dir=None, recursive=True, include_headers=True, include_footers=True) -> dict`：返回包含逐文件明细的批量结果
- 使用示例

```python
import office

# 单个文档替换
count = office.word.docx_replace(input_file='demo.docx', old_text='旧文本', new_text='新文本')

# 批量替换文件夹（支持规则字典）
result = office.word.docx_batch_replace(input_path='./docs', old_text={'公司A': '公司B'})
```

章节来源
- [office/api/word.py:123-169](file://office/api/word.py#L123-L169)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)
- [skills/word/docx_replace/SKILL.md](file://skills/word/docx_replace/SKILL.md)

## 依赖分析
- 运行时依赖
  - poword：负责具体的 Word 操作（转换、合并、提取等）
  - Microsoft Word：Windows COM 自动化所需
  - python-docx：`docx_replace` / `docx_batch_replace` 的依赖（跨平台，无需 Microsoft Word）
- 导入关系
  - skills/word/* 仅做 re-export，实际逻辑在 office.api.word
  - office.api.word 通过 _load_poword 动态导入 poword，并在缺失时抛出明确错误信息

```mermaid
graph LR
A["office/api/word.py"] --> B["poword"]
C["skills/word/doc2docx/__init__.py"] --> A
D["skills/word/docx2doc/__init__.py"] --> A
E["skills/word/docx2pdf/__init__.py"] --> A
F["skills/word/merge4docx/__init__.py"] --> A
G["skills/word/docx4imgs/__init__.py"] --> A
```

图示来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [skills/word/doc2docx/__init__.py:1-6](file://skills/word/doc2docx/__init__.py#L1-L6)
- [skills/word/docx2doc/__init__.py:1-6](file://skills/word/docx2doc/__init__.py#L1-L6)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)
- [skills/word/merge4docx/__init__.py:1-6](file://skills/word/merge4docx/__init__.py#L1-L6)
- [skills/word/docx4imgs/__init__.py:1-6](file://skills/word/docx4imgs/__init__.py#L1-L6)

本节来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [skills/word/doc2docx/__init__.py:1-6](file://skills/word/doc2docx/__init__.py#L1-L6)
- [skills/word/docx2doc/__init__.py:1-6](file://skills/word/docx2doc/__init__.py#L1-L6)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)
- [skills/word/merge4docx/__init__.py:1-6](file://skills/word/merge4docx/__init__.py#L1-L6)
- [skills/word/docx4imgs/__init__.py:1-6](file://skills/word/docx4imgs/__init__.py#L1-L6)

## 性能考虑
- 批量转换（docx2pdf）：对文件夹内大量文件时，建议分批执行以避免长时间占用资源。
- 内存与CPU：大型文档转换与合并会消耗较多内存与CPU，建议在性能较好的设备上运行。
- I/O 路径：确保输出路径存在且可写，避免重复创建目录带来的额外开销。

## 故障排除指南
- 缺少 poword 或 Microsoft Word
  - 现象：导入或调用时报 ModuleNotFoundError，提示需安装 poword 且仅支持安装了 Microsoft Word 与 poword 的 Windows 环境。
  - 解决：安装 poword 并确保已安装 Microsoft Word。
- 缺少 python-docx
  - 现象：调用 `docx_replace` / `docx_batch_replace` 时报 ModuleNotFoundError: No module named 'docx'。
  - 解决：执行 `pip install python-docx`。
- 路径问题
  - 现象：无法读取输入文件或写入输出文件。
  - 解决：检查路径是否存在、权限是否足够，避免特殊字符。
- 命名冲突
  - 现象：输出文件被覆盖或合并结果不符合预期。
  - 解决：为 merge4docx 指定明确的 new_word_name，或在 doc2docx 中显式设置 output_name。

本节来源
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)

## 结论
python-office 的 Word 处理 API 提供了简洁统一的接口，涵盖常见的格式转换、合并、图片提取以及查找替换场景。其分层设计使得实现清晰、易于扩展：转换类能力在 Windows 环境下依赖 Microsoft Word 与 poword，查找替换类能力基于 python-docx，可跨平台使用。