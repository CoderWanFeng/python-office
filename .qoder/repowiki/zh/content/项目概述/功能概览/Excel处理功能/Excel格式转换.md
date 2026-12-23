# Excel格式转换

<cite>
**本文引用的文件**   
- [office/api/excel.py](file://office/api/excel.py)
- [examples/poexcel/Excel转PDF.py](file://examples/poexcel/Excel转PDF.py)
- [skills/excel/excel2pdf/__init__.py](file://skills/excel/excel2pdf/__init__.py)
- [skills/excel/excel2json/__init__.py](file://skills/excel/excel2json/__init__.py)
- [skills/excel/excel2csv/__init__.py](file://skills/excel/excel2csv/__init__.py)
- [office/lib/excel/excel2json.py](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2csv.py](file://office/lib/excel/excel2csv.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与兼容性](#性能与兼容性)
8. [常见问题与排错](#常见问题与排错)
9. [结论](#结论)
10. [附录：参数与输出规范](#附录参数与输出规范)

## 简介
本文件聚焦于 Excel 文件格式转换能力，覆盖以下三个方向：
- Excel 转 PDF：将指定工作表导出为 PDF，适合打印、归档和对外分发。
- Excel 转 JSON：将工作表数据转换为结构化 JSON，适合接口测试、数据库导入、前端 Mock。
- Excel 转 CSV：将工作表导出为 CSV，适合系统对接、命令行工具处理与轻量文本存档。

文档提供调用方式、参数说明、输出格式、数据保留策略、兼容性处理、常见问题与性能优化建议，帮助在不同场景下选择合适的转换方案。

## 项目结构
与 Excel 格式转换相关的代码分布在三层：
- API 层：统一对外暴露的函数入口（如 excel2pdf）。
- Skills 层：按功能模块组织的可复用技能包，便于按需导入。
- 实现层：excel2json / excel2csv 的实现位于 `office/lib/excel/`，随 `python-office` 包一起发布，Skills 层直接转发调用。

```mermaid
graph TB
A["用户代码"] --> B["API 层<br/>office.api.excel"]
B --> C["Skills 层<br/>skills.excel.*"]
C --> D["实现层<br/>poexcel / openpyxl / csv / json"]
C --> E["office.lib 实现层<br/>excel2json / excel2csv"]
```

图示来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)
- [office/lib/excel/excel2json.py:1-168](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2csv.py:1-119](file://office/lib/excel/excel2csv.py)

章节来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)

## 核心组件
- Excel 转 PDF
  - 入口：office.api.excel.excel2pdf
  - 行为：将指定工作表导出为 PDF，返回 None
  - 适用：报表打印、归档、跨平台预览
- Excel 转 JSON
  - 入口：skills.excel.excel2json.excel2json
  - 行为：读取工作表并生成 Python 对象，可选择写入 JSON 文件
  - 适用：接口测试、数据库导入、前端 Mock
- Excel 转 CSV
  - 入口：skills.excel.excel2csv.excel2csv
  - 行为：将一个或多个工作表导出为 CSV，返回结果摘要
  - 适用：系统对接、命令行工具、轻量文本存档

章节来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)

## 架构总览
下图展示从用户代码到具体实现的调用链，以及不同转换路径的数据流向。

```mermaid
sequenceDiagram
participant U as "用户代码"
participant API as "office.api.excel"
participant SK as "skills.excel.*"
participant IMPL as "实现层(openpyxl/csv/json)"
Note over U,IMPL : Excel 转 PDF
U->>API : 调用 excel2pdf(excel_path, pdf_path, sheet_id)
API->>IMPL : 委托 poexcel.excel2pdf(...)
IMPL-->>U : 完成，无返回值
Note over U,IMPL : Excel 转 JSON
U->>SK : 调用 excel2json(excel_path, sheet_name, orient, output_path, indent, ensure_ascii)
SK->>IMPL : openpyxl 读取工作表
IMPL-->>SK : 行/列数据
SK->>IMPL : 构建 records/columns/values
SK->>IMPL : 可选写入 JSON 文件
IMPL-->>U : 返回 Python 对象或已写文件
Note over U,IMPL : Excel 转 CSV
U->>SK : 调用 excel2csv(excel_path, output_dir, sheet_name, encoding, delimiter)
SK->>IMPL : openpyxl 读取工作表
IMPL-->>SK : 行数据
SK->>IMPL : 使用 csv 写入文件
IMPL-->>U : 返回结果摘要(files, rows, encoding, delimiter)
```

图示来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)
- [office/lib/excel/excel2json.py:32-99](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2csv.py:28-105](file://office/lib/excel/excel2csv.py)

## 详细组件分析

### Excel 转 PDF（excel2pdf）
- 功能概述
  - 将 Excel 文件的指定工作表转换为 PDF 文件。
  - 默认处理第一个工作表，可通过 sheet_id 选择其他工作表。
- 调用方式
  - 通过 API 层直接调用：office.excel.excel2pdf(...)
  - 示例参考：examples/poexcel/Excel转PDF.py
- 参数说明
  - excel_path：输入 Excel 文件路径
  - pdf_path：输出 PDF 文件路径
  - sheet_id：工作表索引，默认 0（第一个工作表）
- 返回值
  - None
- 数据保留与兼容性
  - 该功能依赖底层 poexcel 实现，通常借助系统级渲染引擎保证视觉一致性（公式、图表、条件格式等）。
  - 在 Windows 环境下，COM 方式能较好还原 Excel 的打印效果；在其他平台可能受限于可用后端。
- 典型用法
  - 单工作表导出：默认 sheet_id=0
  - 多工作表批量导出：循环不同 sheet_id 分别导出

```mermaid
flowchart TD
Start(["开始"]) --> CheckInput["校验输入路径与工作表索引"]
CheckInput --> CallPOExcel["调用 poexcel.excel2pdf(...)"]
CallPOExcel --> WritePDF["生成 PDF 文件"]
WritePDF --> End(["结束"])
```

图示来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [examples/poexcel/Excel转PDF.py:1-25](file://examples/poexcel/Excel转PDF.py#L1-L25)

章节来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [examples/poexcel/Excel转PDF.py:1-25](file://examples/poexcel/Excel转PDF.py#L1-L25)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)

### Excel 转 JSON（excel2json）
- 功能概述
  - 将工作表数据转换为 Python 对象，支持三种输出结构：records、columns、values。
  - 可选择同时写入 JSON 文件，控制缩进与 ASCII 转义。
- 调用方式
  - 通过 Skills 层导入：from skills.excel import excel2json
  - 实现位于 `office/lib/excel/excel2json.py`，随 `python-office` 包一起发布。
- 参数说明
  - excel_path：Excel 文件路径（支持 .xlsx）
  - sheet_name：工作表名称，None 表示第一个工作表
  - orient：输出结构，可选 'records'、'columns'、'values'，默认 'records'
  - output_path：JSON 文件输出路径，None 表示不写文件
  - indent：写入文件时的缩进空格数，None 表示压缩成一行
  - ensure_ascii：True 时中文写成 \uXXXX 转义，False 保留中文原文
- 返回值
  - orient='records'：list，每项是「列名 -> 值」的 dict
  - orient='columns'：dict，每项是「列名 -> 值列表」
  - orient='values'：list，每项是一行的值列表，不含表头
- 数据保留与兼容性
  - 空单元格转为 None
  - 日期时间类型转为 ISO 字符串
  - 数字、布尔、字符串原样保留
  - 重复列名自动加 _2、_3 后缀，避免字典键冲突
- 错误处理
  - 文件不存在：FileNotFoundError
  - 工作表不存在：ValueError
  - 表格为空：ValueError
  - 输出目录不可写：OSError
  - orient 取值非法：ValueError

```mermaid
flowchart TD
S(["开始"]) --> VPath["校验 excel_path 是否存在"]
VPath --> VOrient{"orient 是否合法"}
VOrient --> |否| ErrOrient["抛出 ValueError"]
VOrient --> |是| LoadSheet["openpyxl 读取工作表"]
LoadSheet --> BuildData["根据 orient 构建数据"]
BuildData --> MaybeWrite{"是否指定 output_path"}
MaybeWrite --> |是| WriteJSON["写入 JSON 文件"]
MaybeWrite --> |否| ReturnObj["返回 Python 对象"]
WriteJSON --> ReturnObj
ReturnObj --> E(["结束"])
```

图示来源
- [office/lib/excel/excel2json.py:32-99](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2json.py:102-144](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2json.py:147-167](file://office/lib/excel/excel2json.py)

章节来源
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [office/lib/excel/excel2json.py:1-168](file://office/lib/excel/excel2json.py)

### Excel 转 CSV（excel2csv）
- 功能概述
  - 将一个或多个工作表导出为 CSV 文件。
  - 支持自定义编码与分隔符，默认 utf-8-sig 编码以避免 Excel 打开中文乱码。
- 调用方式
  - 通过 Skills 层导入：from skills.excel import excel2csv
  - 实现位于 `office/lib/excel/excel2csv.py`，随 `python-office` 包一起发布。
- 参数说明
  - excel_path：Excel 文件路径（支持 .xlsx）
  - output_dir：CSV 输出目录，None 表示与 Excel 同目录
  - sheet_name：只导出指定工作表，None 表示全部工作表
  - encoding：输出编码，默认 'utf-8-sig'
  - delimiter：分隔符，默认 ','
- 返回值
  - files：生成的 CSV 文件绝对路径列表
  - rows：工作表名 -> 写出的数据行数（不含表头）
  - encoding：实际使用的编码
  - delimiter：实际使用的分隔符
- 数据保留与兼容性
  - 空单元格转为空字符串
  - 多工作表时文件名追加安全化的工作表名片段
  - 去除末尾空行，避免多余空白记录
- 错误处理
  - 文件不存在：FileNotFoundError
  - 输出目录不存在：FileNotFoundError
  - 工作表不存在：ValueError
  - delimiter 为空：ValueError
  - 文件写入失败：OSError

```mermaid
flowchart TD
S(["开始"]) --> VPath["校验 excel_path 是否存在"]
VPath --> VDelim{"delimiter 是否为空"}
VDelim --> |是| ErrDelim["抛出 ValueError"]
VDelim --> |否| VDir["校验输出目录是否存在"]
VDir --> |否| ErrDir["抛出 FileNotFoundError"]
VDir --> |是| OpenWB["openpyxl 加载工作簿"]
OpenWB --> SelectSheets{"是否指定 sheet_name"}
SelectSheets --> |否| AllSheets["遍历所有工作表"]
SelectSheets --> |是| OneSheet["仅处理指定工作表"]
AllSheets --> CleanRows["清理末尾空行"]
OneSheet --> CleanRows
CleanRows --> WriteCSV["csv.writer 写入文件"]
WriteCSV --> Collect["收集文件路径与行数"]
Collect --> CloseWB["关闭工作簿"]
CloseWB --> Return["返回结果摘要"]
Return --> E(["结束"])
```

图示来源
- [office/lib/excel/excel2csv.py:28-105](file://office/lib/excel/excel2csv.py)
- [office/lib/excel/excel2csv.py:108-118](file://office/lib/excel/excel2csv.py)

章节来源
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)
- [office/lib/excel/excel2csv.py:1-119](file://office/lib/excel/excel2csv.py)

## 依赖关系分析
- API 层依赖
  - office.api.excel.excel2pdf 委托给 poexcel.excel2pdf
- Skills 层依赖
  - excel2json 与 excel2csv 直接从 `office.lib.excel` 导入实现
  - 实现位于 `office/lib/excel/`，随 `python-office` 包发布
- 实现层依赖
  - excel2json：openpyxl、json、datetime、os
  - excel2csv：openpyxl、csv、re、os

```mermaid
graph LR
API["office.api.excel"] --> POE["poexcel"]
SKJ["skills.excel.excel2json"] --> IMPJ["office.lib.excel.excel2json"]
SKC["skills.excel.excel2csv"] --> IMPC["office.lib.excel.excel2csv"]
IMPJ --> OPX["openpyxl"]
IMPJ --> J["json"]
IMPJ --> DT["datetime"]
IMPJ --> OS["os"]
IMPC --> OPX
IMPC --> CS["csv"]
IMPC --> RE["re"]
```

图示来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)
- [office/lib/excel/excel2json.py:22-26](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2csv.py:18-22](file://office/lib/excel/excel2csv.py)

章节来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)

## 性能与兼容性
- Excel 转 PDF
  - 性能：依赖系统级渲染引擎，复杂图表与公式会增加转换时间
  - 兼容性：Windows 下 COM 方式效果最佳；非 Windows 平台需确认后端可用性
  - 建议：
    - 批量转换时尽量复用进程或实例（由底层 poexcel 管理）
    - 避免超大工作表或过多图片，必要时拆分工作表
- Excel 转 JSON
  - 性能：read_only=True 模式降低内存占用；iter_rows(values_only=True) 提升读取效率
  - 兼容性：日期时间统一为 ISO 字符串；布尔、数字、字符串保持原类型
  - 建议：
    - 大文件优先使用 records 或 columns 结构，避免 values 二维数组过大
    - 如需压缩输出，设置 indent=None
- Excel 转 CSV
  - 性能：逐行写入，避免一次性加载全部数据到内存
  - 兼容性：默认 utf-8-sig 编码确保 Excel 打开不乱码；Linux 工具链消费时可改为 utf-8
  - 建议：
    - 多工作表导出时注意文件名冲突，已自动安全化处理
    - 合理设置 delimiter，匹配目标系统要求

[本节为通用指导，不直接分析具体文件]

## 常见问题与排错
- Excel 转 PDF
  - 问题：PDF 内容错位或样式丢失
    - 原因：非 Windows 平台缺少渲染后端或字体缺失
    - 解决：安装必要字体；或在 Windows 环境下运行
  - 问题：sheet_id 越界
    - 解决：检查工作簿中工作表数量，确保索引有效
- Excel 转 JSON
  - 问题：提示缺少 openpyxl
    - 原因：未安装可选依赖 openpyxl
    - 解决：执行 pip install openpyxl
  - 问题：表格为空或工作表不存在
    - 解决：检查 excel_path 与 sheet_name 是否正确
  - 问题：输出目录不可写
    - 解决：确保 output_path 所在目录存在且可写
- Excel 转 CSV
  - 问题：中文乱码
    - 解决：保持默认 utf-8-sig；若 Linux 工具链消费，改为 utf-8
  - 问题：分隔符不符合预期
    - 解决：设置 delimiter 为 ';' 或 '\t'
  - 问题：输出目录不存在
    - 解决：提前创建目录或使用默认目录（与 Excel 同目录）

章节来源
- [skills/excel/excel2json/__init__.py:1-30](file://skills/excel/excel2json/__init__.py#L1-L30)
- [skills/excel/excel2csv/__init__.py:1-30](file://skills/excel/excel2csv/__init__.py#L1-L30)
- [office/lib/excel/excel2json.py:65-99](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel2csv.py:58-65](file://office/lib/excel/excel2csv.py)

## 结论
- Excel 转 PDF 适合需要稳定排版与跨平台预览的场景，推荐在 Windows 环境下使用以获得最佳视觉效果。
- Excel 转 JSON 适合程序消费的结构化数据场景，支持多种输出结构，便于接口测试与数据导入。
- Excel 转 CSV 适合轻量文本存档与系统对接，默认编码与分隔符配置兼顾易用性与兼容性。
- 在实际工程中，应根据数据规模、目标系统与下游工具链选择合适的转换方案，并结合性能与兼容性建议进行调优。

[本节为总结性内容，不直接分析具体文件]

## 附录：参数与输出规范

### Excel 转 PDF
- 参数
  - excel_path：str，必填
  - pdf_path：str，必填
  - sheet_id：int，默认 0
- 返回值
  - None
- 输出
  - PDF 文件

章节来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)

### Excel 转 JSON
- 参数
  - excel_path：str，必填
  - sheet_name：str，可选，默认 None
  - orient：str，可选，默认 'records'，可选 'records'/'columns'/'values'
  - output_path：str，可选，默认 None
  - indent：int，可选，默认 2
  - ensure_ascii：bool，可选，默认 False
- 返回值
  - list 或 dict，取决于 orient
- 输出
  - Python 对象；若指定 output_path，则同时写入 JSON 文件

章节来源
- [office/lib/excel/excel2json.py:32-99](file://office/lib/excel/excel2json.py)

### Excel 转 CSV
- 参数
  - excel_path：str，必填
  - output_dir：str，可选，默认 None
  - sheet_name：str，可选，默认 None
  - encoding：str，可选，默认 'utf-8-sig'
  - delimiter：str，可选，默认 ','
- 返回值
  - dict，包含 files、rows、encoding、delimiter
- 输出
  - 一个或多个 CSV 文件

章节来源
- [office/lib/excel/excel2csv.py:28-105](file://office/lib/excel/excel2csv.py)