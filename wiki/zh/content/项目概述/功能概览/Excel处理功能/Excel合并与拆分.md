# Excel合并与拆分

<cite>
**本文引用的文件**   
- [office/api/excel.py](file://office/api/excel.py)
- [office/lib/excel/SplitExcel.py](file://office/lib/excel/SplitExcel.py)
- [skills/excel/merge2excel/__init__.py](file://skills/excel/merge2excel/__init__.py)
- [skills/excel/sheet2excel/__init__.py](file://skills/excel/sheet2excel/__init__.py)
- [skills/excel/merge2sheet/__init__.py](file://skills/excel/merge2sheet/__init__.py)
- [skills/excel/split_excel_by_column/__init__.py](file://skills/excel/split_excel_by_column/__init__.py)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py)
- [examples/poexcel/根据指定的列，拆分excel.py](file://examples/poexcel/根据指定的列，拆分excel.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与内存优化](#性能与内存优化)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件面向需要批量处理Excel文件的用户与开发者，系统介绍以下能力：
- merge2excel：将多个Excel文件合并到同一个工作簿的不同工作表中
- sheet2excel：将一个Excel中的不同工作表拆分为独立文件
- merge2sheet：将多个Excel的多个工作表自动合并到同一张工作表
- split_excel_by_column：按指定列的值对Excel进行拆分

文档提供每个功能的参数说明、使用场景、调用示例路径、数据流图以及大数据量下的性能优化建议。

## 项目结构
围绕Excel合并与拆分的相关代码主要分布在以下位置：
- API层：统一对外暴露函数（office/api/excel.py）
- Skill封装层：为各功能提供Skill入口（skills/excel/*）
- 实现层：具体逻辑（如按列拆分在 office/lib/excel/SplitExcel.py）
- 示例脚本：演示用法（examples/poexcel/*.py）

```mermaid
graph TB
A["示例脚本<br/>examples/poexcel/*.py"] --> B["API层<br/>office/api/excel.py"]
B --> C["Skill封装<br/>skills/excel/*"]
B --> D["实现层<br/>office/lib/excel/SplitExcel.py"]
C --> B
```

图表来源
- [office/api/excel.py:61-151](file://office/api/excel.py#L61-L151)
- [office/lib/excel/SplitExcel.py:166-185](file://office/lib/excel/SplitExcel.py#L166-L185)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

章节来源
- [office/api/excel.py:1-34](file://office/api/excel.py#L1-L34)

## 核心组件
- merge2excel：将多个Excel文件合并到一个Excel的不同Sheet中
- sheet2excel：将同一个Excel的不同Sheet拆分为不同的Excel文件
- merge2sheet：将多个Excel的多个Sheet自动合并到同一张Sheet
- split_excel_by_column：按指定列的值拆分Excel文件

这些能力通过统一的API层暴露，Skill层提供便捷入口，SplitExcel模块负责具体的拆分实现。

章节来源
- [office/api/excel.py:61-151](file://office/api/excel.py#L61-L151)
- [office/lib/excel/SplitExcel.py:166-185](file://office/lib/excel/SplitExcel.py#L166-L185)

## 架构总览
下图展示了从示例脚本到API再到实现的调用链，以及Skill层的桥接作用。

```mermaid
sequenceDiagram
participant Ex as "示例脚本"
participant Api as "API层<br/>office/api/excel.py"
participant Sk as "Skill封装<br/>skills/excel/*"
participant Impl as "实现层<br/>office/lib/excel/SplitExcel.py"
Ex->>Api : 调用 merge2excel / sheet2excel / merge2sheet / split_excel_by_column
Api->>Sk : Skill层转发可选
Api->>Impl : 调用具体实现split_excel_by_column
Impl-->>Api : 返回结果信息
Api-->>Ex : 返回None或结果字符串
```

图表来源
- [office/api/excel.py:61-151](file://office/api/excel.py#L61-L151)
- [office/lib/excel/SplitExcel.py:166-185](file://office/lib/excel/SplitExcel.py#L166-L185)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

## 详细组件分析

### merge2excel（多文件合并到不同Sheet）
- 功能概述：将指定目录下的多个Excel文件合并到一个Excel的不同Sheet中
- 参数说明：
  - dir_path：包含多个Excel文件的目录路径
  - output_file：合并后的Excel文件路径（默认 'merge2excel.xlsx'）
- 使用场景：汇总多个部门/项目的Excel报表到一个工作簿，便于归档与查阅
- 示例脚本路径：[examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py)

```mermaid
flowchart TD
Start(["开始"]) --> ReadDir["读取目录下的Excel文件列表"]
ReadDir --> ForEach["遍历每个Excel文件"]
ForEach --> LoadSheet["加载源文件的工作表"]
LoadSheet --> AppendSheet["写入目标工作簿的新Sheet"]
AppendSheet --> Next{"是否还有文件？"}
Next --> |是| ForEach
Next --> |否| Save["保存合并后的Excel文件"]
Save --> End(["结束"])
```

图表来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:1-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L1-L33)

章节来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:1-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L1-L33)

### sheet2excel（按工作表拆分）
- 功能概述：将同一个Excel中的不同Sheet拆分为独立的Excel文件
- 参数说明：
  - file_path：待拆分的Excel文件路径
  - output_path：输出目录（默认当前目录）
- 使用场景：将一份多主题报表按Sheet拆分成独立文件，便于分发与版本管理
- 示例脚本路径：[examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py)

```mermaid
flowchart TD
Start(["开始"]) --> OpenWB["打开源Excel工作簿"]
OpenWB --> ListSheets["获取所有Sheet名称"]
ListSheets --> ForEachSheet["遍历每个Sheet"]
ForEachSheet --> CopyData["复制Sheet内容到新工作簿"]
CopyData --> SaveFile["保存为新Excel文件"]
SaveFile --> NextSheet{"是否还有Sheet？"}
NextSheet --> |是| ForEachSheet
NextSheet --> |否| End(["结束"])
```

图表来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:1-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L1-L24)

章节来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:1-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L1-L24)

### merge2sheet（合并到同一Sheet）
- 功能概述：将多个Excel的多个Sheet自动合并到同一张Sheet
- 参数说明：
  - dir_path：包含多个Excel文件的目录路径
  - output_sheet_name：合并后的Sheet名称（默认 'Sheet1'）
  - output_excel_name：合并后的Excel文件名（默认 'merge2sheet'）
- 使用场景：将多个来源的数据汇总到一张总表中，便于统一分析与导出
- 示例脚本路径：[examples/poexcel/合并2个Excel的内容到一个sheet中.py](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py)

```mermaid
flowchart TD
Start(["开始"]) --> ScanFiles["扫描目录下的Excel文件"]
ScanFiles --> IterateFiles["遍历每个Excel文件"]
IterateFiles --> IterateSheets["遍历每个Sheet"]
IterateSheets --> AppendRows["追加行到目标Sheet"]
AppendRows --> NextSheet{"是否还有Sheet？"}
NextSheet --> |是| IterateSheets
NextSheet --> |否| NextFile{"是否还有文件？"}
NextFile --> |是| IterateFiles
NextFile --> |否| SaveOutput["保存合并后的Excel文件"]
SaveOutput --> End(["结束"])
```

图表来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:1-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L1-L37)

章节来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:1-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L1-L37)

### split_excel_by_column（按列值拆分）
- 功能概述：根据指定列的值将Excel拆分为多个子文件
- 参数说明：
  - filepath：待拆分的Excel文件路径
  - column：按哪一列拆分（索引从1开始）
  - worksheet_name：指定要处理的工作表名称（可选）
- 使用场景：按地区、部门、日期等维度拆分大表，便于分发给对应负责人
- 示例脚本路径：[examples/poexcel/根据指定的列，拆分excel.py](file://examples/poexcel/根据指定的列，拆分excel.py)

```mermaid
flowchart TD
Start(["开始"]) --> DetectFormat["检测文件格式(.xlsx/.xls)"]
DetectFormat --> XLSX{"是否为.xlsx？"}
XLSX --> |是| ProcessXlsx["process_xlsx(filepath, column, worksheet_name)"]
XLSX --> |否| XLS{"是否为.xls？"}
XLS --> |是| ProcessXls["process_xls(filepath, column, worksheet_name)"]
XLS --> |否| Error["提示格式不支持并返回"]
ProcessXlsx --> GroupByCol["按列值分组行数据"]
ProcessXls --> GroupByCol
GroupByCol --> GenerateFiles["生成新文件(含合法Sheet名)"]
GenerateFiles --> ReturnResult["返回结果信息"]
Error --> End(["结束"])
ReturnResult --> End
```

图表来源
- [office/lib/excel/SplitExcel.py:166-185](file://office/lib/excel/SplitExcel.py#L166-L185)
- [office/lib/excel/SplitExcel.py:129-163](file://office/lib/excel/SplitExcel.py#L129-L163)
- [office/lib/excel/SplitExcel.py:67-96](file://office/lib/excel/SplitExcel.py#L67-L96)
- [office/lib/excel/SplitExcel.py:15-40](file://office/lib/excel/SplitExcel.py#L15-L40)
- [examples/poexcel/根据指定的列，拆分excel.py:1-40](file://examples/poexcel/根据指定的列，拆分excel.py#L1-L40)

章节来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [office/lib/excel/SplitExcel.py:15-40](file://office/lib/excel/SplitExcel.py#L15-L40)
- [office/lib/excel/SplitExcel.py:67-96](file://office/lib/excel/SplitExcel.py#L67-L96)
- [office/lib/excel/SplitExcel.py:129-163](file://office/lib/excel/SplitExcel.py#L129-L163)
- [office/lib/excel/SplitExcel.py:166-185](file://office/lib/excel/SplitExcel.py#L166-L185)
- [examples/poexcel/根据指定的列，拆分excel.py:1-40](file://examples/poexcel/根据指定的列，拆分excel.py#L1-L40)

## 依赖关系分析
- API层（office/api/excel.py）作为统一入口，内部委托给第三方库poexcel；对于split_excel_by_column，若poexcel未提供，则回退到本地实现（office/lib/excel/SplitExcel.py）
- Skill层（skills/excel/*）仅做再导出，便于以Skill方式调用

```mermaid
graph LR
Api["office/api/excel.py"] --> Poexcel["第三方库 poexcel"]
Api --> SplitLocal["office/lib/excel/SplitExcel.py"]
Skills["skills/excel/*"] --> Api
```

图表来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

章节来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

## 性能与内存优化
针对大数据量Excel处理，建议如下：
- 优先使用只读模式与数据只读解析
  - 在XLSX拆分中使用 openpyxl 的 read_only=True 与 data_only=True，减少内存占用
  - 参考：[office/lib/excel/SplitExcel.py:140-142](file://office/lib/excel/SplitExcel.py#L140-L142)
- 避免一次性加载全部单元格对象
  - 逐行迭代 rows 或 cell 访问，及时释放引用
  - 参考：[office/lib/excel/SplitExcel.py:150-158](file://office/lib/excel/SplitExcel.py#L150-L158)
- 控制Sheet命名合法性与冲突
  - 对非法字符替换与长度截断，避免异常导致失败
  - 参考：[office/lib/excel/SplitExcel.py:15-40](file://office/lib/excel/SplitExcel.py#L15-L40)
- 合理选择后端库
  - .xls 使用 xlrd/xlwt，.xlsx 使用 openpyxl，兼顾兼容性与性能
  - 参考：[office/lib/excel/SplitExcel.py:177-183](file://office/lib/excel/SplitExcel.py#L177-L183)
- 进度反馈与可观测性
  - 使用 tqdm 显示进度，便于监控大规模数据处理
  - 参考：[office/lib/excel/SplitExcel.py:89-90](file://office/lib/excel/SplitExcel.py#L89-L90)

章节来源
- [office/lib/excel/SplitExcel.py:15-40](file://office/lib/excel/SplitExcel.py#L15-L40)
- [office/lib/excel/SplitExcel.py:89-90](file://office/lib/excel/SplitExcel.py#L89-L90)
- [office/lib/excel/SplitExcel.py:140-142](file://office/lib/excel/SplitExcel.py#L140-L142)
- [office/lib/excel/SplitExcel.py:150-158](file://office/lib/excel/SplitExcel.py#L150-L158)
- [office/lib/excel/SplitExcel.py:177-183](file://office/lib/excel/SplitExcel.py#L177-L183)

## 故障排查指南
- 列索引越界
  - 现象：提示最大列数不足，无法取到指定列
  - 定位：检查 column 参数是否超过实际列数
  - 参考：[office/lib/excel/SplitExcel.py:147-148](file://office/lib/excel/SplitExcel.py#L147-L148)
- Sheet名称非法或重复
  - 现象：因包含非法字符或超长导致创建失败
  - 解决：使用内置的 _to_valid_sheet_name 进行清洗与去重
  - 参考：[office/lib/excel/SplitExcel.py:15-40](file://office/lib/excel/SplitExcel.py#L15-L40)
- 文件格式不支持
  - 现象：非 .xlsx/.xls 文件被忽略
  - 解决：确保输入为支持的Excel格式
  - 参考：[office/lib/excel/SplitExcel.py:177-183](file://office/lib/excel/SplitExcel.py#L177-L183)
- 读取异常
  - 现象：抛出“文件读取异常”或“处理异常”
  - 排查：确认文件未被占用、密码保护或损坏
  - 参考：[office/lib/excel/SplitExcel.py:78-81](file://office/lib/excel/SplitExcel.py#L78-L81), [office/lib/excel/SplitExcel.py:159-160](file://office/lib/excel/SplitExcel.py#L159-L160)

章节来源
- [office/lib/excel/SplitExcel.py:78-81](file://office/lib/excel/SplitExcel.py#L78-L81)
- [office/lib/excel/SplitExcel.py:147-148](file://office/lib/excel/SplitExcel.py#L147-L148)
- [office/lib/excel/SplitExcel.py:159-160](file://office/lib/excel/SplitExcel.py#L159-L160)
- [office/lib/excel/SplitExcel.py:177-183](file://office/lib/excel/SplitExcel.py#L177-L183)

## 结论
- merge2excel、sheet2excel、merge2sheet 提供了常用的Excel合并与拆分能力，适合日常办公自动化与数据整合
- split_excel_by_column 支持按列值拆分，具备完善的Sheet名清洗与错误提示，适合按维度拆分大表
- 在处理大数据时，应优先采用只读模式、逐行处理与合理的后端库选择，以降低内存占用并提升稳定性
- 建议在业务中结合示例脚本快速上手，并根据实际需求调整参数与输出路径