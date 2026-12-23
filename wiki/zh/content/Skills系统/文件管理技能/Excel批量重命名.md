# Excel批量重命名

<cite>
**本文引用的文件**   
- [batch_rename_by_excel.py](file://office/lib/file/batch_rename_by_excel.py)
- [SKILL.md](file://skills/file/batch_rename_by_excel/SKILL.md)
- [test_batch_rename_by_excel.py](file://tests/test_code/test_batch_rename_by_excel.py)
- [file.py](file://office/api/file.py)
- [批量重命名.py](file://examples/pofile/批量重命名.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构定位](#项目结构定位)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与可扩展性](#性能与可扩展性)
8. [使用指南与模板设计](#使用指南与模板设计)
9. [错误处理与排错](#错误处理与排错)
10. [与其他重命名功能的对比](#与其他重命名功能的对比)
11. [结论](#结论)

## 简介
本章节面向需要“按Excel表格逐行映射”进行批量重命名的用户。该功能通过读取Excel中的「原文件名 → 新文件名」对照表，对指定目录下的文件执行批量重命名。它适合以下场景：
- 改名规则不统一，无法用简单替换规则表达；
- 已有现成的Excel清单，希望直接复用；
- 需要对每个文件做个性化命名（如加入业务编号、日期、版本等）。

与通用“按规则批量替换文件名”的功能不同，本功能强调“精确的一对一映射”，更安全、更可控。

## 项目结构定位
- 实现代码位于贡献者目录：`office/lib/file/batch_rename_by_excel.py`
- Skill说明文档位于：`skills/file/batch_rename_by_excel/SKILL.md`
- 单元测试位于：`tests/test_code/test_batch_rename_by_excel.py`
- 官方API中提供的是“按规则批量替换文件名”的入口：`office.api.file.replace4filename`，示例见 `examples/pofile/批量重命名.py`

```mermaid
graph TB
A["使用者脚本"] --> B["batch_rename_by_excel<br/>贡献者实现"]
B --> C["openpyxl<br/>读取Excel映射"]
B --> D["操作系统文件系统<br/>os.rename()"]
E["Skill文档"] --> B
F["单元测试"] --> B
G["office.api.file.replace4filename"] -. 对比 .-> B
```

**图表来源**
- [batch_rename_by_excel.py:22-126](file://office/lib/file/batch_rename_by_excel.py)
- [SKILL.md:1-92](file://skills/file/batch_rename_by_excel/SKILL.md#L1-L92)
- [test_batch_rename_by_excel.py:1-139](file://tests/test_code/test_batch_rename_by_excel.py)
- [file.py:44-61](file://office/api/file.py#L44-L61)
- [批量重命名.py:21-27](file://examples/pofile/批量重命名.py#L21-L27)

**章节来源**
- [batch_rename_by_excel.py:1-168](file://office/lib/file/batch_rename_by_excel.py)
- [SKILL.md:1-92](file://skills/file/batch_rename_by_excel/SKILL.md#L1-L92)
- [test_batch_rename_by_excel.py:1-139](file://tests/test_code/test_batch_rename_by_excel.py)
- [file.py:1-198](file://office/api/file.py#L1-L198)
- [批量重命名.py:1-28](file://examples/pofile/批量重命名.py#L1-L28)

## 核心组件
- 函数：`batch_rename_by_excel`
  - 作用：读取Excel映射，遍历目标目录第一层文件，按映射执行重命名或生成计划。
  - 关键参数：
    - `excel_path`：Excel路径（支持.xlsx）
    - `folder_path`：目标目录路径（仅处理该目录第一层）
    - `old_name_column`：原文件名列名（默认“原文件名”）
    - `new_name_column`：新文件名列名（默认“新文件名”）
    - `sheet_name`：工作表名称（None表示第一个工作表）
    - `dry_run`：是否只生成计划而不实际修改文件
  - 返回值：包含四类结果的字典
    - `renamed`：已重命名（或dry_run下计划重命名）的记录
    - `skipped`：跳过的记录及原因
    - `missing`：Excel中有但目录下找不到的原文件名
    - `conflicts`：目标文件名已存在而避免覆盖的记录

**章节来源**
- [batch_rename_by_excel.py:22-52](file://office/lib/file/batch_rename_by_excel.py)
- [SKILL.md:37-58](file://skills/file/batch_rename_by_excel/SKILL.md#L37-L58)

## 架构总览
下图展示从调用到执行的完整流程，包括Excel解析、校验、匹配、冲突检测与实际重命名。

```mermaid
sequenceDiagram
participant U as "调用方"
participant F as "batch_rename_by_excel"
participant X as "openpyxl"
participant OS as "操作系统文件系统"
U->>F : 传入excel_path, folder_path, 列名, dry_run
F->>F : 校验Excel与目录是否存在
F->>X : 打开Excel并选择工作表
X-->>F : 返回可迭代的工作表
F->>F : 解析表头，定位原/新文件名列
loop 逐行处理
F->>F : 读取单元格文本并清理空格
F->>F : 判断空值、相同名、缺失源文件、目标冲突
alt dry_run为True
F-->>U : 记录计划重命名
else 正常执行
F->>OS : os.rename(源, 目标)
OS-->>F : 成功
F-->>U : 记录已重命名
end
end
F-->>U : 返回结果字典
```

**图表来源**
- [batch_rename_by_excel.py:53-126](file://office/lib/file/batch_rename_by_excel.py)

## 详细组件分析

### 函数 batch_rename_by_excel
- 输入校验
  - 检查Excel文件是否存在
  - 检查目标目录是否存在
- Excel读取
  - 使用只读模式加载工作簿
  - 根据sheet_name选择工作表，未指定则使用活动工作表
  - 解析表头，建立列名到索引的映射
  - 校验必需列是否存在
- 行级处理逻辑
  - 读取原/新文件名单元格文本，去除首尾空白
  - 跳过整行为空的行
  - 若任一列为空，记录到skipped
  - 若新旧文件名相同，记录到skipped
  - 若源文件不存在，记录到missing
  - 若目标文件已存在，记录到conflicts（避免覆盖）
  - 非dry_run时执行重命名，并记录到renamed
- 资源管理
  - 使用finally确保工作簿关闭

```mermaid
flowchart TD
Start(["开始"]) --> CheckFiles["校验Excel与目录是否存在"]
CheckFiles --> LoadWB["加载Excel工作簿"]
LoadWB --> SelectSheet{"是否指定工作表?"}
SelectSheet --> |是| UseSheet["使用指定工作表"]
SelectSheet --> |否| UseActive["使用活动工作表"]
UseSheet --> ParseHeader["解析表头并定位列"]
UseActive --> ParseHeader
ParseHeader --> ValidateCols{"必需列是否存在?"}
ValidateCols --> |否| RaiseErr["抛出ValueError"]
ValidateCols --> |是| IterateRows["逐行读取"]
IterateRows --> CleanCells["清理单元格文本"]
CleanCells --> SkipEmpty{"是否为空行?"}
SkipEmpty --> |是| NextRow["下一行"]
SkipEmpty --> |否| CheckBlank["是否有一列为空?"]
CheckBlank --> |是| RecordSkip["记录skipped"]
CheckBlank --> |否| CheckSame{"新旧文件名是否相同?"}
CheckSame --> |是| RecordSkip
CheckSame --> |否| CheckSource{"源文件是否存在?"}
CheckSource --> |否| RecordMissing["记录missing"]
CheckSource --> |是| CheckTarget{"目标文件是否已存在?"}
CheckTarget --> |是| RecordConflict["记录conflicts"]
CheckTarget --> |否| DryRun{"是否dry_run?"}
DryRun --> |是| PlanRename["记录计划重命名"]
DryRun --> |否| DoRename["执行os.rename并重命名"]
PlanRename --> NextRow
DoRename --> NextRow
RecordSkip --> NextRow
RecordMissing --> NextRow
RecordConflict --> NextRow
NextRow --> End(["结束"])
```

**图表来源**
- [batch_rename_by_excel.py:53-126](file://office/lib/file/batch_rename_by_excel.py)

**章节来源**
- [batch_rename_by_excel.py:53-126](file://office/lib/file/batch_rename_by_excel.py)

### 辅助函数 _cell_text
- 作用：安全地从iter_rows返回的行中提取指定列的文本，空值转为空字符串，并对字符串进行strip处理。
- 复杂度：O(1)，每次调用仅访问一个单元格。

**章节来源**
- [batch_rename_by_excel.py:129-144](file://office/lib/file/batch_rename_by_excel.py)

### 单元测试用例
测试覆盖了以下关键路径：
- 基本映射重命名成功
- dry_run模式下不修改文件
- 找不到源文件时报告missing
- 目标文件已存在时避免覆盖并报告conflicts
- 空值与相同名的行被跳过
- 自定义列名
- 缺少列名时抛出异常
- Excel不存在时抛出异常

```mermaid
classDiagram
class TestBatchRenameByExcel {
+setUp()
+tearDown()
+_touch(names)
+test_renames_files_following_the_mapping()
+test_dry_run_does_not_touch_files()
+test_missing_source_file_is_reported()
+test_existing_target_is_skipped_to_avoid_overwrite()
+test_blank_and_identical_rows_are_skipped()
+test_custom_column_names()
+test_missing_column_raises_value_error()
+test_missing_excel_raises_file_not_found()
}
```

**图表来源**
- [test_batch_rename_by_excel.py:40-139](file://tests/test_code/test_batch_rename_by_excel.py)

**章节来源**
- [test_batch_rename_by_excel.py:1-139](file://tests/test_code/test_batch_rename_by_excel.py)

## 依赖关系分析
- 外部依赖
  - openpyxl：用于读取Excel映射
- 系统依赖
  - os：用于路径拼接、文件存在性检查、重命名操作
- 模块耦合
  - batch_rename_by_excel与openpyxl和os强耦合
  - 与office.api.file.replace4filename无直接依赖，属于互补能力

```mermaid
graph LR
BRBE["batch_rename_by_excel.py"] --> OP["openpyxl"]
BRBE --> OS["os"]
API["office.api.file.py::replace4filename"] -. 对比/互补 .-> BRBE
```

**图表来源**
- [batch_rename_by_excel.py:17-19](file://office/lib/file/batch_rename_by_excel.py)
- [file.py:44-61](file://office/api/file.py#L44-L61)

**章节来源**
- [batch_rename_by_excel.py:17-19](file://office/lib/file/batch_rename_by_excel.py)
- [file.py:44-61](file://office/api/file.py#L44-L61)

## 性能与可扩展性
- 时间复杂度
  - 读取Excel：O(R)，R为行数
  - 每行处理：O(1)（文件存在性检查与重命名）
  - 总体：O(R)
- 空间复杂度
  - 主要消耗在Excel工作簿对象与结果列表，近似O(R)
- I/O特性
  - 大量文件重命名会触发磁盘I/O，建议在dry_run后确认无误再执行
- 可扩展点
  - 支持多工作表循环处理
  - 支持正则表达式或模板生成新文件名
  - 支持并发重命名（需谨慎处理冲突）

[本节为一般性指导，不涉及具体文件分析]

## 使用指南与模板设计

### Excel模板设计
- 必填列
  - 原文件名：待改名的原始文件名（需与目录中完全一致）
  - 新文件名：期望的目标文件名
- 可选配置
  - sheet_name：指定工作表名称
  - old_name_column/new_name_column：自定义列名
- 建议
  - 表头必须包含两列，且名称与参数一致
  - 避免重复的新文件名，防止冲突
  - 先使用dry_run预览，再正式执行

**章节来源**
- [SKILL.md:37-58](file://skills/file/batch_rename_by_excel/SKILL.md#L37-L58)
- [SKILL.md:59-87](file://skills/file/batch_rename_by_excel/SKILL.md#L59-L87)

### 规则配置要点
- 精确匹配：原文件名必须与目录中的文件名完全一致（含后缀）
- 唯一性：新文件名应唯一，避免冲突
- 安全性：优先dry_run，确认renamed/skipped/missing/conflicts后再执行

**章节来源**
- [batch_rename_by_excel.py:88-124](file://office/lib/file/batch_rename_by_excel.py)

### 错误处理与排查
- 常见错误
  - FileNotFoundError：Excel或目录不存在
  - ValueError：工作表不存在或缺少必需列
  - skipped：空值或新旧文件名相同
  - missing：Excel中有记录但目录下找不到源文件
  - conflicts：目标文件名已存在，为避免覆盖而跳过
- 排查步骤
  - 检查Excel路径与目录路径是否正确
  - 检查工作表名称与列名是否匹配
  - 核对原文件名是否与目录中完全一致
  - 检查目标文件名是否已被占用

**章节来源**
- [batch_rename_by_excel.py:53-56](file://office/lib/file/batch_rename_by_excel.py)
- [batch_rename_by_excel.py:64-83](file://office/lib/file/batch_rename_by_excel.py)
- [batch_rename_by_excel.py:93-124](file://office/lib/file/batch_rename_by_excel.py)

## 与其他重命名功能的对比

### 与 replace4filename 的区别
- replace4filename
  - 基于规则批量替换文件名中的字符（删除或替换）
  - 适合统一规则的批量处理，例如去掉前缀、替换公司名、统一后缀等
  - 入口：office.api.file.replace4filename
- batch_rename_by_excel
  - 基于Excel映射逐行指定新旧文件名
  - 适合不规则、个性化的重命名需求
  - 入口：skills.file.batch_rename_by_excel 或 office.lib.file.batch_rename_by_excel

```mermaid
graph TB
R4F["replace4filename<br/>按规则批量替换"] --> S1["统一规则<br/>快速批量"]
BRBE["batch_rename_by_excel<br/>按Excel映射"] --> S2["逐行映射<br/>个性化命名"]
```

**图表来源**
- [file.py:44-61](file://office/api/file.py#L44-L61)
- [SKILL.md:15-16](file://skills/file/batch_rename_by_excel/SKILL.md#L15-L16)

**章节来源**
- [file.py:44-61](file://office/api/file.py#L44-L61)
- [批量重命名.py:21-27](file://examples/pofile/批量重命名.py#L21-L27)
- [SKILL.md:15-16](file://skills/file/batch_rename_by_excel/SKILL.md#L15-L16)

### 使用场景分析
- 选择 replace4filename 的场景
  - 需要批量删除或替换文件名中的固定片段
  - 规则明确且适用于所有文件
- 选择 batch_rename_by_excel 的场景
  - 已有Excel清单，要求逐个文件精准映射
  - 文件名变化复杂，无法用单一规则表达
  - 需要审计每条映射（renamed/skipped/missing/conflicts）

[本节为概念性内容，不涉及具体文件分析]

## 结论
- batch_rename_by_excel提供了安全、可控的Excel驱动批量重命名能力，特别适合不规则、个性化的命名需求。
- 通过dry_run预览、详细的分类结果（renamed/skipped/missing/conflicts），可有效降低误操作风险。
- 与replace4filename形成互补：前者适合统一规则，后者适合逐行映射。
- 建议在正式执行前准备清晰的Excel模板，并进行dry_run验证，以确保重命名计划符合预期。

[本节为总结性内容，不涉及具体文件分析]