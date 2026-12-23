# Word转PDF

<cite>
**本文引用的文件**   
- [examples/poword/word转PDF.py](file://examples/poword/word转PDF.py)
- [office/api/word.py](file://office/api/word.py)
- [skills/word/docx2pdf/__init__.py](file://skills/word/docx2pdf/__init__.py)
- [office/compatibility.py](file://office/compatibility.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖与平台要求](#依赖与平台要求)
7. [批量转换指南](#批量转换指南)
8. [常见问题与排错](#常见问题与排错)
9. [性能与质量建议](#性能与质量建议)
10. [结论](#结论)

## 简介
本文件面向需要将Word文档转换为PDF的用户，聚焦于python-office提供的docx2pdf能力。内容涵盖：
- docx2pdf函数的使用方法、输入输出路径配置
- 批量转换示例（含进度显示、错误处理与日志记录）
- 不同操作系统下的依赖要求与替代方案
- 转换过程中的常见问题（字体嵌入、图片压缩、页眉页脚等）及优化建议

## 项目结构
与Word转PDF相关的代码主要分布在以下位置：
- 示例脚本：examples/poword/word转PDF.py
- API入口：office/api/word.py
- Skill导出：skills/word/docx2pdf/__init__.py
- 跨平台兼容性提示：office/compatibility.py

```mermaid
graph TB
A["示例脚本<br/>examples/poword/word转PDF.py"] --> B["API入口<br/>office/api/word.py"]
B --> C["Skill导出<br/>skills/word/docx2pdf/__init__.py"]
B --> D["外部依赖<br/>powordWindows + Microsoft Word"]
E["跨平台提示<br/>office/compatibility.py"] -.-> B
```

**图表来源**
- [examples/poword/word转PDF.py:23-28](file://examples/poword/word转PDF.py#L23-L28)
- [office/api/word.py:20-48](file://office/api/word.py#L20-L48)
- [skills/word/docx2pdf/__init__.py:1-5](file://skills/word/docx2pdf/__init__.py#L1-L5)
- [office/compatibility.py:14-76](file://office/compatibility.py#L14-L76)

**章节来源**
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [office/api/word.py:1-48](file://office/api/word.py#L1-L48)
- [skills/word/docx2pdf/__init__.py:1-6](file://skills/word/docx2pdf/__init__.py#L1-L6)
- [office/compatibility.py:1-76](file://office/compatibility.py#L1-L76)

## 核心组件
- office.api.word.docx2pdf：对外暴露的Word转PDF函数，负责参数校验与调用底层实现。
- skills.word.docx2pdf：Skill层导出，便于通过统一入口使用。
- examples/poword/word转PDF.py：官方示例，演示如何传入文件夹路径进行批量转换。
- office.compatibility.CrossPlatformCompatibility：提供跨平台兼容性信息与首次运行提示。

关键要点：
- docx2pdf支持单个文件或文件夹作为输入；当未指定output_path时，默认与path相同。
- 该功能依赖poword库，且仅在安装了Microsoft Word的Windows环境下可用。

**章节来源**
- [office/api/word.py:20-48](file://office/api/word.py#L20-L48)
- [skills/word/docx2pdf/__init__.py:1-5](file://skills/word/docx2pdf/__init__.py#L1-L5)
- [examples/poword/word转PDF.py:23-28](file://examples/poword/word转PDF.py#L23-L28)

## 架构总览
Word转PDF在python-office中的调用链路如下：

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant Example as "示例脚本<br/>examples/poword/word转PDF.py"
participant API as "API入口<br/>office/api/word.py"
participant Poword as "外部依赖<br/>poword"
User->>Example : 导入并调用 office.word.docx2pdf(...)
Example->>API : 传递 path, output_path
API->>API : _load_poword() 检查依赖
API->>Poword : poword.docx2pdf(path, output_path)
Poword-->>API : 返回执行结果
API-->>Example : 完成转换
```

**图表来源**
- [examples/poword/word转PDF.py:23-28](file://examples/poword/word转PDF.py#L23-L28)
- [office/api/word.py:20-48](file://office/api/word.py#L20-L48)

**章节来源**
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)
- [office/api/word.py:1-48](file://office/api/word.py#L1-L48)

## 详细组件分析

### docx2pdf函数
- 作用：将Word文档转换为PDF。
- 参数：
  - path：Word文件路径或包含多个Word文件的文件夹路径（支持批量）。
  - output_path：可选的输出路径；若未提供，则默认与path一致。
- 返回值：无。
- 行为：
  - 内部通过_load_poword加载poword模块，若缺失则抛出ModuleNotFoundError，并给出“仅支持Windows + Microsoft Word”的提示。
  - 最终调用poword.docx2pdf完成转换。

```mermaid
flowchart TD
Start(["进入 docx2pdf"]) --> CheckOut{"是否提供 output_path?"}
CheckOut --> |否| SetOut["设置 output_path = path"]
CheckOut --> |是| UseOut["使用传入的 output_path"]
SetOut --> Load["加载 poword 模块"]
UseOut --> Load
Load --> Call["调用 poword.docx2pdf(path, output_path)"]
Call --> End(["结束"])
```

**图表来源**
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)

**章节来源**
- [office/api/word.py:20-48](file://office/api/word.py#L20-L48)

### 示例脚本
- 展示了如何调用office.word.docx2pdf，传入一个文件夹路径作为path，并指定output_path为子目录。
- 注释说明支持批量转换，且输出目录不存在时会自动创建。

**章节来源**
- [examples/poword/word转PDF.py:1-29](file://examples/poword/word转PDF.py#L1-L29)

### Skill导出
- 将docx2pdf从API层导出到Skill层，便于统一入口访问。

**章节来源**
- [skills/word/docx2pdf/__init__.py:1-5](file://skills/word/docx2pdf/__init__.py#L1-L5)

## 依赖与平台要求
- Windows：
  - 需要安装Microsoft Word。
  - 需要安装poword库（由python-office在调用时动态导入）。
  - 若缺少poword，会抛出ModuleNotFoundError，并提示“仅支持安装了Microsoft Word和poword的Windows环境”。
- macOS/Linux：
  - 当前API层直接依赖poword，而poword属于Windows专用能力。
  - 在非Windows系统上首次运行时会收到跨平台兼容性提示，建议使用LibreOffice Writer或在线转换工具作为替代方案。

```mermaid
graph LR
Win["Windows"] --> MSW["Microsoft Word"]
Win --> POW["poword库"]
Mac["macOS"] --> LO["LibreOffice Writer替代方案"]
Lin["Linux"] --> LO
Note["提示：当前API依赖poword，仅Windows可用"]
```

**图表来源**
- [office/api/word.py:20-29](file://office/api/word.py#L20-L29)
- [office/compatibility.py:64-76](file://office/compatibility.py#L64-L76)
- [office/compatibility.py:213-228](file://office/compatibility.py#L213-L228)

**章节来源**
- [office/api/word.py:20-29](file://office/api/word.py#L20-L29)
- [office/compatibility.py:14-76](file://office/compatibility.py#L14-L76)
- [office/compatibility.py:213-228](file://office/compatibility.py#L213-L228)

## 批量转换指南
基于示例脚本的思路，批量转换可按以下步骤进行：
- 准备输入文件夹，其中包含若干Word文件（.doc/.docx）。
- 指定output_path为目标目录（如input_dir/docx2pdf），不存在时会自动创建。
- 调用office.word.docx2pdf(path=输入文件夹, output_path=输出文件夹)。
- 如需进度显示、错误处理与日志记录，可在外层封装循环与异常捕获逻辑，并在每个文件转换前后记录日志。

注意：
- 当前API层docx2pdf本身不直接返回转换结果，也不提供内置进度回调；建议在应用层自行实现进度与日志。
- 若遇到权限问题或磁盘空间不足，应在外层捕获异常并记录失败原因。

**章节来源**
- [examples/poword/word转PDF.py:23-28](file://examples/poword/word转PDF.py#L23-L28)
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)

## 常见问题与排错
- 缺少poword或Microsoft Word：
  - 现象：抛出ModuleNotFoundError，提示仅支持Windows + Microsoft Word。
  - 解决：在Windows上安装Microsoft Word与poword；或在非Windows系统上使用LibreOffice Writer等替代方案。
- 输出路径不存在：
  - 现象：示例注释指出会自动创建输出目录。
  - 建议：确保对目标目录有写入权限。
- 批量转换中部分文件失败：
  - 建议：在外层循环中对每个文件单独try/except，记录失败文件与错误信息，继续处理其他文件。
- 跨平台限制：
  - 现象：在非Windows系统首次运行出现兼容性提示。
  - 建议：参考兼容性提示中的替代方案（LibreOffice Writer或在线服务）。

**章节来源**
- [office/api/word.py:20-29](file://office/api/word.py#L20-L29)
- [examples/poword/word转PDF.py:17-20](file://examples/poword/word转PDF.py#L17-L20)
- [office/compatibility.py:78-152](file://office/compatibility.py#L78-L152)

## 性能与质量建议
- PDF质量与页面布局：
  - 当前API层docx2pdf未暴露PDF质量、页面布局等高级参数；这些选项通常由底层poword或Microsoft Word的导出机制决定。
  - 如需精细控制，可考虑在Word模板中预设样式与布局，或通过第三方工具链（如LibreOffice命令行）配合批处理脚本实现。
- 字体嵌入：
  - 建议在Word中使用常见字体或提前嵌入字体，避免转换后字体缺失。
- 图片压缩：
  - 可在Word中预先压缩图片以减少PDF体积；或使用后续PDF优化工具进行二次压缩。
- 页眉页脚：
  - 确保Word文档的页眉页脚已正确设置；转换效果受底层引擎渲染策略影响。

[本节为通用建议，不直接分析具体源码文件]

## 结论
- python-office提供了简洁的docx2pdf接口，适合在Windows环境下快速将Word批量转换为PDF。
- 该功能依赖poword与Microsoft Word；在非Windows系统上需采用替代方案（如LibreOffice Writer）。
- 对于批量场景，建议在应用层实现进度显示、错误处理与日志记录，以获得更稳健的自动化体验。
- 若需控制PDF质量、页面布局等细节，可通过Word模板与外部工具链协同实现。