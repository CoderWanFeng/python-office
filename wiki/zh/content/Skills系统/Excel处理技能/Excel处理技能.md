# Excel处理技能

<cite>
**本文引用的文件**   
- [skills/excel/__init__.py](file://skills/excel/__init__.py)
- [skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- [skills/excel/fake2excel/__init__.py](file://skills/excel/fake2excel/__init__.py)
- [skills/excel/merge2excel/SKILL.md](file://skills/excel/merge2excel/SKILL.md)
- [skills/excel/merge2excel/__init__.py](file://skills/excel/merge2excel/__init__.py)
- [skills/excel/sheet2excel/SKILL.md](file://skills/excel/sheet2excel/SKILL.md)
- [skills/excel/sheet2excel/__init__.py](file://skills/excel/sheet2excel/__init__.py)
- [skills/excel/merge2sheet/SKILL.md](file://skills/excel/merge2sheet/SKILL.md)
- [skills/excel/merge2sheet/__init__.py](file://skills/excel/merge2sheet/__init__.py)
- [skills/excel/find_excel_data/SKILL.md](file://skills/excel/find_excel_data/SKILL.md)
- [skills/excel/find_excel_data/__init__.py](file://skills/excel/find_excel_data/__init__.py)
- [skills/excel/split_excel_by_column/SKILL.md](file://skills/excel/split_excel_by_column/SKILL.md)
- [skills/excel/split_excel_by_column/__init__.py](file://skills/excel/split_excel_by_column/__init__.py)
- [skills/excel/excel2pdf/SKILL.md](file://skills/excel/excel2pdf/SKILL.md)
- [skills/excel/excel2pdf/__init__.py](file://skills/excel/excel2pdf/__init__.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与批量优化建议](#性能与批量优化建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件系统化文档化Excel处理相关的12个Skills，重点覆盖以下核心能力：
- fake2excel（模拟数据生成）
- merge2excel（多文件合并到不同工作表）
- sheet2excel（工作表拆分）
- merge2sheet（多工作表合并到同一工作表）
- find_excel_data（数据查询）
- split_excel_by_column（按列拆分）
- excel2pdf（格式转换）

每个Skill均提供参数配置、返回值格式、使用示例与注意事项，并给出批量处理的优化建议与常见问题解决方案。

## 项目结构
Excel Skills以“功能目录 + SKILL.md + __init__.py”的标准化方式组织，统一通过 skills.excel 包对外暴露接口。

```mermaid
graph TB
subgraph "Excel Skills"
A["fake2excel"]
B["merge2excel"]
C["sheet2excel"]
D["merge2sheet"]
E["find_excel_data"]
F["split_excel_by_column"]
G["excel2pdf"]
end
H["skills/excel/__init__.py<br/>统一导出所有Skill"] --> A
H --> B
H --> C
H --> D
H --> E
H --> F
H --> G
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

## 核心组件
本节概述各Skill的职责边界与调用入口：
- fake2excel：根据列名与行数生成模拟数据，支持中英文语言环境
- merge2excel：将目录下多个Excel合并到一个新Excel的不同Sheet中
- sheet2excel：将一个Excel中的多个Sheet拆分为独立文件
- merge2sheet：将多个Excel中的所有Sheet合并到同一个Sheet
- find_excel_data：在指定目录的Excel中搜索关键词，返回匹配的文件、行号与详情
- split_excel_by_column：按指定列的唯一值拆分Excel为多个文件
- excel2pdf：将指定Sheet转换为PDF

章节来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/excel/merge2excel/SKILL.md:1-54](file://skills/excel/merge2excel/SKILL.md#L1-L54)
- [skills/excel/sheet2excel/SKILL.md:1-54](file://skills/excel/sheet2excel/SKILL.md#L1-L54)
- [skills/excel/merge2sheet/SKILL.md:1-52](file://skills/excel/merge2sheet/SKILL.md#L1-L52)
- [skills/excel/find_excel_data/SKILL.md:1-54](file://skills/excel/find_excel_data/SKILL.md#L1-L54)
- [skills/excel/split_excel_by_column/SKILL.md:1-53](file://skills/excel/split_excel_by_column/SKILL.md#L1-L53)
- [skills/excel/excel2pdf/SKILL.md:1-56](file://skills/excel/excel2pdf/SKILL.md#L1-L56)

## 架构总览
所有Excel Skill均以薄封装形式存在，实际逻辑委托给 office.api.excel 模块。统一入口位于 skills/excel/__init__.py，便于集中管理与按需导入。

```mermaid
graph LR
User["用户代码"] --> API["skills.excel 统一入口<br/>__init__.py"]
API --> F2E["fake2excel"]
API --> M2X["merge2excel"]
API --> S2X["sheet2excel"]
API --> M2S["merge2sheet"]
API --> FED["find_excel_data"]
API --> SEBC["split_excel_by_column"]
API --> E2P["excel2pdf"]
F2E --> CoreA["office.api.excel.fake2excel"]
M2X --> CoreB["office.api.excel.merge2excel"]
S2X --> CoreC["office.api.excel.sheet2excel"]
M2S --> CoreD["office.api.excel.merge2sheet"]
FED --> CoreE["office.api.excel.find_excel_data"]
SEBC --> CoreF["office.api.excel.split_excel_by_column"]
E2P --> CoreG["office.api.excel.excel2pdf"]
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)

## 详细组件分析

### fake2excel（模拟数据生成）
- 功能：自动生成Excel并填充指定列的模拟数据，支持中英文语言环境
- 参数
  - columns：list，可选，默认['name']，需要生成的列名
  - rows：int，可选，默认1，生成的行数
  - path：str，可选，默认'./fake2excel.xlsx'，输出路径
  - language：str，可选，默认'zh_CN'，'zh_CN'中文，'english'英文
- 返回值：None
- 使用示例
  - 生成中文测试数据
  - 生成英文测试数据
- 注意事项
  - 列名需参考官方支持的字段列表
  - 大数据量时注意磁盘空间与IO开销

```mermaid
sequenceDiagram
participant U as "用户代码"
participant S as "skills.excel.fake2excel"
participant O as "office.api.excel.fake2excel"
U->>S : 调用 fake2excel(columns, rows, path, language)
S->>O : 转发参数
O-->>S : 写入Excel并返回
S-->>U : None
```

图表来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)

章节来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)

### merge2excel（多文件合并到不同工作表）
- 功能：将目录下所有Excel合并到新Excel的不同Sheet中
- 参数
  - dir_path：str，必填，包含多个Excel文件的目录路径
  - output_file：str，可选，默认'merge2excel.xlsx'，输出路径
- 返回值：None
- 使用示例：将某目录下的Excel合并为一个文件的不同Sheet

```mermaid
flowchart TD
Start(["开始"]) --> Scan["扫描目录下的Excel文件"]
Scan --> ForEach{"遍历每个文件"}
ForEach --> |是| ReadSheet["读取源文件Sheet"]
ReadSheet --> WriteNew["写入目标Excel的新Sheet"]
WriteNew --> ForEach
ForEach --> |否| Save["保存合并后的Excel"]
Save --> End(["结束"])
```

图表来源
- [skills/excel/merge2excel/SKILL.md:1-54](file://skills/excel/merge2excel/SKILL.md#L1-L54)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)

章节来源
- [skills/excel/merge2excel/SKILL.md:1-54](file://skills/excel/merge2excel/SKILL.md#L1-L54)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)

### sheet2excel（工作表拆分）
- 功能：将一个Excel中的多个Sheet拆分为独立文件
- 参数
  - file_path：str，必填，待拆分Excel路径
  - output_path：str，可选，默认'./'，输出目录
- 返回值：None
- 使用示例：将multi_sheet.xlsx按Sheet拆分为多个文件

```mermaid
flowchart TD
Start(["开始"]) --> Load["加载Excel文件"]
Load --> Sheets["获取所有Sheet名称"]
Sheets --> ForEach{"遍历Sheet"}
ForEach --> |是| Export["导出当前Sheet为独立Excel"]
Export --> ForEach
ForEach --> |否| Done(["完成"])
```

图表来源
- [skills/excel/sheet2excel/SKILL.md:1-54](file://skills/excel/sheet2excel/SKILL.md#L1-L54)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)

章节来源
- [skills/excel/sheet2excel/SKILL.md:1-54](file://skills/excel/sheet2excel/SKILL.md#L1-L54)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)

### merge2sheet（多工作表合并到同一工作表）
- 功能：将多个Excel的所有Sheet合并到同一个Sheet
- 参数
  - dir_path：str，必填，包含多个Excel文件的目录路径
  - output_sheet_name：str，可选，默认'Sheet1'，合并后Sheet名称
  - output_excel_name：str，可选，默认'merge2sheet'，输出文件名
- 返回值：None
- 使用示例：将所有数据汇总至AllData Sheet

```mermaid
sequenceDiagram
participant U as "用户代码"
participant S as "skills.excel.merge2sheet"
participant O as "office.api.excel.merge2sheet"
U->>S : 调用 merge2sheet(dir_path, output_sheet_name, output_excel_name)
S->>O : 转发参数
O-->>S : 合并并返回
S-->>U : None
```

图表来源
- [skills/excel/merge2sheet/SKILL.md:1-52](file://skills/excel/merge2sheet/SKILL.md#L1-L52)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)

章节来源
- [skills/excel/merge2sheet/SKILL.md:1-52](file://skills/excel/merge2sheet/SKILL.md#L1-L52)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)

### find_excel_data（数据查询）
- 功能：在指定目录的Excel中搜索关键词，返回匹配的文件、行号与详情
- 参数
  - search_key：str，必填，搜索关键词
  - target_dir：str，必填，搜索目录路径
- 返回值：None（结果直接打印输出）
- 使用示例：在订单数据目录中搜索“订单”

```mermaid
flowchart TD
Start(["开始"]) --> ListFiles["列出target_dir下Excel文件"]
ListFiles --> ForFile{"遍历文件"}
ForFile --> |是| Search["逐Sheet/单元格搜索关键词"]
Search --> Record["记录匹配项(文件, 行号, 详情)"]
Record --> ForFile
ForFile --> |否| Print["打印搜索结果"]
Print --> End(["结束"])
```

图表来源
- [skills/excel/find_excel_data/SKILL.md:1-54](file://skills/excel/find_excel_data/SKILL.md#L1-L54)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)

章节来源
- [skills/excel/find_excel_data/SKILL.md:1-54](file://skills/excel/find_excel_data/SKILL.md#L1-L54)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)

### split_excel_by_column（按列拆分）
- 功能：根据指定列的唯一值拆分Excel为多个文件
- 参数
  - filepath：str，必填，待拆分Excel路径
  - column：int，必填，按哪一列拆分（列索引）
  - worksheet_name：str，可选，默认None，指定工作表名称；默认处理第一个工作表
- 返回值：None
- 使用示例：按第0列拆分orders.xlsx

```mermaid
flowchart TD
Start(["开始"]) --> Load["加载Excel并选择Sheet"]
Load --> Group["按column列分组唯一值"]
Group --> ForGroup{"遍历每组唯一值"}
ForGroup --> |是| Filter["筛选对应行数据"]
Filter --> Save["保存为新Excel文件(命名基于唯一值)"]
Save --> ForGroup
ForGroup --> |否| Done(["完成"])
```

图表来源
- [skills/excel/split_excel_by_column/SKILL.md:1-53](file://skills/excel/split_excel_by_column/SKILL.md#L1-L53)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

章节来源
- [skills/excel/split_excel_by_column/SKILL.md:1-53](file://skills/excel/split_excel_by_column/SKILL.md#L1-L53)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

### excel2pdf（格式转换）
- 功能：将Excel的指定Sheet转换为PDF
- 参数
  - excel_path：str，必填，Excel路径
  - pdf_path：str，必填，PDF输出路径
  - sheet_id：int，可选，默认0，工作表索引
- 返回值：None
- 使用示例：将report.xlsx的第0个Sheet转为PDF

```mermaid
sequenceDiagram
participant U as "用户代码"
participant S as "skills.excel.excel2pdf"
participant O as "office.api.excel.excel2pdf"
U->>S : 调用 excel2pdf(excel_path, pdf_path, sheet_id)
S->>O : 转发参数
O-->>S : 转换并返回
S-->>U : None
```

图表来源
- [skills/excel/excel2pdf/SKILL.md:1-56](file://skills/excel/excel2pdf/SKILL.md#L1-L56)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)

章节来源
- [skills/excel/excel2pdf/SKILL.md:1-56](file://skills/excel/excel2pdf/SKILL.md#L1-L56)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)

## 依赖关系分析
- 统一入口：skills/excel/__init__.py 集中导出所有Skill函数
- 薄封装：每个Skill的 __init__.py 仅从 office.api.excel 导入具体实现
- 外部依赖：实际数据处理逻辑由 office.api.excel 提供

```mermaid
graph LR
Root["skills/excel/__init__.py"] --> F["fake2excel/__init__.py"]
Root --> M["merge2excel/__init__.py"]
Root --> S["sheet2excel/__init__.py"]
Root --> MS["merge2sheet/__init__.py"]
Root --> FD["find_excel_data/__init__.py"]
Root --> SC["split_excel_by_column/__init__.py"]
Root --> EP["excel2pdf/__init__.py"]
F --> Core["office.api.excel"]
M --> Core
S --> Core
MS --> Core
FD --> Core
SC --> Core
EP --> Core
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)
- [skills/excel/excel2pdf/__init__.py:1-6](file://skills/excel/excel2pdf/__init__.py#L1-L6)

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)

## 性能与批量优化建议
- 批量合并（merge2excel / merge2sheet）
  - 优先使用流式读写，避免一次性加载全部数据到内存
  - 对超大文件采用分块处理或分页写入
  - 合理设置输出路径，避免频繁创建/销毁临时对象
- 批量拆分（sheet2excel / split_excel_by_column）
  - 先统计唯一值数量，预估输出文件数，必要时限制最大文件数
  - 对大表按条件过滤后再写入，减少中间数据体积
- 数据查询（find_excel_data）
  - 优先缩小搜索范围（如限定Sheet名、列名）
  - 对大规模目录采用并行扫描，但需注意I/O瓶颈
- 模拟数据（fake2excel）
  - 控制rows规模，避免一次性生成过大文件
  - 选择合适的language与columns组合，减少不必要的数据类型转换
- PDF转换（excel2pdf）
  - 仅转换必要Sheet，避免全表渲染
  - 调整页面布局与缩放，减少渲染时间

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 找不到文件或路径错误
  - 检查dir_path、file_path、output_path是否存在且可写
  - 确认相对路径在当前工作目录下有效
- 权限问题
  - 确保对输出目录具有写入权限
- 列索引错误（split_excel_by_column）
  - 确认column索引不超过实际列数
- Sheet不存在（excel2pdf）
  - 校验sheet_id是否越界，或改用worksheet_name明确指定
- 搜索无结果（find_excel_data）
  - 检查search_key是否大小写敏感或包含空格
  - 确认target_dir确实包含Excel文件

[本节为通用指导，不直接分析具体文件]

## 结论
本套Excel Skills以统一的入口和清晰的职责划分，覆盖了数据生成、合并、拆分、查询与格式转换等常见场景。通过合理的参数配置与批量优化策略，可在保证稳定性的同时提升处理效率。建议在大规模数据处理时结合流式读写与并行策略，并根据业务需求选择合适的Sheet与列维度进行裁剪与聚合。