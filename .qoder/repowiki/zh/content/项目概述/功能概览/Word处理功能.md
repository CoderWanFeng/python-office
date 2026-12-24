# Word处理功能

<cite>
**本文引用的文件**   
- [office/api/word.py](file://office/api/word.py)
- [office/lib/word/docx_replace.py](file://office/lib/word/docx_replace.py)
- [skills/word/__init__.py](file://skills/word/__init__.py)
- [skills/word/doc2docx/SKILL.md](file://skills/word/doc2docx/SKILL.md)
- [skills/word/docx2doc/SKILL.md](file://skills/word/docx2doc/SKILL.md)
- [skills/word/docx2pdf/SKILL.md](file://skills/word/docx2pdf/SKILL.md)
- [skills/word/merge4docx/SKILL.md](file://skills/word/merge4docx/SKILL.md)
- [skills/word/docx4imgs/SKILL.md](file://skills/word/docx4imgs/SKILL.md)
- [skills/word/docx_replace/SKILL.md](file://skills/word/docx_replace/SKILL.md)
- [examples/poword/doc和docx互转.py](file://examples/poword/doc和docx互转.py)
- [examples/poword/word转PDF.py](file://examples/poword/word转PDF.py)
- [examples/poword/合并word.py](file://examples/poword/合并word.py)
- [tests/test_code/test_docx_replace.py](file://tests/test_code/test_docx_replace.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与兼容性考虑](#性能与兼容性考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本章节面向Python-Office的Word文档处理能力，聚焦以下六个技能：
- doc2docx（旧版.doc转新版.docx）
- docx2doc（新版.docx转旧版.doc）
- docx2pdf（Word转PDF）
- merge4docx（合并多个Word文档）
- docx4imgs（从Word中提取图片）
- docx_replace（在Word文档中查找并替换文字，支持单文件与文件夹批量处理）

前五个能力通过统一的API层暴露，底层由第三方库poword驱动，并在Windows环境下依赖Microsoft Word；`docx_replace` 的实现位于 `office/lib/word/docx_replace.py`，仅依赖 `python-docx`，可跨平台使用，同时提供单文件替换函数 `docx_replace` 与文件夹批量替换函数 `docx_batch_replace`。Skill 入口已统一在 `skills/word/__init__.py` 中暴露。

## 项目结构
Word相关代码主要分布在以下位置：
- API入口：office/api/word.py
- 纯Python实现：office/lib/word/docx_replace.py
- 技能说明：skills/word/* 下的SKILL.md
- Skill包入口：skills/word/__init__.py
- 示例脚本：examples/poword/*.py

```mermaid
graph TB
subgraph "API层"
A["office/api/word.py"]
end
subgraph "纯Python实现"
R["office/lib/word/docx_replace.py"]
end
subgraph "Skill包入口"
S["skills/word/__init__.py"]
end
subgraph "技能文档"
B["skills/word/doc2docx/SKILL.md"]
C["skills/word/docx2doc/SKILL.md"]
D["skills/word/docx2pdf/SKILL.md"]
E["skills/word/merge4docx/SKILL.md"]
F["skills/word/docx4imgs/SKILL.md"]
G["skills/word/docx_replace/SKILL.md"]
end
subgraph "示例脚本"
H["examples/poword/doc和docx互转.py"]
I["examples/poword/word转PDF.py"]
J["examples/poword/合并word.py"]
end
A --> B
A --> C
A --> D
A --> E
A --> F
A --> R
S --> G
H --> A
I --> A
J --> A
```

图表来源
- [office/api/word.py:1-170](file://office/api/word.py#L1-L170)
- [office/lib/word/docx_replace.py:1-368](file://office/lib/word/docx_replace.py#L1-L368)
- [skills/word/__init__.py:1-18](file://skills/word/__init__.py#L1-L18)
- [skills/word/doc2docx/SKILL.md:1-68](file://skills/word/doc2docx/SKILL.md#L1-L68)
- [skills/word/docx2doc/SKILL.md:1-52](file://skills/word/docx2doc/SKILL.md#L1-L52)
- [skills/word/docx2pdf/SKILL.md:1-51](file://skills/word/docx2pdf/SKILL.md#L1-L51)
- [skills/word/merge4docx/SKILL.md:1-56](file://skills/word/merge4docx/SKILL.md#L1-L56)
- [skills/word/docx4imgs/SKILL.md:1-50](file://skills/word/docx4imgs/SKILL.md#L1-L50)
- [skills/word/docx_replace/SKILL.md:1-90](file://skills/word/docx_replace/SKILL.md#L1-L90)
- [examples/poword/doc和docx互转.py:1-10](file://examples/poword/doc和docx互转.py#L1-L10)
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [examples/poword/合并word.py:1-8](file://examples/poword/合并word.py#L1-L8)

章节来源
- [office/api/word.py:1-170](file://office/api/word.py#L1-L170)

## 核心组件
- API统一入口：office.api.word
  - 提供doc2docx、docx2doc、docx2pdf、merge4docx、docx4imgs五个函数
  - 新增docx_replace与docx_batch_replace两个函数，内部延迟导入office.lib.word.docx_replace中的实现
  - 其他函数内部通过_load_poword懒加载第三方库poword，仅在调用时导入
  - 所有poword相关函数均无返回值（None），错误通过异常抛出；docx_replace系列返回替换次数或结果字典

- 纯Python实现：office.lib.word.docx_replace
  - 基于python-docx实现段落、表格、页眉、页脚中的文本替换
  - 支持字符串规则与字典规则，自动规范化参数并校验输入
  - 提供单文件替换函数docx_replace与批量替换函数docx_batch_replace
  - 包含命令行入口_main，便于直接执行脚本
  - **更新**：表格替换时对合并单元格进行去重，避免同一底层单元格被重复遍历与重复计数；页眉页脚遍历时跳过继承自上一节的容器，并按底层XML元素去重，避免多节共用页眉页脚时被重复替换与重复计数

- Skill包入口：skills.word
  - 统一暴露docx2pdf、merge4docx、doc2docx、docx2doc、docx4imgs、docx_replace等Skill
  - 新增docx_replace到__all__导出列表

- 技能文档：skills/word/*
  - 每个技能对应一个SKILL.md，包含参数说明、调用方式、示例等
  - docx_replace/SKILL.md补充了依赖安装、原始函数路径与批量处理示例

- 示例脚本：examples/poword/*
  - 演示如何从顶层模块office.word调用上述API

章节来源
- [office/api/word.py:22-170](file://office/api/word.py#L22-L170)
- [office/lib/word/docx_replace.py:29-368](file://office/lib/word/docx_replace.py#L29-L368)
- [skills/word/__init__.py:1-18](file://skills/word/__init__.py#L1-L18)
- [skills/word/doc2docx/SKILL.md:18-68](file://skills/word/doc2docx/SKILL.md#L18-L68)
- [skills/word/docx2doc/SKILL.md:18-52](file://skills/word/docx2doc/SKILL.md#L18-L52)
- [skills/word/docx2pdf/SKILL.md:18-51](file://skills/word/docx2pdf/SKILL.md#L18-L51)
- [skills/word/merge4docx/SKILL.md:18-56](file://skills/word/merge4docx/SKILL.md#L18-L56)
- [skills/word/docx4imgs/SKILL.md:18-50](file://skills/word/docx4imgs/SKILL.md#L18-L50)
- [skills/word/docx_replace/SKILL.md:27-90](file://skills/word/docx_replace/SKILL.md#L27-L90)

## 架构总览
Word处理功能的调用链路如下：
- 用户代码通过office.word.*调用API
- API层负责参数校验与路径处理
- poword相关函数通过_load_poword动态导入poword
- poword调用系统级Microsoft Word完成实际转换或操作
- docx_replace系列函数延迟导入office.lib.word.docx_replace，仅依赖python-docx，不启动Word进程

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant API as "office.api.word"
as Poword as "_load_poword()"
participant Poword as "poword"
participant Replace as "office.lib.word.docx_replace"
participant Word as "Microsoft Word"
User->>API : 调用docx2pdf(doc_path, output_path)
API->>Poword : 懒加载poword
Poword-->>API : 返回poword对象
API->>Poword : 转发调用(docx2pdf)
Poword->>Word : 执行转换
Word-->>Poword : 返回结果
Poword-->>API : 返回结果
API-->>User : 完成(无返回值)
User->>API : 调用docx_replace(input_file, old_text, new_text)
API->>Replace : 延迟导入实现
Replace-->>API : 返回替换次数
API-->>User : 返回int
```

图表来源
- [office/api/word.py:22-170](file://office/api/word.py#L22-L170)

## 详细组件分析

### doc2docx（.doc转.docx）
- 功能概述
  - 将旧版Word文档转换为新版格式
  - 支持将输出路径指定为目录或完整.docx文件路径
- 关键实现要点
  - 当output_path以.docx结尾时，自动解析父目录作为输出目录，文件名作为output_name
  - 最终委托给poword.doc2docx执行
- 参数说明
  - input_path: 必填，输入.doc文件路径
  - output_path: 可选，默认'./'；可为目录或完整.docx路径
  - output_name: 可选，默认None；若未指定则沿用原文件名
- 使用示例
  - 参考示例脚本：[examples/poword/doc和docx互转.py:7-9](file://examples/poword/doc和docx互转.py#L7-L9)
  - 技能文档示例：[skills/word/doc2docx/SKILL.md:20-39](file://skills/word/doc2docx/SKILL.md#L20-L39)

```mermaid
flowchart TD
Start(["进入doc2docx"]) --> CheckSuffix["检查output_path后缀是否为.docx"]
CheckSuffix --> |是| SplitPath["拆分父目录与文件名<br/>设置output_path=父目录<br/>设置output_name=文件名"]
CheckSuffix --> |否| KeepPath["保持原output_path"]
SplitPath --> LoadPoword["加载poword"]
KeepPath --> LoadPoword
LoadPoword --> CallPoword["调用poword.doc2docx(input_path, output_path, output_name)"]
CallPoword --> End(["结束(返回None)"])
```

图表来源
- [office/api/word.py:69-88](file://office/api/word.py#L69-L88)

章节来源
- [office/api/word.py:69-88](file://office/api/word.py#L69-L88)
- [skills/word/doc2docx/SKILL.md:41-68](file://skills/word/doc2docx/SKILL.md#L41-L68)
- [examples/poword/doc和docx互转.py:7-9](file://examples/poword/doc和docx互转.py#L7-L9)

### docx2doc（.docx转.doc）
- 功能概述
  - 将新版Word文档转换为旧版格式
- 关键实现要点
  - 直接委托poword.docx2doc执行
- 参数说明
  - input_path: 必填，输入.docx文件路径
  - output_path: 可选，默认'./'
  - output_name: 可选，默认None
- 使用示例
  - 参考示例脚本：[examples/poword/doc和docx互转.py:7-9](file://examples/poword/doc和docx互转.py#L7-L9)
  - 技能文档示例：[skills/word/docx2doc/SKILL.md:20-37](file://skills/word/docx2doc/SKILL.md#L20-L37)

章节来源
- [office/api/word.py:91-105](file://office/api/word.py#L91-L105)
- [skills/word/docx2doc/SKILL.md:30-52](file://skills/word/docx2doc/SKILL.md#L30-L52)
- [examples/poword/doc和docx互转.py:7-9](file://examples/poword/doc和docx互转.py#L7-L9)

### docx2pdf（Word转PDF）
- 功能概述
  - 将Word文档转换为PDF，支持单文件或文件夹批量转换
- 关键实现要点
  - 若未指定output_path，默认与path同级目录
  - 委托poword.docx2pdf执行
- 参数说明
  - path: 必填，Word文件路径或文件夹路径
  - output_path: 可选，默认None；不存在会自动创建
- 使用示例
  - 参考示例脚本：[examples/poword/word转PDF.py:26-28](file://examples/poword/word转PDF.py#L26-L28)
  - 技能文档示例：[skills/word/docx2pdf/SKILL.md:20-36](file://skills/word/docx2pdf/SKILL.md#L20-L36)

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant API as "office.api.word.docx2pdf"
participant Loader as "_load_poword()"
participant Poword as "poword.docx2pdf"
User->>API : 传入path, output_path
API->>API : 若output_path为空则设为path
API->>Loader : 懒加载poword
Loader-->>API : 返回poword
API->>Poword : 调用转换(path, output_path)
Poword-->>API : 完成
API-->>User : 返回None
```

图表来源
- [office/api/word.py:35-50](file://office/api/word.py#L35-L50)

章节来源
- [office/api/word.py:35-50](file://office/api/word.py#L35-L50)
- [skills/word/docx2pdf/SKILL.md:30-51](file://skills/word/docx2pdf/SKILL.md#L30-L51)
- [examples/poword/word转PDF.py:26-28](file://examples/poword/word转PDF.py#L26-L28)

### merge4docx（合并Word文档）
- 功能概述
  - 将多个Word文档合并为一个文件，支持单个文件或文件夹路径
- 关键实现要点
  - 直接委托poword.merge4docx执行
- 参数说明
  - input_path: 必填，输入文件或文件夹路径
  - output_path: 必填，输出合并后文件的路径
  - new_word_name: 可选，默认'merge4docx'
- 使用示例
  - 参考示例脚本：[examples/poword/合并word.py:7-8](file://examples/poword/合并word.py#L7-L8)
  - 技能文档示例：[skills/word/merge4docx/SKILL.md:20-36](file://skills/word/merge4docx/SKILL.md#L20-L36)

章节来源
- [office/api/word.py:52-66](file://office/api/word.py#L52-L66)
- [skills/word/merge4docx/SKILL.md:30-56](file://skills/word/merge4docx/SKILL.md#L30-L56)
- [examples/poword/合并word.py:7-8](file://examples/poword/合并word.py#L7-L8)

### docx4imgs（提取Word中的图片）
- 功能概述
  - 从Word文档中提取所有图片并保存到指定目录
  - 会在img_path下根据word名称自动生成子目录
- 关键实现要点
  - 直接委托poword.docx4imgs执行
- 参数说明
  - word_path: 必填，Word文档路径
  - img_path: 必填，图片存储位置
- 使用示例
  - 技能文档示例：[skills/word/docx4imgs/SKILL.md:20-35](file://skills/word/docx4imgs/SKILL.md#L20-L35)

章节来源
- [office/api/word.py:107-120](file://office/api/word.py#L107-L120)
- [skills/word/docx4imgs/SKILL.md:29-50](file://skills/word/docx4imgs/SKILL.md#L29-L50)

### docx_replace（Word 查找替换）
- 功能概述
  - 在单个 Word 文档中查找并替换文字，尽量保留原有格式，支持跨 run 替换
  - `docx_batch_replace` 支持对整个文件夹批量执行（可递归子目录）
- 关键实现要点
  - API定义在 `office/api/word.py`，实现位于 `office/lib/word/docx_replace.py`，仅依赖 `python-docx`
  - `old_text` 支持字符串或 `{旧文本: 新文本}` 规则字典
  - 可通过 `include_headers` / `include_footers` 控制是否替换页眉页脚
  - 批量替换返回统计字典，包含扫描文件数、变更文件数、替换总数与逐文件明细
  - **更新**：表格遍历中对合并单元格按底层 `_tc` 去重，避免同一单元格被重复替换与重复计数；页眉页脚遍历中跳过 `is_linked_to_previous` 的容器，并按底层 XML 元素 `_element` 去重，避免多节共用页眉页脚时被重复替换与重复计数
- 参数说明
  - `docx_replace(input_file, old_text, new_text=None, output_file=None, include_headers=True, include_footers=True) -> int`
  - `docx_batch_replace(input_path, old_text, new_text=None, output_dir=None, recursive=True, include_headers=True, include_footers=True) -> dict`
- 使用示例

```python
import office

office.word.docx_replace(input_file='demo.docx', old_text='旧文本', new_text='新文本')
office.word.docx_batch_replace(input_path='./docs', old_text={'A公司': 'B公司'})
```

章节来源
- [office/api/word.py:123-170](file://office/api/word.py#L123-L170)
- [office/lib/word/docx_replace.py:131-195](file://office/lib/word/docx_replace.py#L131-L195)
- [office/lib/word/docx_replace.py:198-244](file://office/lib/word/docx_replace.py#L198-L244)
- [office/lib/word/docx_replace.py:247-329](file://office/lib/word/docx_replace.py#L247-L329)
- [skills/word/docx_replace/SKILL.md:27-90](file://skills/word/docx_replace/SKILL.md#L27-L90)
- [tests/test_code/test_docx_replace.py:117-171](file://tests/test_code/test_docx_replace.py#L117-L171)

## 依赖关系分析
- 外部依赖
  - poword：转换、合并、提取等Word处理能力的实际执行者
  - Microsoft Word：在Windows环境下必需的系统组件
  - python-docx：`docx_replace` / `docx_batch_replace` 的依赖（跨平台，无需 Microsoft Word）
- 耦合与内聚
  - office.api.word仅做薄封装与参数处理，逻辑高度内聚于单一模块
  - 通过_load_poword延迟导入，避免启动期强依赖
  - docx_replace系列函数通过局部导入office.lib.word.docx_replace，避免对python-docx的启动期强依赖
- 潜在循环依赖
  - 当前API层不反向依赖具体技能文档或示例脚本，无循环依赖风险

```mermaid
graph LR
API["office/api/word.py"] --> Poword["poword"]
API --> Word["Microsoft Word(系统组件)"]
API --> Replace["office.lib.word.docx_replace"]
Skills["skills/word/* SKILL.md"] -. 描述 .-> API
Examples["examples/poword/*.py"] -. 调用 .-> API
```

图表来源
- [office/api/word.py:22-170](file://office/api/word.py#L22-L170)

章节来源
- [office/api/word.py:22-170](file://office/api/word.py#L22-L170)

## 性能与兼容性考虑
- 性能
  - 所有转换与合并操作均由Microsoft Word进程执行，耗时取决于文档大小与复杂度
  - 批量转换（如docx2pdf传入文件夹）会依次处理每个文件，建议合理分批以避免长时间占用
  - docx_replace系列基于python-docx内存操作，适合大批量文本替换场景，不会启动Word进程
  - **更新**：表格合并单元格与多节共享页眉页脚的重复替换已被去重，减少不必要的遍历与保存开销，提升含复杂表格与多节结构的文档替换效率
- 兼容性
  - 仅支持安装了Microsoft Word与poword的Windows环境（doc2docx、docx2doc、docx2pdf、merge4docx、docx4imgs）
  - docx_replace与docx_batch_replace可在Windows、macOS、Linux上使用，仅需安装python-docx
  - 缺失poword时会抛出MissingDependencyError，提示安装依赖；缺失python-docx时会抛出ImportError
- 最佳实践
  - 明确指定output_path，避免默认行为导致输出到预期之外的目录
  - 对大文档进行分片处理，减少单次内存与进程占用
  - 合并前确保输入文件命名规范，避免覆盖或冲突
  - 批量替换时优先使用dict规则一次性提交多条替换，减少重复IO
  - 需要保留原文件时，始终指定output_file或output_dir
  - **更新**：对于含合并单元格的表格或多节共享页眉页脚的文档，替换计数更准确，但仍建议在批量替换前备份重要文档

章节来源
- [office/api/word.py:22-170](file://office/api/word.py#L22-L170)
- [office/lib/word/docx_replace.py:131-195](file://office/lib/word/docx_replace.py#L131-L195)
- [office/lib/word/docx_replace.py:61-368](file://office/lib/word/docx_replace.py#L61-L368)

## 故障排查指南
- 常见错误
  - ModuleNotFoundError: poword未安装或未正确配置
    - 现象：调用任意Word API时报错
    - 原因：缺少poword依赖
    - 解决：安装poword并确保Windows已安装Microsoft Word
  - ImportError: python-docx未安装
    - 现象：调用docx_replace或docx_batch_replace时报错
    - 原因：未安装python-docx
    - 解决：执行pip install python-docx
  - FileNotFoundError: 输入文件不存在
    - 现象：docx_replace或docx_batch_replace报错找不到文件
    - 原因：input_file或input_path无效
    - 解决：确认路径存在且为有效.docx文件
  - ValueError: 只支持.docx文件
    - 现象：docx_replace拒绝处理.doc文件
    - 原因：输入不是.docx格式
    - 解决：先用doc2docx将.doc转换为.docx
- 定位方法
  - 检查调用链是否经过office.api.word
  - 查看_load_poword抛出的异常信息
  - 查看docx_replace内部的_normalize_replacements与_require_docx校验结果
  - **更新**：若替换计数与预期不符，重点检查文档是否包含合并单元格或多节共享页眉页脚；当前实现已通过底层元素去重保证计数准确
- 建议步骤
  - 确认运行环境为Windows且已安装Microsoft Word（针对poword相关功能）
  - 验证poword可正常导入
  - 简化用例，逐步缩小问题范围（单文件 vs 文件夹）
  - 对docx_replace系列，先打印替换规则与目标路径，再执行批量替换

章节来源
- [office/api/word.py:22-170](file://office/api/word.py#L22-L170)
- [office/lib/word/docx_replace.py:29-368](file://office/lib/word/docx_replace.py#L29-L368)

## 结论
Python-Office的Word处理功能通过统一的API层对外暴露，底层依赖poword与Microsoft Word完成实际的格式转换、合并与图片提取等操作；新增的docx_replace系列功能则基于python-docx提供跨平台的文本查找替换能力，既支持单文件也支持文件夹批量处理。本次更新进一步提升了表格合并单元格与多节共享页眉页脚场景下的替换准确性与性能表现。该设计简洁清晰，便于扩展与维护。在实际使用中，应关注目标平台兼容性、路径参数规范以及批量处理的性能影响，以获得稳定高效的文档处理能力。