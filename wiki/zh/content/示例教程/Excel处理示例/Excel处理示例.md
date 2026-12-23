# Excel处理示例

<cite>
**本文引用的文件**   
- [office/api/excel.py](file://office/api/excel.py)
- [skills/excel/__init__.py](file://skills/excel/__init__.py)
- [examples/poexcel/创建Excel文件.py](file://examples/poexcel/创建Excel文件.py)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py)
- [examples/poexcel/把100个Excel中符合条件的数据，汇总到1个Excel里.py](file://examples/poexcel/把100个Excel中符合条件的数据，汇总到1个Excel里.py)
- [examples/poexcel/根据内容，查询Excel.py](file://examples/poexcel/根据内容，查询Excel.py)
- [examples/poexcel/根据指定的列，拆分excel.py](file://examples/poexcel/根据指定的列，拆分excel.py)
- [examples/poexcel/统计Excel打印出来有多少页.py](file://examples/poexcel/统计Excel打印出来有多少页.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与优化建议](#性能与优化建议)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介
本教程围绕 Excel 文件的创建、读取、修改、合并、拆分、数据查询、格式转换等核心能力，提供从入门到进阶的完整示例流程。通过 python-office 提供的统一 API（office.api.excel）与 Skills 体系，用户可以以“一行代码”的方式完成复杂的数据处理任务，包括：
- 批量生成模拟数据并写入 Excel
- 将多个 Excel 合并到一个工作簿的不同 Sheet
- 将多个 Excel 的多个 Sheet 合并到一个 Sheet
- 按指定列拆分 Excel
- 跨多个 Excel 文件进行条件查询与汇总
- 将 Excel 转换为 PDF
- 统计 Excel 打印页数

## 项目结构
本仓库中与 Excel 处理相关的示例集中在 examples/poexcel 目录下，API 入口在 office/api/excel.py，Skills 统一暴露于 skills/excel/__init__.py。

```mermaid
graph TB
subgraph "示例脚本"
E1["创建Excel文件.py"]
E2["合并2个Excel的内容到一个sheet中.py"]
E3["合并多个Excel到一个Excel的不同sheet中.py"]
E4["同一个excel里的不同sheet，拆分为不同的excel文件.py"]
E5["把100个Excel中符合条件的数据，汇总到1个Excel里.py"]
E6["根据内容，查询Excel.py"]
E7["根据指定的列，拆分excel.py"]
E8["统计Excel打印出来有多少页.py"]
end
subgraph "API层"
A1["office/api/excel.py"]
end
subgraph "Skills层"
S1["skills/excel/__init__.py"]
end
E1 --> A1
E2 --> A1
E3 --> A1
E4 --> A1
E5 --> A1
E6 --> A1
E7 --> A1
E8 --> A1
A1 --> S1
```

图表来源
- [office/api/excel.py:36-170](file://office/api/excel.py#L36-L170)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

章节来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

## 核心组件
- fake2excel：自动生成包含模拟数据的 Excel 文件
- merge2excel：将多个 Excel 合并为一个工作簿的不同 Sheet
- sheet2excel：将一个 Excel 中的多个 Sheet 拆分为独立文件
- merge2sheet：将多个 Excel 的多个 Sheet 合并到一个 Sheet
- find_excel_data：在多个 Excel 中搜索关键词并返回匹配位置与详情
- split_excel_by_column：按指定列的值拆分 Excel 为多个文件
- excel2pdf：将指定 Sheet 导出为 PDF
- count4page：统计 Excel 的打印页数（由示例脚本调用 poexcel.count4page）

章节来源
- [office/api/excel.py:39-169](file://office/api/excel.py#L39-L169)
- [examples/poexcel/统计Excel打印出来有多少页.py:25-30](file://examples/poexcel/统计Excel打印出来有多少页.py#L25-L30)

## 架构总览
整体采用“示例脚本 → API 层 → Skills 层 → 底层库”的分层设计。API 层对常用操作进行封装，Skills 层提供可独立调用的功能单元，示例脚本则面向用户场景组织调用。

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant API as "office.api.excel"
participant Skills as "skills.excel"
participant Lib as "poexcel/底层库"
User->>API : 调用函数(如 merge2excel)
API->>Skills : 转发至对应 Skill
Skills->>Lib : 执行具体逻辑
Lib-->>Skills : 返回结果/状态
Skills-->>API : 返回结果/状态
API-->>User : 返回结果/状态
```

图表来源
- [office/api/excel.py:36-170](file://office/api/excel.py#L36-L170)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

## 详细组件分析

### 组件A：fake2excel（创建Excel并填充模拟数据）
- 作用：快速生成测试数据，便于演示或压测
- 关键参数：columns（列名）、rows（行数）、path（输出路径）、language（语言）
- 典型用法：在示例脚本中直接调用 office.excel.fake2excel()

```mermaid
flowchart TD
Start(["开始"]) --> Params["解析参数<br/>columns, rows, path, language"]
Params --> GenData["生成模拟数据"]
GenData --> WriteFile["写入Excel文件"]
WriteFile --> End(["结束"])
```

图表来源
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [examples/poexcel/创建Excel文件.py:19-22](file://examples/poexcel/创建Excel文件.py#L19-L22)

章节来源
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [examples/poexcel/创建Excel文件.py:1-23](file://examples/poexcel/创建Excel文件.py#L1-L23)

### 组件B：merge2excel（多Excel合并到不同Sheet）
- 作用：将指定目录下的多个 Excel 合并为一个工作簿，每个源文件一个 Sheet
- 关键参数：dir_path（源目录）、output_file（输出文件）
- 适用场景：部门报表汇总、多系统数据归档

```mermaid
flowchart TD
Start(["开始"]) --> Scan["扫描目录下的Excel文件"]
Scan --> ForEach{"遍历每个Excel"}
ForEach --> |是| ReadSheet["读取源Sheet名称与数据"]
ReadSheet --> Append["追加到目标工作簿的新Sheet"]
Append --> ForEach
ForEach --> |否| Save["保存合并后的Excel"]
Save --> End(["结束"])
```

图表来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:20-32](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L20-L32)

章节来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:1-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L1-L33)

### 组件C：merge2sheet（多Excel多Sheet合并到一个Sheet）
- 作用：将多个 Excel 的多个 Sheet 自动合并到一个 Sheet
- 关键参数：dir_path（源目录）、output_sheet_name（合并后Sheet名）、output_excel_name（输出文件名）
- 适用场景：多表头或多维度明细的统一汇总

```mermaid
sequenceDiagram
participant Script as "示例脚本"
participant API as "office.api.excel.merge2sheet"
participant Skills as "skills.excel.merge2sheet"
participant Lib as "poexcel"
Script->>API : 传入 dir_path, output_sheet_name, output_excel_name
API->>Skills : 转发调用
Skills->>Lib : 遍历目录与Sheet，聚合数据
Lib-->>Skills : 返回聚合结果
Skills-->>API : 返回结果
API-->>Script : 写出合并后的Excel
```

图表来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:24-36](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L24-L36)

章节来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:1-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L1-L37)

### 组件D：split_excel_by_column（按指定列拆分Excel）
- 作用：根据某列的唯一值将原 Excel 拆分为多个子文件
- 关键参数：filepath（源文件）、column（列索引）、worksheet_name（可选，指定Sheet）
- 适用场景：按地区/部门/产品等维度拆分数据

```mermaid
flowchart TD
Start(["开始"]) --> Load["加载Excel与指定Sheet"]
Load --> GroupBy["按指定列分组"]
GroupBy --> ForGroup{"遍历每组"}
ForGroup --> |是| Export["导出该组数据为新Excel"]
Export --> ForGroup
ForGroup --> |否| End(["结束"])
```

图表来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [examples/poexcel/根据指定的列，拆分excel.py:26-39](file://examples/poexcel/根据指定的列，拆分excel.py#L26-L39)

章节来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [examples/poexcel/根据指定的列，拆分excel.py:1-40](file://examples/poexcel/根据指定的列，拆分excel.py#L1-L40)

### 组件E：find_excel_data / query4excel（跨文件查询与汇总）
- 作用：在多个 Excel 中搜索关键词，并将匹配结果汇总到一个 Excel
- 关键参数：search_key/query_content（关键词）、target_dir/query_path（搜索目录）、output_path/output_name（输出路径与文件名）
- 适用场景：审计排查、关键字检索、跨表汇总

```mermaid
sequenceDiagram
participant Script as "示例脚本"
participant API as "office.api.excel.find_excel_data"
participant Skills as "skills.excel.find_excel_data"
participant Lib as "poexcel"
Script->>API : 传入 search_key, target_dir
API->>Skills : 转发调用
Skills->>Lib : 遍历目录与Sheet，匹配关键词
Lib-->>Skills : 返回匹配项(文件,行号,内容)
Skills-->>API : 汇总结果
API-->>Script : 写出汇总Excel
```

图表来源
- [office/api/excel.py:115-129](file://office/api/excel.py#L115-L129)
- [examples/poexcel/把100个Excel中符合条件的数据，汇总到1个Excel里.py:19-22](file://examples/poexcel/把100个Excel中符合条件的数据，汇总到1个Excel里.py#L19-L22)

章节来源
- [office/api/excel.py:115-129](file://office/api/excel.py#L115-L129)
- [examples/poexcel/把100个Excel中符合条件的数据，汇总到1个Excel里.py:1-23](file://examples/poexcel/把100个Excel中符合条件的数据，汇总到1个Excel里.py#L1-L23)

### 组件F：sheet2excel（同文件多Sheet拆分）
- 作用：将一个 Excel 中的多个 Sheet 分别拆分为独立文件
- 关键参数：file_path（源文件）、output_path（输出目录）
- 适用场景：按业务模块拆分报表

```mermaid
flowchart TD
Start(["开始"]) --> ListSheets["列出所有Sheet"]
ListSheets --> ForSheet{"遍历每个Sheet"}
ForSheet --> |是| ExportSheet["导出当前Sheet到新Excel"]
ExportSheet --> ForSheet
ForSheet --> |否| End(["结束"])
```

图表来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:22-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L22-L24)

章节来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:1-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L1-L24)

### 组件G：excel2pdf（Excel转PDF）
- 作用：将指定 Sheet 导出为 PDF
- 关键参数：excel_path（源文件）、pdf_path（输出PDF）、sheet_id（Sheet索引）
- 适用场景：报表归档、对外分发

```mermaid
flowchart TD
Start(["开始"]) --> Validate["校验输入路径与Sheet索引"]
Validate --> Convert["转换指定Sheet为PDF"]
Convert --> Save["保存PDF文件"]
Save --> End(["结束"])
```

图表来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)

章节来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)

### 组件H：count4page（统计打印页数）
- 作用：统计 Excel 的打印页数（通过 poexcel.count4page）
- 关键参数：folder_path（包含 Excel 的目录）
- 适用场景：打印成本核算、归档前检查

```mermaid
flowchart TD
Start(["开始"]) --> ScanDir["扫描目录下的Excel"]
ScanDir --> ForFile{"遍历每个Excel"}
ForFile --> |是| CountPages["计算打印页数"]
CountPages --> Accumulate["累计/记录结果"]
Accumulate --> ForFile
ForFile --> |否| Return["返回统计结果"]
Return --> End(["结束"])
```

图表来源
- [examples/poexcel/统计Excel打印出来有多少页.py:25-30](file://examples/poexcel/统计Excel打印出来有多少页.py#L25-L30)

章节来源
- [examples/poexcel/统计Excel打印出来有多少页.py:1-31](file://examples/poexcel/统计Excel打印出来有多少页.py#L1-L31)

## 依赖关系分析
- API 层（office/api/excel.py）作为统一入口，内部委托给 Skills 层或直接调用 poexcel 库
- Skills 层（skills/excel/__init__.py）集中暴露各功能点，便于按需导入与AI识别
- 示例脚本位于 examples/poexcel，面向具体业务场景组织调用

```mermaid
graph LR
Examples["示例脚本<br/>examples/poexcel/*.py"] --> API["office/api/excel.py"]
API --> Skills["skills/excel/__init__.py"]
Skills --> POEXCEL["poexcel 库"]
```

图表来源
- [office/api/excel.py:36-170](file://office/api/excel.py#L36-L170)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

章节来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

## 性能与优化建议
- 大文件处理
  - 优先使用流式或分块读取，避免一次性载入全部数据导致内存溢出
  - 合并/拆分时尽量复用已打开的工作簿对象，减少重复 I/O
- 并发与并行
  - 对目录级遍历与文件级处理可采用线程池或进程池加速
  - 注意共享资源（如日志、进度条）的同步
- 缓存与增量
  - 对频繁访问的元数据（如 Sheet 列表、列名映射）做本地缓存
  - 增量更新：仅处理变更的文件或 Sheet
- 格式兼容
  - .xls 与 .xlsx 的读写库不同，需根据扩展名选择合适后端
  - 复杂样式/公式可能无法完全保留，必要时转为纯数值或简化格式
- 打印页数统计
  - 若涉及页面布局差异，建议在固定打印机/驱动环境下统计，保证一致性

[本节为通用指导，不直接分析具体文件]

## 故障排除指南
- 找不到 poexcel 或相关依赖
  - 确认已安装 poexcel 及必要依赖；必要时单独安装 popdf/poimage 等子库
- 路径或权限问题
  - 检查输入/输出路径是否存在且具备读写权限
  - Windows 下建议使用原始字符串 r'' 避免转义
- 编码与语言
  - 生成中文数据时确保 language 参数设置为 'zh_CN'
- 版本兼容性
  - 某些功能仅在特定操作系统或 Office 环境下完全支持
- 空示例脚本
  - 部分示例脚本仅为占位，请参照 API 文档补充实际调用

章节来源
- [examples/poexcel/根据内容，查询Excel.py:1-11](file://examples/poexcel/根据内容，查询Excel.py#L1-L11)

## 结论
通过 python-office 的 Excel 处理能力，用户可以在极少的代码量内完成从数据生成、合并拆分、条件查询到格式转换的全流程自动化。结合 Skills 体系的模块化设计与示例脚本的场景化组织，既能满足日常办公需求，也便于扩展与二次开发。建议在大规模数据处理时关注内存与并发策略，并在生产环境做好错误处理与日志记录。