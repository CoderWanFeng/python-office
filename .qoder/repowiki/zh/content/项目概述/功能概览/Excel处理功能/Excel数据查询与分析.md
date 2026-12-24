# Excel数据查询与分析

<cite>
**本文引用的文件**   
- [office/api/excel.py](file://office/api/excel.py)
- [skills/excel/find_excel_data/__init__.py](file://skills/excel/find_excel_data/__init__.py)
- [skills/excel/excel_column_stats/__init__.py](file://skills/excel/excel_column_stats/__init__.py)
- [office/lib/excel/excel_column_stats.py](file://office/lib/excel/excel_column_stats.py)
- [skills/excel/excel_diff/__init__.py](file://skills/excel/excel_diff/__init__.py)
- [office/lib/excel/excel_diff.py](file://office/lib/excel/excel_diff.py)
- [skills/excel/excel_dedupe/__init__.py](file://skills/excel/excel_dedupe/__init__.py)
- [office/lib/excel/excel_dedupe.py](file://office/lib/excel/excel_dedupe.py)
- [tests/test_code/test_excel_toolkit.py](file://tests/test_code/test_excel_toolkit.py)
</cite>

## 更新摘要
本次更新聚焦于 `excel_column_stats` 的日期与时间类型处理改进：
- 混合 `datetime.date`、`datetime.datetime`、`datetime.time` 列不再抛出 `TypeError`。
- 纯时间列被统一归一化为 `date` 类型，并返回 ISO 格式的时间范围。
- 裸日期通过 `_date_sort_key()` 转换为可比较的排序键。
- 日期与时间混排时，`_date_range()` 返回 `{'min': None, 'max': None}`，避免直接比较失败。

这些变更提升了 `excel_column_stats` 在真实业务数据中的健壮性，尤其适用于考勤、日志、流水等包含多种时间粒度的场景。

## 目录
1. [引言](#引言)
2. [项目结构定位](#项目结构定位)
3. [核心功能总览](#核心功能总览)
4. [架构与调用关系](#架构与调用关系)
5. [详细功能分析](#详细功能分析)
6. [依赖与耦合分析](#依赖与耦合分析)
7. [性能与优化建议](#性能与优化建议)
8. [常见问题与排错](#常见问题与排错)
9. [结论](#结论)

## 引言
本文面向数据分析、报表生成和日常办公自动化场景，系统梳理 python-office 中 Excel 数据的查询与分析能力。重点覆盖以下四个功能：
- find_excel_data：根据关键词在 Excel 文件中搜索内容，并返回匹配的文件、行号与详情。
- excel_column_stats：对 Excel 的列做统计画像，包括填充率、类型推断、数值分布、日期范围、高频值等。
- excel_diff：比较两份 Excel 的差异，支持按位置比对或按主键比对，并可导出差异报告。
- excel_dedupe：按指定列或整行去重，输出重复明细，并可选择写出保留后的结果文件。

这些能力既可以通过 `skills.excel` 子模块直接导入，也可以通过 `office.api.excel` 统一入口使用。

## 项目结构定位
Excel 相关功能的代码分布在两个层面：
- 对外 API 层：`office/api/excel.py` 暴露统一的函数接口，例如 `find_excel_data`。
- Skill 封装层：`skills/excel/*` 下的每个子目录对应一个可独立调用的 Skill，内部再转发到具体实现。
- 实现层：`excel_column_stats`、`excel_diff`、`excel_dedupe` 已合并进正式模块，位于 `office/lib/excel/`，随 `python-office` 包发布。

```mermaid
graph TB
User["用户脚本"] --> SkillsFind["skills/excel/find_excel_data<br/>__init__.py"]
User --> SkillsStats["skills/excel/excel_column_stats<br/>__init__.py"]
User --> SkillsDiff["skills/excel/excel_diff<br/>__init__.py"]
User --> SkillsDedupe["skills/excel/excel_dedupe<br/>__init__.py"]
SkillsFind --> ApiExcel["office/api/excel.py<br/>find_excel_data"]
SkillsStats --> ImplStats["office/lib/excel/excel_column_stats.py<br/>excel_column_stats"]
SkillsDiff --> ImplDiff["office/lib/excel/excel_diff.py<br/>excel_diff"]
SkillsDedupe --> ImplDedupe["office/lib/excel/excel_dedupe.py<br/>excel_dedupe"]
ImplStats --> OpenPyXL["openpyxl"]
ImplDiff --> OpenPyXL
ImplDedupe --> OpenPyXL
```

**图表来源**
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/excel_column_stats/__init__.py:1-30](file://skills/excel/excel_column_stats/__init__.py#L1-L30)
- [skills/excel/excel_diff/__init__.py:1-30](file://skills/excel/excel_diff/__init__.py#L1-L30)
- [skills/excel/excel_dedupe/__init__.py:1-30](file://skills/excel/excel_dedupe/__init__.py#L1-L30)
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)
- [office/lib/excel/excel_column_stats.py:29-106](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_diff.py:27-162](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_dedupe.py:23-121](file://office/lib/excel/excel_dedupe.py)

**章节来源**
- [office/api/excel.py:1-34](file://office/api/excel.py#L1-L34)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/excel_column_stats/__init__.py:1-30](file://skills/excel/excel_column_stats/__init__.py#L1-L30)
- [skills/excel/excel_diff/__init__.py:1-30](file://skills/excel/excel_diff/__init__.py#L1-L30)
- [skills/excel/excel_dedupe/__init__.py:1-30](file://skills/excel/excel_dedupe/__init__.py#L1-L30)

## 核心功能总览
| 功能 | 主要用途 | 关键参数 | 典型返回值 | 适用场景 |
|---|---|---|---|---|
| find_excel_data | 在目录中的 Excel 文件里搜索关键词 | search_key、target_dir | 无返回值，通常打印或回调处理结果 | 快速定位某个业务词出现在哪些表、哪一行 |
| excel_column_stats | 对单张工作表的列做统计画像 | excel_path、sheet_name、top_n | dict，包含 sheet、row_count、column_count、fill_rate、columns | 数据质量初筛、字段类型检查、缺失值分析 |
| excel_diff | 比较两份 Excel 的差异 | before_path、after_path、sheet_name、key_column、ignore_case、output_path | dict，包含 mode、header、summary、changes、added_rows、removed_rows | 版本对比、审计变更、回归检查 |
| excel_dedupe | 按列或整行去重 | excel_path、key_columns、sheet_name、keep、case_sensitive、output_path | dict，包含 sheet、total、unique、duplicate_count、duplicates | 合并后清洗、导入前校验、重复记录排查 |

**章节来源**
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)
- [office/lib/excel/excel_column_stats.py:29-106](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_diff.py:27-162](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_dedupe.py:23-121](file://office/lib/excel/excel_dedupe.py)

## 架构与调用关系
### find_excel_data 调用链
find_excel_data 是对外统一入口，Skill 层只是简单转发到 `office.api.excel.find_excel_data`，最终由底层 poexcel 实现完成目录扫描、单元格遍历与结果输出。

```mermaid
sequenceDiagram
participant Script as "用户脚本"
participant Skill as "skills/excel/find_excel_data"
participant Api as "office/api/excel.py"
participant Poexcel as "poexcel 底层实现"
Script->>Skill : 调用 find_excel_data(search_key, target_dir)
Skill->>Api : 转发 find_excel_data
Api->>Poexcel : 执行目录扫描与内容匹配
Poexcel-->>Api : 返回匹配结果
Api-->>Script : 输出文件或打印结果
```

**图表来源**
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

**章节来源**
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

### excel_column_stats 调用链
excel_column_stats 由 Skill 层从 `office.lib.excel.excel_column_stats` 直接导入实现并调用，实现随 `python-office` 包发布。当前实现已增强对混合日期、时间和 datetime 类型的兼容处理，不再因类型不一致抛出异常。

```mermaid
flowchart TD
Start(["调用 excel_column_stats"]) --> CallImpl["调用 excel_column_stats(excel_path, sheet_name, top_n)"]
CallImpl --> LoadSheet["读取工作表：表头 + 数据行"]
LoadSheet --> InferType["逐列推断类型：number / text / date / mixed / empty"]
InferType --> Stats["计算填充率、唯一值、数值统计、日期范围、Top N"]
Stats --> ReturnDict["返回结构化统计字典"]
```

**图表来源**
- [skills/excel/excel_column_stats/__init__.py:9-26](file://skills/excel/excel_column_stats/__init__.py#L9-L26)
- [office/lib/excel/excel_column_stats.py:29-106](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:109-143](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:191-216](file://office/lib/excel/excel_column_stats.py)

**章节来源**
- [skills/excel/excel_column_stats/__init__.py:1-30](file://skills/excel/excel_column_stats/__init__.py#L1-L30)
- [office/lib/excel/excel_column_stats.py:29-106](file://office/lib/excel/excel_column_stats.py)

### excel_diff 调用链
excel_diff 支持两种模式：
- 按位置比对：适合行顺序固定的表格，逐单元格比较。
- 按主键比对：适合行顺序会变但存在唯一编号的表格，先按 key_column 配对行，再比较字段。

```mermaid
sequenceDiagram
participant Script as "用户脚本"
participant Skill as "skills/excel/excel_diff"
participant Impl as "office/lib/excel/excel_diff.py"
participant WB as "openpyxl"
Script->>Skill : 调用 excel_diff(before_path, after_path, ...)
Skill->>Impl : 转发 excel_diff
Impl->>WB : 读取 before 与 after 的工作表
Impl->>Impl : 判断 mode = position 或 key
alt 按位置比对
Impl->>Impl : 逐行逐列比较单元格
else 按主键比对
Impl->>Impl : 建立主键索引，检测空值和重复主键
Impl->>Impl : 按主键配对后比较字段
end
Impl->>Impl : 汇总 changes、added_rows、removed_rows、header 差异
Impl->>Script : 返回差异字典，可选写入差异报告
```

**图表来源**
- [skills/excel/excel_diff/__init__.py:9-26](file://skills/excel/excel_diff/__init__.py#L9-L26)
- [office/lib/excel/excel_diff.py:27-162](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:178-212](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:268-302](file://office/lib/excel/excel_diff.py)

**章节来源**
- [skills/excel/excel_diff/__init__.py:1-30](file://skills/excel/excel_diff/__init__.py#L1-L30)
- [office/lib/excel/excel_diff.py:27-162](file://office/lib/excel/excel_diff.py)

### excel_dedupe 调用链
excel_dedupe 支持按指定列或整行去重，并可选择保留第一次出现或最后一次出现的行。它同时返回重复明细，并可写出只含保留行的新 Excel。

```mermaid
flowchart TD
Start(["调用 excel_dedupe"]) --> Validate["校验文件、keep 取值、sheet、key_columns"]
Validate --> Load["读取工作表：表头 + 数据行"]
Load --> KeyBuild["构建去重键：整行或指定列"]
KeyBuild --> Normalize["标准化键：空值归一、大小写控制"]
Normalize --> Group["分组：相同键的行聚合"]
Group --> Keep["根据 keep 选择保留行：first 或 last"]
Keep --> Duplicates["收集被剔除的重复行"]
Duplicates --> Result["组装结果：total、unique、duplicate_count、duplicates"]
Result --> Write{"是否指定 output_path？"}
Write --> |是| Export["写出保留行到新 Excel"]
Write --> |否| Return["返回结果字典"]
Export --> Return
```

**图表来源**
- [skills/excel/excel_dedupe/__init__.py:9-26](file://skills/excel/excel_dedupe/__init__.py#L9-L26)
- [office/lib/excel/excel_dedupe.py:23-121](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:180-199](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:214-240](file://office/lib/excel/excel_dedupe.py)

**章节来源**
- [skills/excel/excel_dedupe/__init__.py:1-30](file://skills/excel/excel_dedupe/__init__.py#L1-L30)
- [office/lib/excel/excel_dedupe.py:23-121](file://office/lib/excel/excel_dedupe.py)

## 详细功能分析

### find_excel_data：根据内容查询 Excel 数据
find_excel_data 的核心目标是“按关键词找内容”，适用于快速定位业务词出现在哪些 Excel 文件、哪个工作表、第几行以及具体内容。

- 输入参数
  - search_key：要搜索的关键词。
  - target_dir：需要搜索的目录路径。
- 行为特征
  - 遍历目标目录中的 Excel 文件。
  - 在工作表中查找包含关键词的单元格。
  - 返回或输出匹配结果，便于后续筛选、导出或告警。
- 结果处理建议
  - 如果用于自动化流程，可将匹配结果写入日志、数据库或新的汇总 Excel。
  - 如果用于人工审核，可在结果中标注文件名、工作表名、行号、列名和匹配片段。

```mermaid
flowchart TD
A["接收 search_key 与 target_dir"] --> B["扫描目录中的 Excel 文件"]
B --> C["打开工作表并遍历单元格"]
C --> D{"单元格包含关键词？"}
D --> |是| E["记录文件、工作表、行号、列名、内容"]
D --> |否| F["继续下一个单元格"]
E --> G["汇总匹配结果"]
F --> G
G --> H["输出或返回结果"]
```

**图表来源**
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

**章节来源**
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)

### excel_column_stats：列数据统计
excel_column_stats 的目标不是“找某条数据”，而是“给整张表做一次体检”。它会为每一列输出填充情况、类型、唯一值数量，并对数值列、日期列、文本列分别给出更细粒度的统计。

- 输入参数
  - excel_path：Excel 文件路径。
  - sheet_name：工作表名称，默认第一个工作表。
  - top_n：文本列返回出现次数最多的前 N 个值，设为 0 表示不返回。
- 返回结构
  - sheet：工作表名称。
  - row_count：数据行数。
  - column_count：列数。
  - fill_rate：整体填充率。
  - columns：每列的统计信息，包括 name、index、filled、empty、empty_ratio、unique、type，以及 number/date/top 等扩展字段。
- 算法要点
  - 使用 openpyxl 以只读模式加载工作表，避免修改原文件。
  - 去除末尾空行，避免空行干扰统计。
  - 类型推断基于 Python 类型：数值、日期、布尔、字符串、混合类型。
  - 数值列计算 min、max、mean、median、stdev。
  - 日期列计算最早和最晚日期，并以 ISO 格式输出。
  - 文本列统计 Top N 高频值。

**更新说明**  
当前实现已增强对混合日期与时间类型的兼容性：
- 纯 `datetime.time` 列会被归一化为 `date` 类型，并通过 `isoformat()` 输出时间范围。
- 裸 `datetime.date` 通过 `_date_sort_key()` 转换为 `datetime.datetime`，从而与 `datetime.datetime` 一起参与最小值与最大值比较。
- 当同一列同时包含 `datetime.date`、`datetime.datetime` 和 `datetime.time` 时，`_infer_type()` 会将其标记为 `mixed`；若仅包含 `datetime.date` 与 `datetime.datetime`，则仍视为 `date` 类型并返回有效范围。
- 当同一列同时包含 `datetime.date` 或 `datetime.datetime` 与 `datetime.time` 时，`_date_range()` 返回 `{'min': None, 'max': None}`，避免直接比较不同粒度时间对象导致 `TypeError`。

```mermaid
classDiagram
class ExcelColumnStats {
+excel_column_stats(excel_path, sheet_name, top_n) dict
-_load_sheet(path, sheet_name) tuple
-_infer_type(values) str
-_numeric_stats(values) dict
-_date_range(values) dict
-_top_values(values, top_n) list
}
class ColumnStat {
+name string
+index int
+filled int
+empty int
+empty_ratio float
+unique int
+type string
+numeric dict
+date_range dict
+top list
}
ExcelColumnStats --> ColumnStat : "生成多列统计"
```

**图表来源**
- [office/lib/excel/excel_column_stats.py:29-106](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:191-216](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:219-237](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:240-255](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:258-273](file://office/lib/excel/excel_column_stats.py)

**章节来源**
- [office/lib/excel/excel_column_stats.py:29-106](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:109-143](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:191-216](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:219-273](file://office/lib/excel/excel_column_stats.py)

### excel_diff：Excel 文件差异比较
excel_diff 的核心价值是把“肉眼对比”变成“结构化差异报告”。它支持：
- 按位置比对：适合固定结构的报表。
- 按主键比对：适合订单、工号、学号等业务主键场景。
- 忽略大小写：文本比较时可忽略大小写。
- 导出差异表：自动写入“差异”和“汇总”两个工作表。

- 输入参数
  - before_path：变更前 Excel。
  - after_path：变更后 Excel。
  - sheet_name：要比对工作表。
  - key_column：主键列名，指定后启用按主键比对。
  - ignore_case：文本比较是否忽略大小写。
  - output_path：差异报告输出路径。
- 返回结构
  - mode：position 或 key。
  - sheet：实际比对工作表。
  - header：新增列与删除列。
  - summary：变更单元格数、新增行数、删除行数、是否完全一致。
  - changes：单元格级变更列表。
  - added_rows：新增行列表。
  - removed_rows：删除行列表。
  - output_path：导出的差异表路径。

```mermaid
flowchart TD
A["读取 before 与 after 工作表"] --> B{"是否指定 key_column？"}
B --> |否| Position["按位置逐单元格比较"]
B --> |是| KeyMode["按主键建立索引并配对行"]
Position --> CompareCells["比较每个单元格"]
KeyMode --> CheckKey["检查主键空值与重复"]
CheckKey --> CompareFields["比较同一主键下的字段"]
CompareCells --> Aggregate["汇总 changes、added_rows、removed_rows"]
CompareFields --> Aggregate
Aggregate --> Report["可选写入差异报告"]
Report --> Return["返回差异字典"]
```

**图表来源**
- [office/lib/excel/excel_diff.py:27-162](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:178-212](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:268-302](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:305-348](file://office/lib/excel/excel_diff.py)

**章节来源**
- [office/lib/excel/excel_diff.py:27-162](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:178-212](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:268-302](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:305-348](file://office/lib/excel/excel_diff.py)

### excel_dedupe：Excel 去重
excel_dedupe 不仅告诉你去重后剩多少行，还会告诉你“哪些行是重复的”“它们和哪一行重复了”。这在实际数据清洗中非常关键。

- 输入参数
  - excel_path：待去重的 Excel。
  - key_columns：去重依据列，可以是单个列名或列名列表；None 表示整行去重。
  - sheet_name：工作表名称。
  - keep：重复时保留 first 或 last。
  - case_sensitive：文本是否区分大小写。
  - output_path：写出保留后的结果文件。
- 返回结构
  - sheet：工作表名称。
  - key_columns：实际使用的去重列。
  - total：原始数据行数。
  - unique：去重后保留行数。
  - duplicate_count：被剔除的重复行数。
  - duplicates：重复明细，包含重复行号、保留行号、去重键。
  - output_path：导出的去重结果路径。

```mermaid
flowchart TD
A["校验文件、keep、sheet、key_columns"] --> B["读取工作表"]
B --> C["构建去重键：整行或指定列"]
C --> D["标准化键：空值归一、大小写控制"]
D --> E["分组：相同键的行聚合"]
E --> F{"keep 是 first 还是 last？"}
F --> |first| KeepFirst["保留每组第一行"]
F --> |last| KeepLast["保留每组最后一行"]
KeepFirst --> CollectDup["收集被剔除的重复行"]
KeepLast --> CollectDup
CollectDup --> G["排序保留行与重复行"]
G --> H["组装结果字典"]
H --> I{"是否指定 output_path？"}
I --> |是| J["写出保留行到新 Excel"]
I --> |否| K["直接返回结果"]
J --> K
```

**图表来源**
- [office/lib/excel/excel_dedupe.py:23-121](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:180-199](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:214-240](file://office/lib/excel/excel_dedupe.py)

**章节来源**
- [office/lib/excel/excel_dedupe.py:23-121](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:180-199](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:214-240](file://office/lib/excel/excel_dedupe.py)

## 依赖与耦合分析
- 外部依赖
  - openpyxl：三个实现都依赖 openpyxl 进行 Excel 读写。
  - poexcel：`office.api.excel.find_excel_data` 依赖 poexcel 完成底层 Excel 操作。
- 模块耦合
  - skills 层与实现层解耦：skills 层只做导入转发，具体逻辑集中在 `office/lib/excel/` 实现中。
  - office.api.excel 作为统一入口，屏蔽底层 poexcel 的具体实现细节。
- 潜在风险
  - 实现位于 `office/lib/excel/`，会随 `python-office` 包一起发布，不存在源码目录缺失问题。
  - openpyxl 的大文件读取性能受工作表大小、公式、样式影响，建议在大数据量场景优先使用只读模式。

```mermaid
graph LR
Skills["skills/excel/*"] --> Impl["office/lib/excel/*"]
Impl --> OpenPyXL["openpyxl"]
Api["office/api/excel.py"] --> Poexcel["poexcel"]
```

**图表来源**
- [skills/excel/excel_column_stats/__init__.py:9-26](file://skills/excel/excel_column_stats/__init__.py#L9-L26)
- [skills/excel/excel_diff/__init__.py:9-26](file://skills/excel/excel_diff/__init__.py#L9-L26)
- [skills/excel/excel_dedupe/__init__.py:9-26](file://skills/excel/excel_dedupe/__init__.py#L9-L26)
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

**章节来源**
- [skills/excel/excel_column_stats/__init__.py:1-30](file://skills/excel/excel_column_stats/__init__.py#L1-L30)
- [skills/excel/excel_diff/__init__.py:1-30](file://skills/excel/excel_diff/__init__.py#L1-L30)
- [skills/excel/excel_dedupe/__init__.py:1-30](file://skills/excel/excel_dedupe/__init__.py#L1-L30)
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

## 性能与优化建议
- 大文件读取
  - 三个实现均使用 openpyxl 的只读模式，减少内存占用。
  - 对于超大 Excel，建议先拆分工作表或只处理必要列。
- 去重性能
  - excel_dedupe 使用哈希键分组，时间复杂度接近 O(n)，适合百万级行数据。
  - 若 key_columns 较多，建议先做数据清洗，减少无效列参与去重。
- 差异比较性能
  - 按位置比对的时间复杂度与行列数成正比，适合结构稳定、规模可控的报表。
  - 按主键比对需要先建索引，适合行顺序变化但主键稳定的场景。
- 统计性能
  - excel_column_stats 会遍历所有非空值并计算统计指标，建议关闭不必要的 top_n 以减少额外开销。
  - 日期与时间混排时，`_date_range()` 会提前返回 `{'min': None, 'max': None}`，避免无意义的排序与比较开销。
- 输出优化
  - excel_diff 和 excel_dedupe 支持导出 Excel，但导出本身会增加 IO 成本。建议在批量任务中合并多次导出。

[本节为通用性能建议，不直接分析具体文件]

## 常见问题与排错
- 缺少 openpyxl 依赖
  - 现象：import skills.excel.excel_column_stats 时报 ModuleNotFoundError: openpyxl。
  - 原因：未安装可选依赖 openpyxl。
  - 解决：执行 pip install openpyxl。
- 工作表不存在
  - 现象：传入 sheet_name 后报 ValueError。
  - 原因：工作表名称错误或为空。
  - 解决：确认 workbook.sheetnames，使用正确的工作表名称。
- 表格为空
  - 现象：报 ValueError，提示至少需要一行表头。
  - 原因：Excel 中没有有效数据行。
  - 解决：检查 Excel 是否包含表头和数据。
- 主键异常
  - 现象：excel_diff 报主键为空或重复。
  - 原因：key_column 对应的单元格为空，或存在重复主键。
  - 解决：清理主键列的空值，确保主键唯一。
- 输出目录不可写
  - 现象：excel_diff 或 excel_dedupe 导出时报 OSError。
  - 原因：output_path 所在目录不存在或无写入权限。
  - 解决：创建目录并赋予写入权限，或使用绝对路径。
- 日期与时间混排导致无法比较
  - 现象：日期列同时包含 `datetime.date`、`datetime.datetime` 与 `datetime.time` 时，`date_range` 返回 `{'min': None, 'max': None}`。
  - 原因：不同粒度的时间对象无法直接比较。
  - 解决：将时间列拆分为日期列与时间列，或在应用层过滤后再调用 `excel_column_stats`。
- 纯时间列被识别为日期
  - 现象：纯 `datetime.time` 列的 `type` 为 `date`，`date_range` 返回 ISO 时间字符串。
  - 原因：实现将纯时间列归一化为日期类型，以便统一走日期分支。
  - 解决：若业务上需要严格区分时间与日期，请在调用方自行转换或拆分列。

**章节来源**
- [skills/excel/excel_column_stats/__init__.py:9-26](file://skills/excel/excel_column_stats/__init__.py#L9-L26)
- [office/lib/excel/excel_column_stats.py:57-64](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:191-216](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_column_stats.py:243-271](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_diff.py:65-71](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:104-110](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:284-302](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_diff.py:318-320](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_dedupe.py:60-67](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_dedupe.py:229-231](file://office/lib/excel/excel_dedupe.py)
- [tests/test_code/test_excel_toolkit.py:344-377](file://tests/test_code/test_excel_toolkit.py#L344-L377)

## 结论
python-office 的 Excel 查询与分析能力覆盖了从“内容检索”到“列级统计”再到“差异比对”和“去重清洗”的完整链路：
- find_excel_data 适合快速定位业务关键词。
- excel_column_stats 适合数据质量初筛和字段画像。
- excel_diff 适合版本对比、审计变更和回归检查。
- excel_dedupe 适合合并后清洗、导入前校验和重复记录排查。

在当前实现中，`excel_column_stats` 对混合日期、时间和 datetime 类型提供了更稳健的处理方式：纯时间列被归一化为日期类型，裸日期通过排序键参与比较，而日期与时间混排时返回空范围，避免抛出异常。这使得该函数更适合直接应用于真实业务数据，尤其是考勤、日志、流水等包含多种时间粒度的场景。

在实际项目中，建议将这四个功能组合使用：先用 find_excel_data 定位问题文件，再用 excel_column_stats 评估数据质量，用 excel_dedupe 清洗重复数据，最后用 excel_diff 验证变更结果。这样既能提升效率，又能保证数据处理的透明性和可追溯性。

[本节为总结性内容，不直接分析具体文件]