# Excel处理API

<cite>
**本文引用的文件**   
- [office/api/excel.py](file://office/api/excel.py)
- [skills/excel/fake2excel/__init__.py](file://skills/excel/fake2excel/__init__.py)
- [skills/excel/merge2excel/__init__.py](file://skills/excel/merge2excel/__init__.py)
- [skills/excel/sheet2excel/__init__.py](file://skills/excel/sheet2excel/__init__.py)
- [skills/excel/merge2sheet/__init__.py](file://skills/excel/merge2sheet/__init__.py)
- [skills/excel/find_excel_data/__init__.py](file://skills/excel/find_excel_data/__init__.py)
- [skills/excel/split_excel_by_column/__init__.py](file://skills/excel/split_excel_by_column/__init__.py)
- [office/lib/excel/SplitExcel.py](file://office/lib/excel/SplitExcel.py)
- [office/lib/excel/excel2csv.py](file://office/lib/excel/excel2csv.py)
- [office/lib/excel/excel2json.py](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel_column_stats.py](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_dedupe.py](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_diff.py](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_filter.py](file://office/lib/excel/excel_filter.py)
- [office/lib/excel/excel_find_replace.py](file://office/lib/excel/excel_find_replace.py)
- [office/lib/excel/excel_sort.py](file://office/lib/excel/excel_sort.py)
- [office/lib/excel/excel2word.py](file://office/lib/excel/excel2word.py)
- [tests/test_code/test_merged_contributions_api.py](file://tests/test_code/test_merged_contributions_api.py)
- [examples/poexcel/批量模拟数据.py](file://examples/poexcel/批量模拟数据.py)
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
7. [性能与优化建议](#性能与优化建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：API参考速查表](#附录api参考速查表)

## 简介
本文件面向需要批量处理 Excel 的用户与开发者，系统化梳理 python-office 提供的 Excel 相关 API，包括生成测试数据、合并/拆分工作簿与工作表、按列拆分、内容检索以及导出 PDF 等。文档提供函数参数说明、返回值约定、典型使用场景、最佳实践与性能优化建议，并辅以架构图与流程图帮助理解调用链路。

## 项目结构
Excel 相关能力在仓库中的组织方式如下：
- 对外暴露的统一入口位于 office/api/excel.py，封装了常用 Excel 操作函数。
- skills/excel/* 下的每个子模块为“Skill”包装，直接复用 office.api.excel 的函数，便于按需导入与 AI 工具识别。
- 部分具体实现（如按列拆分）通过 office.lib.excel.SplitExcel.py 提供。
- examples/poexcel 提供示例脚本，演示常见用法。

```mermaid
graph TB
A["用户代码"] --> B["office/api/excel.py<br/>统一API入口"]
B --> C["poexcel 外部库<br/>核心实现"]
B --> D["office/lib/excel/SplitExcel.py<br/>按列拆分实现"]
E["skills/excel/*<br/>Skill包装层"] --> B
F["examples/poexcel/*.py<br/>示例脚本"] --> B
```

图表来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/lib/excel/SplitExcel.py](file://office/lib/excel/SplitExcel.py)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

章节来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)

## 核心组件
本节概述所有 Excel 相关函数的职责与边界：
- fake2excel：生成包含模拟数据的 Excel 文件，支持自定义列名、行数、输出路径与语言。
- merge2excel：将多个 Excel 文件合并到同一工作簿的不同工作表中。
- sheet2excel：将一个工作簿中的不同工作表拆分为独立的工作簿文件。
- merge2sheet：将多个工作簿中的多个工作表自动合并到同一个工作表中。
- find_excel_data：在指定目录下搜索 Excel 文件，返回匹配关键词的文件名、行号与详情。
- split_excel_by_column：按指定列的值对 Excel 进行拆分，可指定工作表名称。
- excel2pdf：将指定工作表导出为 PDF。

章节来源
- [office/api/excel.py:39-170](file://office/api/excel.py#L39-L170)

## 架构总览
下图展示从用户调用到内部实现的完整流程。

```mermaid
sequenceDiagram
participant U as "用户代码"
participant S as "skills/excel/* Skill"
participant API as "office/api/excel.py"
participant P as "poexcel 外部库"
participant L as "office/lib/excel/SplitExcel.py"
U->>S : 调用 Skill 函数
S->>API : 转发至统一API
alt 常规Excel操作
API->>P : 调用 poexcel.* 实现
P-->>API : 返回结果
API-->>U : 完成
else 按列拆分
API->>L : 调用 SplitExcel.split_excel_by_column
L-->>API : 完成拆分
API-->>U : 完成
end
```

图表来源
- [office/api/excel.py:39-170](file://office/api/excel.py#L39-L170)
- [office/lib/excel/SplitExcel.py](file://office/lib/excel/SplitExcel.py)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

## 详细组件分析

### fake2excel（生成测试数据）
- 功能：自动生成包含模拟数据的 Excel 文件。
- 参数
  - columns：要生成的列名列表；默认 ['name']。
  - rows：生成行数；默认 1。
  - path：输出文件路径与名称。
  - language：生成数据的语言；默认 'zh_CN'，也支持 'english'。
- 返回值：无（写入文件）。
- 使用场景：快速构造测试数据集、演示数据或压测数据。
- 最佳实践
  - 避免可变默认参数问题（已在实现中规避）。
  - 大数据量时合理设置 rows，避免一次性内存占用过高。
  - 如需多列组合，传入 columns 列表即可。

```mermaid
flowchart TD
Start(["进入 fake2excel"]) --> CheckCols["校验columns是否为空"]
CheckCols --> |为空| SetDefault["设置默认列['name']"]
CheckCols --> |非空| UseProvided["使用传入列名"]
SetDefault --> CallPoexcel["调用 poexcel.fake2excel(...)"]
UseProvided --> CallPoexcel
CallPoexcel --> End(["完成"])
```

图表来源
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)

章节来源
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [examples/poexcel/批量模拟数据.py:1-28](file://examples/poexcel/批量模拟数据.py#L1-L28)

### merge2excel（合并Excel文件到不同工作表）
- 功能：将目录下的多个 Excel 文件分别作为独立工作表合并到一个新工作簿。
- 参数
  - dir_path：包含多个 Excel 文件的目录路径。
  - output_file：合并后的输出文件路径；默认 'merge2excel.xlsx'。
- 返回值：无（写入文件）。
- 使用场景：汇总多个部门/项目的报表到同一工作簿的不同工作表，便于归档与对比。
- 最佳实践
  - 确保输入目录仅包含目标 Excel 文件，避免误合并无关文件。
  - 大文件合并时注意磁盘空间与内存占用。

章节来源
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)

### sheet2excel（工作表拆分）
- 功能：将一个 Excel 文件中的不同工作表拆分为独立的 Excel 文件。
- 参数
  - file_path：待拆分的 Excel 文件路径。
  - output_path：拆分后文件的输出目录；默认当前目录。
- 返回值：无（写入文件）。
- 使用场景：将大型工作簿按业务维度拆分为多个小文件，便于分发与权限控制。
- 最佳实践
  - 输出目录需存在且具备写权限。
  - 若工作表较多，建议分批处理或增加日志记录。

章节来源
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)

### merge2sheet（合并到同一工作表）
- 功能：将多个 Excel 文件的多个工作表自动合并到同一个工作表中。
- 参数
  - dir_path：包含多个 Excel 文件的目录路径。
  - output_sheet_name：合并后的工作表名称；默认 'Sheet1'。
  - output_excel_name：合并后的 Excel 文件名；默认 'merge2sheet'。
- 返回值：无（写入文件）。
- 使用场景：将多份表格数据聚合到一张汇总表，便于统计与分析。
- 最佳实践
  - 确保各源表结构一致（列名、顺序），否则可能出现错位。
  - 对超大汇总表建议分页或分文件存储。

章节来源
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [examples/poexcel/合并2个Excel的内容到一个sheet中.py:1-37](file://examples/poexcel/合并2个Excel的内容到一个sheet中.py#L1-L37)

### find_excel_data（查找Excel数据）
- 功能：在指定目录下搜索 Excel 文件，返回匹配关键词的文件名、行号与详情。
- 参数
  - search_key：搜索关键词。
  - target_dir：搜索的目标目录路径。
- 返回值：无（打印或输出搜索结果）。
- 使用场景：跨文件检索关键字，定位数据来源与上下文。
- 最佳实践
  - 对大规模目录建议先过滤文件类型，减少无效扫描。
  - 关键词尽量精确，避免过多误匹配。

章节来源
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)

### split_excel_by_column（按列拆分）
- 功能：根据指定列的值将 Excel 拆分为多个文件，可指定工作表名称。
- 参数
  - filepath：待拆分的 Excel 文件路径。
  - column：按哪一列进行拆分（索引）。
  - worksheet_name：可选，指定工作表名称；默认 None（第一个工作表）。
- 返回值：无（写入文件）。
- 使用场景：按地区、部门、渠道等维度拆分数据，便于下游系统消费。
- 最佳实践
  - 明确列索引与数据类型，避免拆分异常。
  - 大文件拆分建议使用流式处理，降低内存峰值。

```mermaid
flowchart TD
Start(["进入 split_excel_by_column"]) --> GetImpl["获取 split_excel_by_column 实现"]
GetImpl --> HasImpl{"poexcel中存在实现?"}
HasImpl --> |是| CallPoexcel["调用 poexcel.split_excel_by_column(...)"]
HasImpl --> |否| ImportLocal["导入 office.lib.excel.SplitExcel.split_excel_by_column"]
ImportLocal --> CallLocal["调用本地实现"]
CallPoexcel --> End(["完成"])
CallLocal --> End
```

图表来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [office/lib/excel/SplitExcel.py](file://office/lib/excel/SplitExcel.py)

章节来源
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [examples/poexcel/根据指定的列，拆分excel.py:1-40](file://examples/poexcel/根据指定的列，拆分excel.py#L1-L40)

### excel2pdf（导出PDF）
- 功能：将指定工作表转换为 PDF 格式。
- 参数
  - excel_path：Excel 文件路径。
  - pdf_path：输出 PDF 文件路径。
  - sheet_id：工作表索引；默认 0（第一个工作表）。
- 返回值：无（写入文件）。
- 使用场景：报表归档、分享与打印。
- 最佳实践
  - 确认目标工作表布局适合 PDF 输出（页边距、缩放等）。
  - 批量转换时建议串行执行以避免资源竞争。

章节来源
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)

### 数据转换与清洗工具（office/lib/excel）
以下函数位于 `office/api/excel.py`，实现位于 `office/lib/excel/`，统一在函数内部延迟导入 `openpyxl`，返回结构化字典便于二次处理。

- 格式转换
  - `excel2csv(excel_path, output_dir=None, sheet_name=None, encoding='utf-8-sig', delimiter=',') -> dict`：把工作表导出为 CSV
  - `excel2json(excel_path, sheet_name=None, orient='records', output_path=None, indent=2, ensure_ascii=False)`：把工作表转为 JSON（`records` / `columns` / `values`），可选写入文件
  - `excel2word(excel_path, output_path='./', sheet_names=None, header=True, table_style='Table Grid') -> dict`：把工作表导出为 Word 文档中的表格
- 查询与分析
  - `excel_column_stats(excel_path, sheet_name=None, top_n=5) -> dict`：统计每列填充率、类型、唯一值数量与高频值
  - `excel_diff(before_path, after_path, sheet_name=None, key_column=None, ignore_case=False, output_path=None) -> dict`：比对两份表格差异，可导出差异表
- 清洗与编辑
  - `excel_dedupe(excel_path, key_columns=None, sheet_name=None, keep='first', case_sensitive=True, output_path=None) -> dict`：按列去重并返回重复明细
  - `excel_filter(excel_path, conditions, sheet_name=None, match_all=True, output_path=None, preview_limit=10) -> dict`：按条件筛选数据行，可导出命中结果
  - `excel_find_replace(excel_path, find, replace='', sheet_name=None, use_regex=False, case_sensitive=True, whole_cell=False, include_formulas=False, output_path=None) -> dict`：查找并替换单元格内容
  - `excel_sort(excel_path, sort_columns, ascending=True, sheet_name=None, output_path=None, preview_limit=10) -> dict`：按指定列排序

```python
import office

office.excel.excel2csv(excel_path='data.xlsx', output_dir='./csv')
stats = office.excel.excel_column_stats(excel_path='data.xlsx')
office.excel.excel_filter(excel_path='data.xlsx', conditions={'状态': '已完成'}, output_path='done.xlsx')
```

章节来源
- [office/api/excel.py:172-377](file://office/api/excel.py#L172-L377)
- [office/lib/excel/excel2csv.py](file://office/lib/excel/excel2csv.py)
- [office/lib/excel/excel2json.py](file://office/lib/excel/excel2json.py)
- [office/lib/excel/excel_column_stats.py](file://office/lib/excel/excel_column_stats.py)
- [office/lib/excel/excel_dedupe.py](file://office/lib/excel/excel_dedupe.py)
- [office/lib/excel/excel_diff.py](file://office/lib/excel/excel_diff.py)
- [office/lib/excel/excel_filter.py](file://office/lib/excel/excel_filter.py)
- [office/lib/excel/excel_find_replace.py](file://office/lib/excel/excel_find_replace.py)
- [office/lib/excel/excel_sort.py](file://office/lib/excel/excel_sort.py)
- [office/lib/excel/excel2word.py](file://office/lib/excel/excel2word.py)
- [tests/test_code/test_merged_contributions_api.py](file://tests/test_code/test_merged_contributions_api.py)

## 依赖关系分析
- 统一入口：office/api/excel.py 对外暴露函数，内部委托给 poexcel 外部库或本地实现。
- 本地实现：转换/统计/清洗/筛选/排序等工具函数实现位于 office/lib/excel/，并在函数内部延迟导入，避免模块加载时强制依赖 openpyxl。
- Skill 包装：skills/excel/* 下每个模块仅做简单重导出，便于按需导入与 AI 工具识别。
- 关键依赖
  - poexcel：负责大部分 Excel 操作的核心实现。
  - office.lib.excel.SplitExcel：提供按列拆分的备用实现。

```mermaid
graph LR
API["office/api/excel.py"] --> POE["poexcel 外部库"]
API --> SPL["office/lib/excel/SplitExcel.py"]
SKILL["skills/excel/*"] --> API
```

图表来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/lib/excel/SplitExcel.py](file://office/lib/excel/SplitExcel.py)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/merge2excel/__init__.py:1-6](file://skills/excel/merge2excel/__init__.py#L1-L6)
- [skills/excel/sheet2excel/__init__.py:1-6](file://skills/excel/sheet2excel/__init__.py#L1-L6)
- [skills/excel/merge2sheet/__init__.py:1-6](file://skills/excel/merge2sheet/__init__.py#L1-L6)
- [skills/excel/find_excel_data/__init__.py:1-6](file://skills/excel/find_excel_data/__init__.py#L1-L6)
- [skills/excel/split_excel_by_column/__init__.py:1-6](file://skills/excel/split_excel_by_column/__init__.py#L1-L6)

章节来源
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)

## 性能与优化建议
- 内存管理
  - 大文件合并/拆分时，优先使用流式读取与写入，避免一次性加载全部数据。
  - 控制并发度，避免同时打开过多 Excel 文件导致内存飙升。
- I/O 优化
  - 批量操作前预检查目录与文件权限，减少无效 I/O。
  - 对重复计算或中间结果进行缓存，避免重复解析。
- 算法选择
  - 查找类任务（find_excel_data）建议先过滤文件后缀与大小，缩小搜索范围。
  - 按列拆分（split_excel_by_column）应确保列索引正确，必要时先做数据清洗。
- 稳定性
  - 对异常文件（损坏、加密、受保护）进行捕获与跳过，保证整体批处理不中断。
  - 输出路径规范化，避免路径冲突与覆盖。

## 故障排查指南
- 常见问题
  - 找不到 poexcel 或 SplitExcel 实现：检查依赖安装与导入路径。
  - 路径错误：确认 dir_path、filepath、output_path 是否存在且具备读写权限。
  - 列索引错误：确认 column 索引与数据表结构一致。
  - 工作表不存在：worksheet_name 或 sheet_id 与实际不符。
- 定位方法
  - 逐步打印关键变量（路径、列名、索引）。
  - 使用最小复现用例验证问题是否由数据引起。
  - 查看日志输出，关注异常堆栈信息。

## 结论
python-office 的 Excel 处理 API 以统一的入口函数封装了常见的数据处理需求，并通过 Skill 体系提供灵活的按需调用方式。结合示例脚本与清晰的参数约定，用户可以快速上手并完成批量合并、拆分、检索与导出等操作。在生产环境中，建议遵循性能与稳定性最佳实践，确保大批量处理的可靠性与效率。

## 附录：API参考速查表
- fake2excel(columns, rows=1, path='./fake2excel.xlsx', language='zh_CN')
  - 用途：生成含模拟数据的 Excel 文件
  - 参数：columns(列名列表), rows(行数), path(输出路径), language(语言)
  - 返回：无
- merge2excel(dir_path, output_file='merge2excel.xlsx')
  - 用途：多文件合并到不同工作表
  - 参数：dir_path(目录), output_file(输出文件)
  - 返回：无
- sheet2excel(file_path, output_path='./')
  - 用途：单文件多工作表拆分
  - 参数：file_path(输入文件), output_path(输出目录)
  - 返回：无
- merge2sheet(dir_path, output_sheet_name='Sheet1', output_excel_name='merge2sheet')
  - 用途：多文件多工作表合并到同一工作表
  - 参数：dir_path(目录), output_sheet_name(工作表名), output_excel_name(输出文件名)
  - 返回：无
- find_excel_data(search_key, target_dir)
  - 用途：跨文件搜索关键词
  - 参数：search_key(关键词), target_dir(目录)
  - 返回：无
- split_excel_by_column(filepath, column, worksheet_name=None)
  - 用途：按列值拆分文件
  - 参数：filepath(输入文件), column(列索引), worksheet_name(工作表名)
  - 返回：无
- excel2pdf(excel_path, pdf_path, sheet_id=0)
  - 用途：导出指定工作表为 PDF
  - 参数：excel_path(输入文件), pdf_path(输出PDF), sheet_id(工作表索引)
  - 返回：无
- excel2csv(excel_path, output_dir=None, sheet_name=None, encoding='utf-8-sig', delimiter=',')
  - 用途：工作表导出为 CSV
  - 返回：dict 导出结果
- excel2json(excel_path, sheet_name=None, orient='records', output_path=None, indent=2, ensure_ascii=False)
  - 用途：工作表转 JSON
  - 返回：JSON 兼容数据结构
- excel2word(excel_path, output_path='./', sheet_names=None, header=True, table_style='Table Grid')
  - 用途：工作表导出为 Word 表格
  - 返回：dict 导出结果
- excel_column_stats(excel_path, sheet_name=None, top_n=5)
  - 用途：列级统计（填充率、类型、唯一值、高频值）
  - 返回：dict 统计结果
- excel_diff(before_path, after_path, sheet_name=None, key_column=None, ignore_case=False, output_path=None)
  - 用途：比对两份 Excel 差异
  - 返回：dict 差异明细
- excel_dedupe(excel_path, key_columns=None, sheet_name=None, keep='first', case_sensitive=True, output_path=None)
  - 用途：按列去重
  - 返回：dict 去重结果
- excel_filter(excel_path, conditions, sheet_name=None, match_all=True, output_path=None, preview_limit=10)
  - 用途：按条件筛选行
  - 返回：dict 筛选结果
- excel_find_replace(excel_path, find, replace='', sheet_name=None, use_regex=False, case_sensitive=True, whole_cell=False, include_formulas=False, output_path=None)
  - 用途：查找并替换单元格内容
  - 返回：dict 替换结果
- excel_sort(excel_path, sort_columns, ascending=True, sheet_name=None, output_path=None, preview_limit=10)
  - 用途：按指定列排序
  - 返回：dict 排序结果