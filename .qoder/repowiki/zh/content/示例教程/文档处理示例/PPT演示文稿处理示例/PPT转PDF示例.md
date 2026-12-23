# PPT转PDF示例

<cite>
**本文引用的文件**   
- [office/api/ppt.py](file://office/api/ppt.py)
- [examples/poppt/ppt2pdf.py](file://examples/poppt/ppt2pdf.py)
- [office/lib/ppt/ppt2pdf_service.py](file://office/lib/ppt/ppt2pdf_service.py)
- [skills/ppt/ppt2pdf/SKILL.md](file://skills/ppt/ppt2pdf/SKILL.md)
- [tests/test_code/test_ppt.py](file://tests/test_code/test_ppt.py)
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
10. [附录：批量转换脚本与错误处理](#附录批量转换脚本与错误处理)

## 简介
本教程聚焦于使用 python-office 提供的 office.ppt.ppt2pdf() 函数，将 PowerPoint 演示文稿转换为 PDF。文档涵盖：
- 基本用法与参数说明
- 页面布局、字体嵌入、超链接保留等关键配置要点
- 复杂图表、动画、多媒体在转换中的兼容性与处理建议
- 批量转换脚本示例与错误处理机制，确保稳定可靠

注意：该功能基于 Windows 环境下的 Microsoft PowerPoint COM 接口实现，因此需要安装 Microsoft PowerPoint 并在 Windows 上运行。

## 项目结构
与 PPT 转 PDF 相关的代码主要分布在以下位置：
- API 层：office/api/ppt.py 暴露 ppt2pdf() 函数
- 服务层：office/lib/ppt/ppt2pdf_service.py 通过 win32com.client 调用 PowerPoint COM 完成导出
- 示例：examples/poppt/ppt2pdf.py 提供最小可运行示例
- 技能文档：skills/ppt/ppt2pdf/SKILL.md 描述能力与用法
- 测试：tests/test_code/test_ppt.py 包含基础用例

```mermaid
graph TB
A["用户脚本<br/>examples/poppt/ppt2pdf.py"] --> B["API层<br/>office/api/ppt.py"]
B --> C["poppt包装层<br/>外部依赖 poppt"]
C --> D["服务层<br/>office/lib/ppt/ppt2pdf_service.py"]
D --> E["PowerPoint COM<br/>win32com.client.Dispatch('PowerPoint.Application')"]
```

图示来源
- [examples/poppt/ppt2pdf.py:1-32](file://examples/poppt/ppt2pdf.py#L1-L32)
- [office/api/ppt.py:31-44](file://office/api/ppt.py#L31-L44)
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

章节来源
- [examples/poppt/ppt2pdf.py:1-32](file://examples/poppt/ppt2pdf.py#L1-L32)
- [office/api/ppt.py:31-44](file://office/api/ppt.py#L31-L44)
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

## 核心组件
- office.api.ppt.ppt2pdf(path, output_path='./')
  - 作用：将单个或批量 PPT/PPTX 文件转换为 PDF
  - 参数：
    - path：PPT 文件或文件夹路径
    - output_path：输出 PDF 的目录（默认当前目录）
  - 返回：无
- office.lib.ppt.ppt2pdf_service.ppt2pdf_single(filename, output_filename)
  - 作用：打开 PowerPoint 应用，加载指定 PPT，并另存为 PDF（SaveAs 格式码 32）
  - 依赖：win32com.client、Microsoft PowerPoint

章节来源
- [office/api/ppt.py:31-44](file://office/api/ppt.py#L31-L44)
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

## 架构总览
PPT 转 PDF 的调用链如下：
- 用户脚本调用 office.ppt.ppt2pdf()
- API 层转发到 poppt 模块（若未安装会抛出明确提示）
- poppt 内部调用 PPTType.mainPPT.ppt2pdf()（由 poppt 包提供）
- 最终通过 office.lib.ppt.ppt2pdf_service.ppt2pdf_single() 使用 PowerPoint COM 导出 PDF

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant API as "office.api.ppt"
participant Poppt as "poppt(外部)"
participant Service as "ppt2pdf_service"
participant COM as "PowerPoint COM"
User->>API : 调用 ppt2pdf(path, output_path)
API->>Poppt : 转发调用
Poppt->>Service : 调用 ppt2pdf_single()
Service->>COM : Dispatch('PowerPoint.Application')
COM-->>Service : 打开PPT并SaveAs(32)
Service-->>Poppt : 完成
Poppt-->>API : 完成
API-->>User : 完成
```

图示来源
- [office/api/ppt.py:31-44](file://office/api/ppt.py#L31-L44)
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

## 详细组件分析

### API 层：office.api.ppt.ppt2pdf
- 职责：对外暴露统一的 PPT 转 PDF 接口
- 关键点：
  - 动态导入 poppt，缺失时给出明确的依赖提示
  - 直接转发 path 与 output_path 给 poppt 的实现

```mermaid
flowchart TD
Start(["进入 ppt2pdf"]) --> LoadPoppt["尝试导入 poppt"]
LoadPoppt --> |成功| Forward["转发到 poppt.ppt2pdf"]
LoadPoppt --> |失败| RaiseErr["抛出缺少 poppt 的错误"]
Forward --> End(["结束"])
RaiseErr --> End
```

图示来源
- [office/api/ppt.py:18-44](file://office/api/ppt.py#L18-L44)

章节来源
- [office/api/ppt.py:18-44](file://office/api/ppt.py#L18-L44)

### 服务层：ppt2pdf_service.ppt2pdf_single
- 职责：通过 PowerPoint COM 打开 PPT 并导出 PDF
- 关键点：
  - 使用 win32com.client.Dispatch('PowerPoint.Application') 启动 PowerPoint
  - Presentations.Open 打开源文件
  - SaveAs(output_filename, 32) 导出为 PDF（32 为 PDF 格式码）
  - 完成后 Quit 退出 PowerPoint 进程

```mermaid
flowchart TD
S(["开始"]) --> OpenApp["启动 PowerPoint.Application"]
OpenApp --> OpenFile["Presentations.Open(filename)"]
OpenFile --> Export["SaveAs(output_filename, 32)"]
Export --> QuitApp["Quit() 退出 PowerPoint"]
QuitApp --> E(["结束"])
```

图示来源
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

章节来源
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

### 示例与技能文档
- examples/poppt/ppt2pdf.py：展示如何调用 office.ppt.ppt2pdf()，传入输入与输出路径
- skills/ppt/ppt2pdf/SKILL.md：描述能力、参数与返回值，便于 AI/工具识别与调用

章节来源
- [examples/poppt/ppt2pdf.py:1-32](file://examples/poppt/ppt2pdf.py#L1-L32)
- [skills/ppt/ppt2pdf/SKILL.md:1-50](file://skills/ppt/ppt2pdf/SKILL.md#L1-L50)

## 依赖关系分析
- 运行时依赖：
  - Windows + Microsoft PowerPoint（用于 COM 自动化）
  - win32com.client（Python 侧 COM 桥接）
  - poppt（python-office 对 PPT 能力的封装）
- 耦合关系：
  - API 层仅负责转发与依赖检查，逻辑集中在服务层
  - 服务层强依赖 PowerPoint COM，保证高保真渲染

```mermaid
graph LR
API["office.api.ppt"] --> POPPT["poppt(外部)"]
POPPT --> SERVICE["ppt2pdf_service"]
SERVICE --> WIN32["win32com.client"]
WIN32 --> PPT["Microsoft PowerPoint"]
```

图示来源
- [office/api/ppt.py:18-44](file://office/api/ppt.py#L18-L44)
- [office/lib/ppt/ppt2pdf_service.py:8-31](file://office/lib/ppt/ppt2pdf_service.py#L8-L31)

章节来源
- [office/api/ppt.py:18-44](file://office/api/ppt.py#L18-L44)
- [office/lib/ppt/ppt2pdf_service.py:8-31](file://office/lib/ppt/ppt2pdf_service.py#L8-L31)

## 性能与兼容性

### 页面布局设置
- 由于底层通过 PowerPoint 原生引擎导出，页面尺寸与版式由 PPT 模板决定
- 建议在 PPT 中预先设置好幻灯片大小与边距，以获得一致的 PDF 输出

### 字体嵌入
- PowerPoint 导出 PDF 时会尽量保留字体显示效果
- 若出现缺字或乱码，请在 PPT 中确认字体已正确安装并可被 PowerPoint 引用；必要时在 PPT 中将文本转为形状（不推荐，影响可编辑性）

### 超链接保留
- PowerPoint 导出的 PDF 通常保留超链接
- 若发现链接失效，请检查 PPT 中超链接目标是否有效，以及是否为“动作”而非普通文本链接

### 复杂图表、动画、多媒体
- 静态内容（文本、图片、表格、图表）：通常能较好保留
- 动画与过渡：PDF 是静态格式，动画不会播放；但关键帧画面通常会以静态形式呈现
- 视频与音频：PDF 不支持媒体播放，可能显示占位符或丢失；建议在 PPT 中提供截图与链接说明

### 批量转换
- 支持传入文件夹路径进行批量处理
- 输出文件名自动替换扩展名为 .pdf

章节来源
- [office/lib/ppt/ppt2pdf_service.py:12-31](file://office/lib/ppt/ppt2pdf_service.py#L12-L31)

## 故障排查指南
- 缺少 poppt 依赖
  - 现象：导入 poppt 失败，抛出 ModuleNotFoundError
  - 解决：安装 poppt 并确保 Python 环境可用
  - 参考：[office/api/ppt.py:18-28](file://office/api/ppt.py#L18-L28)
- 未安装 Microsoft PowerPoint
  - 现象：Dispatch('PowerPoint.Application') 失败
  - 解决：在 Windows 上安装 Microsoft PowerPoint
  - 参考：[office/lib/ppt/ppt2pdf_service.py:20-21](file://office/lib/ppt/ppt2pdf_service.py#L20-L21)
- 路径或权限问题
  - 现象：无法创建输出目录或写入 PDF
  - 解决：确保输出路径存在且具备写入权限
- 字体缺失导致显示异常
  - 现象：PDF 中文字体不正确或缺失
  - 解决：在 PPT 中使用系统已安装的字体，或在 PPT 中预览确认显示正常后再导出

章节来源
- [office/api/ppt.py:18-28](file://office/api/ppt.py#L18-L28)
- [office/lib/ppt/ppt2pdf_service.py:20-31](file://office/lib/ppt/ppt2pdf_service.py#L20-L31)

## 结论
- office.ppt.ppt2pdf() 提供了简洁的 PPT 转 PDF 能力，适合在 Windows + PowerPoint 环境下使用
- 通过 PowerPoint 原生引擎导出，能够较好地保留版式、字体与静态内容
- 对于动画、多媒体等动态元素，需提前在 PPT 中做适配处理
- 结合批量输入与完善的错误处理，可实现稳定可靠的自动化转换流程

## 附录：批量转换脚本与错误处理

### 基本用法示例
- 单文件转换
  - 参考：[examples/poppt/ppt2pdf.py:1-32](file://examples/poppt/ppt2pdf.py#L1-L32)
- 单元测试用例
  - 参考：[tests/test_code/test_ppt.py:17-20](file://tests/test_code/test_ppt.py#L17-L20)

### 批量转换脚本示例（思路）
- 步骤
  - 遍历输入目录，筛选 .ppt/.pptx 文件
  - 对每个文件调用 office.ppt.ppt2pdf()
  - 记录成功/失败结果，汇总报告
- 注意事项
  - 输出目录不存在时先创建
  - 捕获异常并继续处理其他文件
  - 日志记录便于回溯

### 错误处理机制建议
- 依赖检查
  - 在调用前检查 poppt 与 PowerPoint 可用性
- 异常捕获
  - 针对文件不存在、权限不足、COM 调用失败等情况分别处理
- 重试与回退
  - 对偶发性 COM 错误可增加有限次重试
  - 失败文件单独归档，便于人工复核

章节来源
- [examples/poppt/ppt2pdf.py:1-32](file://examples/poppt/ppt2pdf.py#L1-L32)
- [tests/test_code/test_ppt.py:17-20](file://tests/test_code/test_ppt.py#L17-L20)