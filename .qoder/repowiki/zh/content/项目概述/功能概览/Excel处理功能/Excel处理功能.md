# Excel处理功能

<cite>
**本文引用的文件**   
- [office/api/excel.py](file://office/api/excel.py)
- [skills/excel/__init__.py](file://skills/excel/__init__.py)
- [skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- [skills/excel/merge2excel/SKILL.md](file://skills/excel/merge2excel/SKILL.md)
- [skills/excel/sheet2excel/SKILL.md](file://skills/excel/sheet2excel/SKILL.md)
- [skills/excel/merge2sheet/SKILL.md](file://skills/excel/merge2sheet/SKILL.md)
- [skills/excel/find_excel_data/SKILL.md](file://skills/excel/find_excel_data/SKILL.md)
- [skills/excel/split_excel_by_column/SKILL.md](file://skills/excel/split_excel_by_column/SKILL.md)
- [skills/excel/excel2word/SKILL.md](file://skills/excel/excel2word/SKILL.md)
- [skills/excel/excel_filter/SKILL.md](file://skills/excel/excel_filter/SKILL.md)
- [skills/excel/excel_find_replace/SKILL.md](file://skills/excel/excel_find_replace/SKILL.md)
- [skills/excel/excel_sort/SKILL.md](file://skills/excel/excel_sort/SKILL.md)
- [office/lib/excel/excel2word.py](file://office/lib/excel/excel2word.py)
- [office/lib/excel/excel_filter.py](file://office/lib/excel/excel_filter.py)
- [office/lib/excel/excel_find_replace.py](file://office/lib/excel/excel_find_replace.py)
- [office/lib/excel/excel_sort.py](file://office/lib/excel/excel_sort.py)
- [examples/poexcel/批量模拟数据.py](file://examples/poexcel/批量模拟数据.py)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py)
- [examples/poexcel/根据内容，查询Excel.py](file://examples/poexcel/根据内容，查询Excel.py)
- [examples/poexcel/根据指定的列，拆分excel.py](file://examples/poexcel/根据指定的列，拆分excel.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与优化建议](#性能与优化建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：示例与参考路径](#附录示例与参考路径)

## 简介
本章节面向Python-Office的Excel处理模块，系统介绍其提供的Excel相关技能。除原有的fake2excel（生成模拟数据）、merge2excel（多文件合并到不同Sheet）、sheet2excel（按工作表拆分）、merge2sheet（跨文件合并到同一Sheet）、find_excel_data（按关键词检索）、split_excel_by_column（按列值拆分）之外，本次更新统一迁入并新增四个Excel整理工具：excel2word（Excel工作表转换为Word表格文档）、excel_filter（多条件筛选）、excel_find_replace（单元格批量查找替换）、excel_sort（多列排序）。所有新增实现位于`office/lib/excel/`，并通过`office/api/excel.py`对外暴露，Skills层同步补齐使用说明，便于AI助手或自动化流程识别调用。

## 项目结构
Excel处理功能在仓库中的组织方式如下：
- API层：统一对外暴露函数入口，内部委托第三方库poexcel或本地实现；新增的整理工具通过延迟导入从`office.lib.excel`加载具体实现。
- Skills层：以“技能”形式提供可复用的封装与使用说明，新增四个技能的SKILL.md已纳入`skills/excel/__init__.py`的统一导出。
- Examples层：提供可直接运行的示例脚本，演示常见用法。

```mermaid
graph TB
subgraph "API层"
api_excel["office/api/excel.py"]
end
subgraph "Skills层"
s_fake["skills/excel/fake2excel/SKILL.md"]
s_merge_excel["skills/excel/merge2excel/SKILL.md"]
s_sheet2excel["skills/excel/sheet2excel/SKILL.md"]
s_merge2sheet["skills/excel/merge2sheet/SKILL.md"]
s_find["skills/excel/find_excel_data/SKILL.md"]
s_split_col["skills/excel/split_excel_by_column/SKILL.md"]
s_excel2word["skills/excel/excel2word/SKILL.md"]
s_excel_filter["skills/excel/excel_filter/SKILL.md"]
s_excel_find_replace["skills/excel/excel_find_replace/SKILL.md"]
s_excel_sort["skills/excel/excel_sort/SKILL.md"]
end
subgraph "本地实现"
lib2word["office/lib/excel/excel2word.py"]
lib_filter["office/lib/excel/excel_filter.py"]
lib_find_replace["office/lib/excel/excel_find_replace.py"]
lib_sort["office/lib/excel/excel_sort.py"]
end
subgraph "示例层"
ex_batch["examples/poexcel/批量模拟数据.py"]
ex_merge_multi["examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py"]
ex_split_sheet["examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py"]
ex_merge_to_one["examples/poexcel/合并2个Excel的内容到一个sheet中.py"]
ex_search["examples/poexcel/根据内容，查询Excel.py"]
ex_split_col_demo["examples/poexcel/根据指定的列，拆分excel.py"]
end
api_excel --> s_fake
api_excel --> s_merge_excel
api_excel --> s_sheet2excel
api_excel --> s_merge2sheet
api_excel --> s_find
api_excel --> s_split_col
api_excel --> s_excel2word
api_excel --> s_excel_filter
api_excel --> s_excel_find_replace
api_excel --> s_excel_sort
api_excel --> lib2word
api_excel --> lib_filter
api_excel --> lib_find_replace
api_excel --> lib_sort
ex_batch --> api_excel
ex_merge_multi --> api_excel
ex_split_sheet --> api_excel
ex_merge_to_one --> api_excel
ex_search --> api_excel
ex_split_col_demo --> api_excel
```

图表来源
- [office/api/excel.py:1-378](file://office/api/excel.py#L1-L378)
- [skills/excel/__init__.py:1-38](file://skills/excel/__init__.py#L1-L38)
- [office/lib/excel/excel2word.py:1-212](file://office/lib/excel/excel2word.py#L1-L212)
- [office/lib/excel/excel_filter.py:1-524](file://office/lib/excel/excel_filter.py#L1-L524)
- [office/lib/excel/excel_find_replace.py:1-241](file://office/lib/excel/excel_find_replace.py#L1-L241)
- [office/lib/excel/excel_sort.py:1-324](file://office/lib/excel/excel_sort.py#L1-L324)

章节来源
- [office/api/excel.py:1-378](file://office/api/excel.py#L1-L378)
- [skills/excel/__init__.py:1-38](file://skills/excel/__init__.py#L1-L38)

## 核心组件
本节聚焦API层对外的Excel处理函数，包括原有能力与本次新增的四个整理工具。所有函数均位于统一的API入口文件中，便于集中管理与扩展。

- fake2excel：自动生成包含模拟数据的Excel文件，支持自定义列名、行数、输出路径与语言环境
- merge2excel：将目录下多个Excel文件分别作为独立Sheet合并到一个新Excel
- sheet2excel：将一个Excel中的多个Sheet拆分为多个独立的Excel文件
- merge2sheet：将多个Excel中的所有Sheet合并到同一个目标Sheet
- find_excel_data：在指定目录下的Excel中搜索关键词，返回匹配的文件、行号与详情
- split_excel_by_column：按指定列的值将Excel拆分为多个子文件，每列唯一值一个文件
- excel2pdf：将指定工作表转换为PDF格式
- excel2csv：把Excel工作表导出为CSV文件
- excel2json：把Excel工作表转换成JSON，可选写入文件
- excel_column_stats：统计每一列的填充率、类型、唯一值数量与数值分布
- excel_dedupe：按指定列去重，并给出重复明细
- excel_diff：比对两份Excel表格的差异，可导出差异表
- excel_filter：按一个或多个条件筛选Excel数据行，可导出命中行到新表
- excel_find_replace：在单元格中批量查找并替换文本，返回逐格替换明细
- excel_sort：按一个或多个列给Excel数据行排序，可另存为新文件
- excel2word：把Excel工作表转换为Word表格文档，每个工作表对应一个章节

章节来源
- [office/api/excel.py:39-378](file://office/api/excel.py#L39-L378)

## 架构总览
Excel处理模块采用“API层 + Skills层 + Examples层”的分层设计：
- API层：定义统一接口，负责参数校验与转发；部分功能直接委托第三方库poexcel，部分功能通过本地实现兜底；新增的整理工具在函数体内延迟导入`office.lib.excel`下的具体实现，避免模块加载时强制依赖openpyxl或python-docx。
- Skills层：为每个功能提供标准化说明文档与调用示例，便于AI助手或自动化流程识别与调用。
- Examples层：提供可直接运行的脚本，覆盖常见使用场景。

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant API as "office.api.excel"
participant Poexcel as "第三方库 poexcel"
participant Local as "本地实现 office.lib.excel.*"
User->>API : 调用Excel处理函数(如 excel_filter)
alt 第三方库可用
API->>Poexcel : 转发调用(若存在)
Poexcel-->>API : 返回结果
else 第三方库不可用或为新增整理工具
API->>Local : 延迟导入并调用本地实现
Local-->>API : 返回结果
end
API-->>User : 返回执行结果
```

图表来源
- [office/api/excel.py:172-378](file://office/api/excel.py#L172-L378)

## 详细组件分析

### fake2excel（生成模拟数据）
- 功能概述：自动创建Excel并填充模拟数据，支持中英文语言环境
- 关键参数
  - columns：需要生成的列名列表，默认['name']
  - rows：生成行数，默认1
  - path：输出文件路径与名称
  - language：数据语言，'zh_CN'或'english'
- 使用场景：测试数据构造、模板生成、批量造数
- 调用方式与示例参考
  - Skills文档：[skills/excel/fake2excel/SKILL.md:18-53](file://skills/excel/fake2excel/SKILL.md#L18-L53)
  - 示例脚本：[examples/poexcel/批量模拟数据.py:25-27](file://examples/poexcel/批量模拟数据.py#L25-L27)
- 底层实现要点
  - API层对可变默认参数进行保护，避免多次调用共享状态
  - 实际生成逻辑委托给第三方库poexcel.fake2excel

```mermaid
flowchart TD
Start(["进入 fake2excel"]) --> CheckCols["检查 columns 是否为 None"]
CheckCols --> |是| SetDefault["设置 columns = ['name']"]
CheckCols --> |否| UseProvided["使用传入 columns"]
SetDefault --> CallPoexcel["调用 poexcel.fake2excel(...)"]
UseProvided --> CallPoexcel
CallPoexcel --> End(["返回 None"])
```

图表来源
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)

章节来源
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [examples/poexcel/批量模拟数据.py:1-28](file://examples/poexcel/批量模拟数据.py#L1-L28)

### merge2excel（合并多个Excel到不同Sheet）
- 功能概述：将目录下所有Excel文件分别作为独立Sheet合并到一个新Excel
- 关键参数
  - dir_path：包含多个Excel文件的目录路径
  - output_file：合并后的Excel文件路径
- 使用场景：汇总部门报表、归档历史数据、跨文件整理
- 调用方式与示例参考
  - Skills文档：[skills/excel/merge2excel/SKILL.md:18-45](file://skills/excel/merge2excel/SKILL.md#L18-L45)
  - 示例脚本：[examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:20-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L20-L33)
- 底层实现要点
  - API层直接委托poexcel.merge2excel完成合并

```mermaid
sequenceDiagram
participant Script as "示例脚本"
participant API as "office.api.excel.merge2excel"
participant Poexcel as "poexcel.merge2excel"
Script->>API : 传入 dir_path, output_file
API->>Poexcel : 转发合并请求
Poexcel-->>API : 写入合并结果
API-->>Script : 返回 None
```

图表来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:20-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L20-L33)

章节来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [skills/excel/merge2excel/SKILL.md:1-54](file://skills/excel/merge2excel/SKILL.md#L1-L54)
- [examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:1-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L1-L33)

### sheet2excel（按工作表拆分）
- 功能概述：将一个Excel中的多个Sheet拆分为多个独立Excel文件
- 关键参数
  - file_path：待拆分的Excel文件路径
  - output_path：拆分后文件的输出目录
- 使用场景：按主题拆分报表、导出各分表供下游系统消费
- 调用方式与示例参考
  - Skills文档：[skills/excel/sheet2excel/SKILL.md:18-45](file://skills/excel/sheet2excel/SKILL.md#L18-L45)
  - 示例脚本：[examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:1-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L1-L24)
- 底层实现要点
  - API层委托poexcel.sheet2excel完成拆分

```mermaid
flowchart TD
Start(["进入 sheet2excel"]) --> ValidatePath["校验 file_path 与 output_path"]
ValidatePath --> CallPoexcel["调用 poexcel.sheet2excel(...)"]
CallPoexcel --> End(["返回 None"])
```

图表来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)

章节来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)
- [skills/excel/sheet2excel/SKILL.md:1-54](file://skills/excel/sheet2excel/SKILL.md#L1-L54)
- [examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:1-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L1-L24)

### merge2sheet（合并到同一Sheet）
- 功能概述：将多个Excel的所有Sheet合并到同一个目标Sheet
- 关键参数
  - dir_path：包含多个Excel文件的目录路径
  - output_sheet_name：合并后的Sheet名称，默认'Sheet1'
  - output_excel_name：合并后的Excel文件名，默认'merge2sheet'
- 使用场景：跨文件汇总、统一数据源构建
- 调用方式与示例参考
  - Skills文档：[skills/excel/merge2sheet/SKILL.md:18-47](file://skills/excel/merge2sheet/SKILL.md#L18-L47)
  - 示例脚本：[examples/poexcel/合并2个Excel的内容到一个sheet中.py:24-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L24-L37)
- 底层实现要点
  - API层委托poexcel.merge2sheet完成合并

```mermaid
sequenceDiagram
participant Script as "示例脚本"
participant API as "office.api.excel.merge2sheet"
participant Poexcel as "poexcel.merge2sheet"
Script->>API : 传入 dir_path, output_sheet_name, output_excel_name
API->>Poexcel : 转发合并请求
Poexcel-->>API : 写入合并结果
API-->>Script : 返回 None
```

图表来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:24-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L24-L37)

章节来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [skills/excel/merge2sheet/SKILL.md:1-52](file://skills/excel/merge2sheet/SKILL.md#L1-L52)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:1-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L1-L37)

### find_excel_data（查询Excel数据）
- 功能概述：在指定目录下的Excel中搜索关键词，返回匹配的文件、行号与详情
- 关键参数
  - search_key：搜索关键词
  - target_dir：搜索目录路径
- 使用场景：审计定位、问题排查、数据核对
- 调用方式与示例参考
  - Skills文档：[skills/excel/find_excel_data/SKILL.md:18-45](file://skills/excel/find_excel_data/SKILL.md#L18-L45)
  - 示例脚本：[examples/poexcel/根据内容，查询Excel.py:1-11](file://examples/poexcel/根据内容，查询Excel.py#L1-L11)
- 底层实现要点
  - API层委托poexcel.find_excel_data完成检索

```mermaid
flowchart TD
Start(["进入 find_excel_data"]) --> ScanDir["遍历 target_dir 下 Excel 文件"]
ScanDir --> SearchKey["逐单元格匹配 search_key"]
SearchKey --> Collect["收集匹配结果(文件/行号/详情)"]
Collect --> Output["打印或返回结果"]
Output --> End(["返回 None"])
```

图表来源
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

章节来源
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)
- [skills/excel/find_excel_data/SKILL.md:1-54](file://skills/excel/find_excel_data/SKILL.md#L1-L54)
- [examples/poexcel/根据内容，查询Excel.py:1-11](file://examples/poexcel/根据内容，查询Excel.py#L1-L11)

### split_excel_by_column（按列值拆分）
- 功能概述：根据指定列的唯一值将Excel拆分为多个子文件
- 关键参数
  - filepath：待拆分的Excel文件路径
  - column：按哪一列拆分（列索引）
  - worksheet_name：可选，指定工作表名称；默认None表示第一个工作表
- 使用场景：按地区/部门/客户等维度拆分数据
- 调用方式与示例参考
  - Skills文档：[skills/excel/split_excel_by_column/SKILL.md:18-48](file://skills/excel/split_excel_by_column/SKILL.md#L18-L48)
  - 示例脚本：[examples/poexcel/根据指定的列，拆分excel.py:26-39](file://examples/poexcel/根据指定的列，拆分excel.py#L26-L39)
- 底层实现要点
  - API层优先从poexcel获取split_excel_by_column；若不可用则回退到本地实现SplitExcel.split_excel_by_column

```mermaid
flowchart TD
Start(["进入 split_excel_by_column"]) --> TryPoexcel["尝试从 poexcel 获取 split_excel_by_column"]
TryPoexcel --> |存在| UsePoexcel["使用 poexcel 实现"]
TryPoexcel --> |不存在| Fallback["导入本地 SplitExcel.split_excel_by_column"]
UsePoexcel --> Execute["执行拆分逻辑"]
Fallback --> Execute
Execute --> End(["返回 None"])
```

图表来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)

章节来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [skills/excel/split_excel_by_column/SKILL.md:1-53](file://skills/excel/split_excel_by_column/SKILL.md#L1-L53)
- [examples/poexcel/根据指定的列，拆分excel.py:1-40](file://examples/poexcel/根据指定的列，拆分excel.py#L1-L40)

### excel2word（Excel转Word表格文档）
- 功能概述：把Excel工作表转换为Word表格文档，每个工作表对应一个章节；工作表名称作为标题，数据变成带边框的表格，首行默认加粗作为表头
- 关键参数
  - excel_path：需要转换的Excel文件路径，支持.xlsx/.xlsm
  - output_path：输出位置，可以是目录或完整的.docx文件路径
  - sheet_names：要转换的工作表名称，默认None表示全部可见工作表
  - header：是否把第一行当作表头加粗，默认True
  - table_style：Word表格样式名称，默认'Table Grid'
- 使用场景：整理好的Excel数据需要放进Word报告、通知、说明材料里；转换后可继续在Word中编辑字体、补充说明文字
- 调用方式与示例参考
  - Skills文档：[skills/excel/excel2word/SKILL.md:24-62](file://skills/excel/excel2word/SKILL.md#L24-L62)
- 底层实现要点
  - API层通过延迟导入调用`office.lib.excel.excel2word.excel2word`
  - 隐藏工作表自动跳过；公式单元格取Excel上次保存时的计算结果；合并单元格只在左上角保留值

```mermaid
flowchart TD
Start(["进入 excel2word"]) --> ValidateFile["校验 Excel 文件是否存在与扩展名"]
ValidateFile --> LoadWorkbook["加载 openpyxl 工作簿"]
LoadWorkbook --> ChooseSheets["选择可见工作表或指定工作表"]
ChooseSheets --> BuildDoc["创建 Word 文档并添加章节标题"]
BuildDoc --> FillTable["读取数据并填充带边框表格"]
FillTable --> SaveDoc["保存 .docx 并返回结果字典"]
SaveDoc --> End(["返回 output_file / sheets / skipped_sheets / table_rows"])
```

图表来源
- [office/api/excel.py:359-378](file://office/api/excel.py#L359-L378)
- [office/lib/excel/excel2word.py:39-112](file://office/lib/excel/excel2word.py#L39-L112)

章节来源
- [office/api/excel.py:359-378](file://office/api/excel.py#L359-L378)
- [skills/excel/excel2word/SKILL.md:1-73](file://skills/excel/excel2word/SKILL.md#L1-L73)
- [office/lib/excel/excel2word.py:1-212](file://office/lib/excel/excel2word.py#L1-L212)

### excel_filter（多条件筛选）
- 功能概述：按一个或多个条件筛选Excel数据行，可把命中的行导出成新表，并返回命中行号与预览
- 关键参数
  - excel_path：需要筛选的Excel文件路径，支持.xlsx
  - conditions：筛选条件，可为单个条件dict或条件dict列表
  - sheet_name：工作表名称，默认None表示第一个工作表
  - match_all：为True时所有条件都要满足（AND），为False时满足任意一个条件即可（OR）
  - output_path：筛选结果输出路径，指定后写出只含命中行的.xlsx文件
  - preview_limit：返回值rows中最多预览多少条命中记录，默认10
- 使用场景：从一张明细表里挑出「金额大于1000的华东订单」「状态为已完成或已发货的客户」这类满足条件的记录
- 调用方式与示例参考
  - Skills文档：[skills/excel/excel_filter/SKILL.md:32-101](file://skills/excel/excel_filter/SKILL.md#L32-L101)
- 底层实现要点
  - API层通过延迟导入调用`office.lib.excel.excel_filter.excel_filter`
  - 比较运算符按「数值→日期→文本」优先级比较；文本类运算符区分大小写；between需配合两个值的列表

```mermaid
flowchart TD
Start(["进入 excel_filter"]) --> LoadSheet["读取工作表并规范化表头"]
LoadSheet --> ParseConditions["校验并规范化筛选条件"]
ParseConditions --> MatchRows["逐行判断是否满足条件"]
MatchRows --> Preview["生成前 preview_limit 条命中预览"]
Preview --> Export{"是否指定 output_path"}
Export --> |是| WriteFiltered["写出筛选结果到新 Excel"]
Export --> |否| ReturnResult["返回筛选结果字典"]
WriteFiltered --> ReturnResult
ReturnResult --> End(["返回 sheet/header/total/matched/matched_rows/rows/output_path"])
```

图表来源
- [office/api/excel.py:283-303](file://office/api/excel.py#L283-L303)
- [office/lib/excel/excel_filter.py:60-133](file://office/lib/excel/excel_filter.py#L60-L133)

章节来源
- [office/api/excel.py:283-303](file://office/api/excel.py#L283-L303)
- [skills/excel/excel_filter/SKILL.md:1-106](file://skills/excel/excel_filter/SKILL.md#L1-L106)
- [office/lib/excel/excel_filter.py:1-524](file://office/lib/excel/excel_filter.py#L1-L524)

### excel_find_replace（批量查找替换）
- 功能概述：在Excel单元格中批量查找并替换文本，并给出逐格替换明细
- 关键参数
  - excel_path：需要处理的Excel文件路径，支持.xlsx
  - find：要查找的内容，不能为空字符串
  - replace：替换成的内容，默认''表示删除
  - sheet_name：要处理的工作表名称，可以是一个名称或名称列表；默认None表示全部工作表
  - use_regex：为True时把find当作正则表达式处理
  - case_sensitive：为True时区分大小写
  - whole_cell：为True时只有整个单元格内容与find完全匹配才替换
  - include_formulas：为True时公式单元格也参与查找替换
  - output_path：替换结果输出路径，指定后写出新的.xlsx文件
- 使用场景：公司名、产品名、错别字统一替换；导入系统前把占位文字改成规范写法
- 调用方式与示例参考
  - Skills文档：[skills/excel/excel_find_replace/SKILL.md:26-92](file://skills/excel/excel_find_replace/SKILL.md#L26-L92)
- 底层实现要点
  - API层通过延迟导入调用`office.lib.excel.excel_find_replace.excel_find_replace`
  - 只处理文本类型的单元格；默认跳过公式单元格；普通文本且区分大小写时使用字符串原生方法提升效率

```mermaid
flowchart TD
Start(["进入 excel_find_replace"]) --> BuildPattern["编译查找模式(普通文本或正则)"]
BuildPattern --> ResolveSheets["确定扫描的工作表列表"]
ResolveSheets --> IterateCells["遍历单元格并判断是否文本"]
IterateCells --> ReplaceText["执行查找替换并记录明细"]
ReplaceText --> Export{"是否指定 output_path"}
Export --> |是| SaveWorkbook["保存结果到新 Excel"]
Export --> |否| ReturnDetails["返回替换明细"]
SaveWorkbook --> ReturnDetails
ReturnDetails --> End(["返回 file/sheets/find/replace/scanned_cells/replaced_cells/replacements/details/output_path"])
```

图表来源
- [office/api/excel.py:306-333](file://office/api/excel.py#L306-L333)
- [office/lib/excel/excel_find_replace.py:30-138](file://office/lib/excel/excel_find_replace.py#L30-L138)

章节来源
- [office/api/excel.py:306-333](file://office/api/excel.py#L306-L333)
- [skills/excel/excel_find_replace/SKILL.md:1-97](file://skills/excel/excel_find_replace/SKILL.md#L1-L97)
- [office/lib/excel/excel_find_replace.py:1-241](file://office/lib/excel/excel_find_replace.py#L1-L241)

### excel_sort（多列排序）
- 功能概述：按一个或多个列给Excel数据行排序，可把排序结果另存为新文件
- 关键参数
  - excel_path：需要排序的Excel文件路径，支持.xlsx
  - sort_columns：排序所依据的列名，可以是单个列名字符串或列名列表
  - ascending：排序方向，默认True表示升序；也可传与sort_columns等长的bool列表
  - sheet_name：工作表名称，默认None表示第一个工作表
  - output_path：排序结果输出路径，指定后写出按新顺序排列的.xlsx文件
  - preview_limit：返回值rows中最多预览多少条排序后的记录，默认10
- 使用场景：成绩表按总分从高到低排、台账先按部门再按入职日期排
- 调用方式与示例参考
  - Skills文档：[skills/excel/excel_sort/SKILL.md:29-85](file://skills/excel/excel_sort/SKILL.md#L29-L85)
- 底层实现要点
  - API层通过延迟导入调用`office.lib.excel.excel_sort.excel_sort`
  - 空单元格无论升序还是降序始终排在最后；多列排序保持稳定排序；数值按大小、日期按时间、文本按不区分大小写的字典序排序

```mermaid
flowchart TD
Start(["进入 excel_sort"]) --> LoadSheet["读取工作表并规范化表头"]
LoadSheet --> NormalizeColumns["校验排序列名并去重"]
NormalizeColumns --> NormalizeDirections["规范化 ascending 为 bool 列表"]
NormalizeDirections --> SortIndices["按优先级从低到高做稳定排序"]
SortIndices --> Preview["生成前 preview_limit 条排序预览"]
Preview --> Export{"是否指定 output_path"}
Export --> |是| WriteSorted["写出排序结果到新 Excel"]
Export --> |否| ReturnResult["返回排序结果字典"]
WriteSorted --> ReturnResult
ReturnResult --> End(["返回 sheet/header/sort_columns/ascending/total/rows/output_path"])
```

图表来源
- [office/api/excel.py:336-356](file://office/api/excel.py#L336-L356)
- [office/lib/excel/excel_sort.py:36-111](file://office/lib/excel/excel_sort.py#L36-L111)

章节来源
- [office/api/excel.py:336-356](file://office/api/excel.py#L336-L356)
- [skills/excel/excel_sort/SKILL.md:1-90](file://skills/excel/excel_sort/SKILL.md#L1-L90)
- [office/lib/excel/excel_sort.py:1-324](file://office/lib/excel/excel_sort.py#L1-L324)

## 依赖关系分析
- 外部依赖
  - poexcel：第三方Excel处理库，承担大部分具体实现
  - openpyxl：用于读写Excel文件，被新增的整理工具直接使用
  - python-docx：被excel2word用于生成Word文档
- 内部回退机制
  - split_excel_by_column：当poexcel未提供对应函数时，回退到本地SplitExcel模块
  - 新增整理工具：API层在函数体内延迟导入`office.lib.excel`下的具体实现，避免模块加载时强制依赖openpyxl或python-docx
- 耦合与内聚
  - API层仅做参数转发与简单校验，保持高内聚低耦合
  - Skills层与Examples层与API层解耦，便于复用与扩展
  - `skills/excel/__init__.py`统一导出所有Excel相关Skills，包括新增的excel2word、excel_filter、excel_find_replace、excel_sort

```mermaid
graph LR
API["office/api/excel.py"] --> Poexcel["第三方库 poexcel"]
API --> LocalSplit["本地实现 SplitExcel.split_excel_by_column"]
API --> Lib2word["office.lib.excel.excel2word"]
API --> LibFilter["office.lib.excel.excel_filter"]
API --> LibFindReplace["office.lib.excel.excel_find_replace"]
API --> LibSort["office.lib.excel.excel_sort"]
Skills["skills/excel/* SKILL.md"] --> API
Examples["examples/poexcel/*.py"] --> API
```

图表来源
- [office/api/excel.py:134-378](file://office/api/excel.py#L134-L378)
- [skills/excel/__init__.py:1-38](file://skills/excel/__init__.py#L1-L38)

章节来源
- [office/api/excel.py:134-378](file://office/api/excel.py#L134-L378)
- [skills/excel/__init__.py:1-38](file://skills/excel/__init__.py#L1-L38)

## 性能与优化建议
- I/O与内存
  - 大文件合并/拆分时，建议使用流式读写或分块处理，减少一次性加载内存占用
  - 对于大量小文件合并，考虑先聚合再落盘，降低频繁I/O开销
  - excel_filter、excel_sort、excel_find_replace在大数据集上应结合索引或预过滤条件缩小范围
- 计算复杂度
  - find_excel_data涉及全表扫描，建议在大数据集上结合索引或预过滤条件缩小范围
  - split_excel_by_column按列分组，可使用哈希映射提升分组效率
  - excel_sort采用稳定排序，空值始终排最后，适合多列优先级排序
- 并发与并行
  - 多文件操作（如merge2excel、merge2sheet）可在IO密集型任务中使用线程池或进程池并行处理
- 资源管理
  - 确保文件句柄及时关闭，避免资源泄漏
  - 合理设置临时目录与清理策略，防止磁盘空间耗尽
  - 新增整理工具在API层延迟导入，避免不必要的模块加载开销

## 故障排查指南
- 常见问题
  - 路径错误：确认dir_path、output_file、worksheet_name、output_path等路径与名称正确
  - 权限不足：确保对目标目录有读写权限
  - 依赖缺失：poexcel未安装或版本不兼容导致功能不可用；excel2word需要python-docx，excel_filter/excel_find_replace/excel_sort需要openpyxl
  - 格式不支持：excel2word仅支持.xlsx/.xlsm，老格式.xls需先用Excel另存为.xlsx
- 诊断步骤
  - 检查API层是否成功转发到poexcel或本地实现
  - 验证输入参数类型与取值范围是否符合文档约定
  - 查看日志输出，定位失败阶段（读取、解析、写入）
- 回退机制
  - split_excel_by_column在未找到poexcel实现时会回退到本地SplitExcel，若仍失败需检查本地实现可用性
  - 新增整理工具在函数体内延迟导入，若导入失败需检查`office.lib.excel`对应模块是否存在

章节来源
- [office/api/excel.py:134-378](file://office/api/excel.py#L134-L378)

## 结论
Python-Office的Excel处理模块通过清晰的API层与Skills层组织，提供了稳定易用的Excel处理能力。本次更新统一迁入并新增四个Excel整理工具：excel2word、excel_filter、excel_find_replace、excel_sort，它们位于`office/lib/excel/`正式模块，并通过API层延迟导入对外暴露，同时补齐了Skills层说明与统一导出。借助第三方库poexcel与本地回退机制，既保证了功能完备性，也提升了鲁棒性。在实际使用中，建议结合示例脚本快速上手，并根据数据规模选择合适的性能优化策略。

## 附录：示例与参考路径
- fake2excel
  - 示例脚本：[examples/poexcel/批量模拟数据.py:25-27](file://examples/poexcel/批量模拟数据.py#L25-L27)
  - Skills文档：[skills/excel/fake2excel/SKILL.md:18-53](file://skills/excel/fake2excel/SKILL.md#L18-L53)
- merge2excel
  - 示例脚本：[examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py:20-33](file://examples/poexcel/合并多个Excel到一个Excel的不同sheet中.py#L20-L33)
  - Skills文档：[skills/excel/merge2excel/SKILL.md:18-45](file://skills/excel/merge2excel/SKILL.md#L18-L45)
- sheet2excel
  - 示例脚本：[examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py:1-24](file://examples/poexcel/同一个excel里的不同sheet，拆分为不同的excel文件.py#L1-L24)
  - Skills文档：[skills/excel/sheet2excel/SKILL.md:18-45](file://skills/excel/sheet2excel/SKILL.md#L18-L45)
- merge2sheet
  - 示例脚本：[examples/poexcel/合并2个Excel的内容到一个sheet中.py:24-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L24-L37)
  - Skills文档：[skills/excel/merge2sheet/SKILL.md:18-47](file://skills/excel/merge2sheet/SKILL.md#L18-L47)
- find_excel_data
  - 示例脚本：[examples/poexcel/根据内容，查询Excel.py:1-11](file://examples/poexcel/根据内容，查询Excel.py#L1-L11)
  - Skills文档：[skills/excel/find_excel_data/SKILL.md:18-45](file://skills/excel/find_excel_data/SKILL.md#L18-L45)
- split_excel_by_column
  - 示例脚本：[examples/poexcel/根据指定的列，拆分excel.py:26-39](file://examples/poexcel/根据指定的列，拆分excel.py#L26-L39)
  - Skills文档：[skills/excel/split_excel_by_column/SKILL.md:18-48](file://skills/excel/split_excel_by_column/SKILL.md#L18-L48)
- excel2word
  - Skills文档：[skills/excel/excel2word/SKILL.md:24-62](file://skills/excel/excel2word/SKILL.md#L24-L62)
  - 原始函数：[office/lib/excel/excel2word.py:39-112](file://office/lib/excel/excel2word.py#L39-L112)
- excel_filter
  - Skills文档：[skills/excel/excel_filter/SKILL.md:32-101](file://skills/excel/excel_filter/SKILL.md#L32-L101)
  - 原始函数：[office/lib/excel/excel_filter.py:60-133](file://office/lib/excel/excel_filter.py#L60-L133)
- excel_find_replace
  - Skills文档：[skills/excel/excel_find_replace/SKILL.md:26-92](file://skills/excel/excel_find_replace/SKILL.md#L26-L92)
  - 原始函数：[office/lib/excel/excel_find_replace.py:30-138](file://office/lib/excel/excel_find_replace.py#L30-L138)
- excel_sort
  - Skills文档：[skills/excel/excel_sort/SKILL.md:29-85](file://skills/excel/excel_sort/SKILL.md#L29-L85)
  - 原始函数：[office/lib/excel/excel_sort.py:36-111](file://office/lib/excel/excel_sort.py#L36-L111)