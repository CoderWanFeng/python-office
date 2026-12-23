# 文件管理API

<cite>
**本文引用的文件**   
- [office/api/file.py](file://office/api/file.py)
- [skills/file/replace4filename/__init__.py](file://skills/file/replace4filename/__init__.py)
- [skills/file/file_name_insert_content/__init__.py](file://skills/file/file_name_insert_content/__init__.py)
- [skills/file/search_specify_type_file/__init__.py](file://skills/file/search_specify_type_file/__init__.py)
- [skills/file/get_files/__init__.py](file://skills/file/get_files/__init__.py)
- [skills/file/group_by_name/__init__.py](file://skills/file/group_by_name/__init__.py)
- [office/lib/file/batch_rename_by_excel.py](file://office/lib/file/batch_rename_by_excel.py)
- [skills/file/batch_rename_by_excel/SKILL.md](file://skills/file/batch_rename_by_excel/SKILL.md)
- [tests/test_code/test_batch_rename_by_excel.py](file://tests/test_code/test_batch_rename_by_excel.py)
- [.qoder/repowiki/en/content/Core Modules Reference/File Management (pofile).md](file://.qoder/repowiki/en/content/Core Modules Reference/File Management (pofile).md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为“文件管理API”的权威参考文档，覆盖批量重命名、文件名插入内容、按类型搜索文件、获取文件列表、按名称分组等常用能力。文档从系统架构、组件职责、数据流与处理逻辑、路径处理策略、权限与安全注意事项、以及性能优化建议等方面展开，帮助读者快速掌握并安全高效地使用这些API。

## 项目结构
该仓库将文件管理能力以“API层 + Skills适配层”的方式组织：
- API层：统一对外暴露函数签名与行为（office/api/file.py）。
- Skills适配层：在各Skill目录下重新导出API函数，便于按功能模块独立使用（skills/file/*）。

```mermaid
graph TB
subgraph "API层"
F["office/api/file.py"]
end
subgraph "Skills适配层"
S1["skills/file/replace4filename/__init__.py"]
S2["skills/file/file_name_insert_content/__init__.py"]
S3["skills/file/search_specify_type_file/__init__.py"]
S4["skills/file/get_files/__init__.py"]
S5["skills/file/group_by_name/__init__.py"]
end
F --> S1
F --> S2
F --> S3
F --> S4
F --> S5
```

图表来源
- [office/api/file.py:44-197](file://office/api/file.py#L44-L197)
- [skills/file/replace4filename/__init__.py:1-6](file://skills/file/replace4filename/__init__.py#L1-L6)
- [skills/file/file_name_insert_content/__init__.py:1-6](file://skills/file/file_name_insert_content/__init__.py#L1-L6)
- [skills/file/search_specify_type_file/__init__.py:1-6](file://skills/file/search_specify_type_file/__init__.py#L1-L6)
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [skills/file/group_by_name/__init__.py:1-6](file://skills/file/group_by_name/__init__.py#L1-L6)

章节来源
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)

## 核心组件
本节列出所有文件操作相关API及其职责说明。

- replace4filename(path, del_content, replace_content='', dir_rename=True, file_rename=True, suffix=None)
  - 作用：批量替换或删除文件/文件夹名称中的指定内容；可控制是否对目录和文件分别生效；可按后缀过滤。
  - 参数：
    - path：根目录（根目录自身不会被修改）
    - del_content：待替换或删除的内容
    - replace_content：替换后的内容（留空即实现删除）
    - dir_rename：是否重命名目录
    - file_rename：是否重命名文件
    - suffix：仅对指定后缀的文件生效
  - 返回：无

- file_name_insert_content(file_path, insert_position, insert_content)
  - 作用：在单个文件的指定位置插入内容到文件名中。
  - 参数：
    - file_path：目标文件路径
    - insert_position：插入位置索引
    - insert_content：要插入的内容
  - 返回：无

- search_specify_type_file(file_path, file_type)
  - 作用：在当前路径下搜索指定类型的文件。
  - 参数：
    - file_path：起始路径
    - file_type：文件类型（如“.txt”）
  - 返回：无（由底层实现决定输出方式）

- get_files(path, name='', suffix=None, sub=False, level=0) -> list
  - 作用：搜索当前路径下所有指定类型的文件，并以列表形式返回。
  - 参数：
    - path：路径
    - name：文件名（支持模糊匹配）
    - suffix：文件后缀
    - sub：是否递归子目录
    - level：搜索层级限制
  - 返回：文件路径列表

- group_by_name(path, output_path=None, del_old_file=None)
  - 作用：按名称对文件进行分组整理，可选择输出到新目录或删除旧文件。
  - 参数：
    - path：源路径
    - output_path：输出路径（可选）
    - del_old_file：是否删除旧文件（可选）
  - 返回：无

章节来源
- [office/api/file.py:44-197](file://office/api/file.py#L44-L197)

## 架构总览
文件管理API通过统一的入口函数对外提供能力，内部委托给底层库（pofile）完成具体文件系统操作。Skills目录下的模块只是对API函数的再导出，便于按功能模块独立导入和使用。

```mermaid
sequenceDiagram
participant U as "用户脚本"
participant API as "office.api.file"
participant P as "pofile(底层)"
participant FS as "文件系统"
U->>API : 调用 replace4filename(...)
API->>P : 转发参数
P->>FS : 遍历目录/执行重命名
FS-->>P : 结果/状态
P-->>API : 完成
API-->>U : 返回
U->>API : 调用 get_files(...)
API->>P : 转发参数
P->>FS : 扫描/过滤文件
FS-->>P : 文件列表
P-->>API : 返回列表
API-->>U : 返回
```

图表来源
- [office/api/file.py:44-197](file://office/api/file.py#L44-L197)

## 详细组件分析

### replace4filename（批量重命名）
- 功能要点
  - 支持同时处理文件和目录，可通过开关控制。
  - 支持按后缀过滤，减少无关文件被误改。
  - 根目录本身不参与重命名，避免破坏工作区结构。
- 典型流程
  - 校验输入路径与参数有效性。
  - 遍历目标目录树，筛选符合条件的文件/目录。
  - 计算新名称并执行重命名。
  - 记录异常并继续处理其他条目，保证批处理的健壮性。
- 路径与权限注意
  - 跨平台路径分隔符由标准库自动处理。
  - 需要确保对目标目录具有写入权限；若遇到权限不足，应提升权限或以管理员运行。
- 安全建议
  - 先使用 get_files 预览将被影响的文件集合。
  - 谨慎使用“删除模式”（replace_content为空），建议在测试目录验证后再在生产环境执行。

```mermaid
flowchart TD
Start(["开始"]) --> CheckPath["校验路径与参数"]
CheckPath --> Valid{"参数有效?"}
Valid --> |否| Err["抛出参数错误"]
Valid --> |是| Walk["遍历目录树"]
Walk --> Filter["按后缀/名称过滤"]
Filter --> Rename["计算新名称并重命名"]
Rename --> Next{"还有未处理项?"}
Next --> |是| Walk
Next --> |否| Done(["结束"])
Err --> Done
```

图表来源
- [office/api/file.py:44-61](file://office/api/file.py#L44-L61)

章节来源
- [office/api/file.py:44-61](file://office/api/file.py#L44-L61)

### file_name_insert_content（文件名插入内容）
- 功能要点
  - 针对单个文件，在指定位置插入内容到文件名。
  - 适合对已有命名规范进行微调（如插入日期、编号等）。
- 使用建议
  - 确认 insert_position 不越界。
  - 建议先备份文件或在小范围样本上验证。

```mermaid
sequenceDiagram
participant U as "用户脚本"
participant API as "office.api.file"
participant P as "pofile(底层)"
participant FS as "文件系统"
U->>API : file_name_insert_content(file_path, pos, content)
API->>P : 转发参数
P->>FS : 读取原文件名/生成新文件名
FS-->>P : 成功/失败
P-->>API : 完成
API-->>U : 返回
```

图表来源
- [office/api/file.py:65-78](file://office/api/file.py#L65-L78)

章节来源
- [office/api/file.py:65-78](file://office/api/file.py#L65-L78)

### search_specify_type_file（搜索指定类型文件）
- 功能要点
  - 在当前路径下查找指定类型的文件。
  - 适用于快速定位某类文件以便后续批量处理。
- 使用建议
  - 明确 file_type 后缀（例如“.xlsx”）。
  - 如需更灵活的条件，可结合 get_files 进行二次过滤。

```mermaid
flowchart TD
Start(["开始"]) --> Validate["校验路径与类型"]
Validate --> Scan["扫描目录树"]
Scan --> Match{"匹配类型?"}
Match --> |是| Collect["收集文件路径"]
Match --> |否| Next["继续扫描"]
Collect --> Next
Next --> End(["结束"])
```

图表来源
- [office/api/file.py:148-160](file://office/api/file.py#L148-L160)

章节来源
- [office/api/file.py:148-160](file://office/api/file.py#L148-L160)

### get_files（获取文件列表）
- 功能要点
  - 支持按名称和后缀过滤，支持递归与非递归，支持层级限制。
  - 返回文件路径列表，便于后续批量处理。
- 复杂度与性能
  - 非递归时时间复杂度近似 O(n)，n为当前目录项数。
  - 递归时受目录深度与文件数量影响，建议使用 level 限制深度。
- 路径处理
  - 跨平台路径标准化，避免分隔符差异导致的问题。

```mermaid
flowchart TD
Start(["get_files 调用"]) --> Validate["校验输入参数"]
Validate --> Exists{"路径存在?"}
Exists --> |否| ReturnEmpty["返回空列表"]
Exists --> |是| SubCheck{"是否递归子目录?"}
SubCheck --> |否| ListDir["列出当前目录"]
SubCheck --> |是| RGlob["递归扫描(rglob)"]
ListDir --> Filter["应用名称/后缀过滤"]
RGlob --> Filter
Filter --> LevelLimit{"是否限制层级?"}
LevelLimit --> |是| ApplyLevel["应用层级限制"]
LevelLimit --> |否| ReturnResult["返回结果列表"]
ApplyLevel --> ReturnResult
ReturnEmpty --> End(["结束"])
ReturnResult --> End
```

图表来源
- [office/api/file.py:182-197](file://office/api/file.py#L182-L197)

章节来源
- [office/api/file.py:182-197](file://office/api/file.py#L182-L197)

### group_by_name（按名称分组）
- 功能要点
  - 根据文件名规则将文件移动到不同目录，形成结构化归档。
  - 可选择输出到新目录或删除旧文件，便于清理与迁移。
- 使用建议
  - 先在测试目录验证分组规则。
  - 谨慎开启“删除旧文件”，避免误删。

```mermaid
flowchart TD
Start(["开始"]) --> Parse["解析文件名规则"]
Parse --> Group["按规则分组"]
Group --> Move["移动/复制至目标目录"]
Move --> Cleanup{"是否删除旧文件?"}
Cleanup --> |是| DelOld["删除旧文件"]
Cleanup --> |否| KeepOld["保留旧文件"]
DelOld --> End(["结束"])
KeepOld --> End
```

图表来源
- [office/api/file.py:163-179](file://office/api/file.py#L163-L179)

章节来源
- [office/api/file.py:163-179](file://office/api/file.py#L163-L179)

### batch_rename_by_excel（按 Excel 映射批量重命名）
- 功能要点
  - 读取 Excel 中的“原文件名 → 新文件名”映射，批量重命名指定目录下的文件。
  - 默认列名为 `原文件名` / `新文件名`，可通过 `old_name_column` / `new_name_column` 调整。
  - `dry_run=True` 时只预览不实际改名，返回 renamed / skipped / missing / conflicts 明细。
  - 实现位于 `office/lib/file/batch_rename_by_excel.py`，在 API 内部延迟导入。
- 参数说明
  - `batch_rename_by_excel(excel_path, folder_path, old_name_column='原文件名', new_name_column='新文件名', sheet_name=None, dry_run=False) -> dict`
- 使用示例

```python
import office

result = office.file.batch_rename_by_excel(
    excel_path='rename.xlsx',
    folder_path='./files',
    dry_run=True,
)
```

章节来源
- [office/api/file.py:199-218](file://office/api/file.py#L199-L218)
- [office/lib/file/batch_rename_by_excel.py](file://office/lib/file/batch_rename_by_excel.py)
- [skills/file/batch_rename_by_excel/SKILL.md](file://skills/file/batch_rename_by_excel/SKILL.md)
- [tests/test_code/test_batch_rename_by_excel.py](file://tests/test_code/test_batch_rename_by_excel.py)

## 依赖关系分析
- API层与Skills层的关系
  - office/api/file.py 定义核心API。
  - skills/file/* 下的 __init__.py 仅做 re-export，保持接口一致。
- 外部依赖
  - 各API函数内部委托 pofile 完成实际文件系统操作。

```mermaid
graph LR
A["office/api/file.py"] --> B["pofile(底层实现)"]
C["skills/file/replace4filename/__init__.py"] --> A
D["skills/file/file_name_insert_content/__init__.py"] --> A
E["skills/file/search_specify_type_file/__init__.py"] --> A
F["skills/file/get_files/__init__.py"] --> A
G["skills/file/group_by_name/__init__.py"] --> A
```

图表来源
- [office/api/file.py:44-197](file://office/api/file.py#L44-L197)
- [skills/file/replace4filename/__init__.py:1-6](file://skills/file/replace4filename/__init__.py#L1-L6)
- [skills/file/file_name_insert_content/__init__.py:1-6](file://skills/file/file_name_insert_content/__init__.py#L1-L6)
- [skills/file/search_specify_type_file/__init__.py:1-6](file://skills/file/search_specify_type_file/__init__.py#L1-L6)
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [skills/file/group_by_name/__init__.py:1-6](file://skills/file/group_by_name/__init__.py#L1-L6)

章节来源
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)

## 性能考虑
- 批量重命名
  - 优先使用 suffix 过滤，缩小处理范围。
  - 分批次处理大目录，避免一次性加载过多路径。
- 文件搜索
  - 使用 get_files 的 level 参数限制递归深度。
  - 仅在必要时启用 sub=True，以减少IO开销。
- 内存与I/O
  - 尽量流式处理文件内容（如内容搜索场景），避免将整个文件读入内存。
  - 对超大目录，建议先统计规模，再选择合适的策略（分批/增量）。

[本节为通用指导，无需特定文件引用]

## 故障排除指南
- 常见错误类型
  - 权限错误：访问或写入权限不足。
  - 文件占用：文件正被其他进程打开。
  - 路径错误：无效路径或路径过长（Windows）。
  - 磁盘空间不足：无法写入或移动文件。
  - 编码错误：文本文件编码不一致导致读取失败。
- 排查步骤
  - 检查目标路径是否存在且可读/可写。
  - 确认是否有杀毒软件或云盘同步工具锁定文件。
  - 在测试目录先行验证，再扩展至生产目录。
  - 查看日志或异常信息，定位具体失败文件。

章节来源

## 结论
文件管理API提供了稳定、易用的批量重命名、文件搜索、列表获取与分组整理能力。通过合理的参数配置与路径处理策略，可在多平台上安全高效地完成文件组织与预处理任务。建议在生产环境中遵循最小权限原则，先预览后执行，并结合 get_files 进行白名单式处理，以降低风险并提升性能。

[本节为总结性内容，无需特定文件引用]

## 附录
- 其他常用 API
  - `batch_rename_by_excel(excel_path, folder_path, old_name_column='原文件名', new_name_column='新文件名', sheet_name=None, dry_run=False) -> dict`：按 Excel 映射批量重命名文件
  - `output_file_list_to_excel(dir_path)`：把目录下的文件清单写入 Excel
  - `file_name_add_prefix(file_path, prefix_content)` / `file_name_add_postfix(file_path, postfix_content)`：批量添加文件名前缀 / 后缀
  - `add_line_by_type(add_line_dict, file_path, file_type='.py', output_path=r'add_line')`：按文件类型批量追加内容
- 跨平台路径处理
  - 使用 os.path 与 pathlib.Path 自动适配不同操作系统的路径分隔符、大小写敏感性与长路径限制。
  - Windows 下必要时使用扩展路径前缀以避免路径长度限制。
- 与其他模块集成
  - 常作为 poexcel/poword 的前置步骤，用于标准化文件名与定位目标文件。

章节来源
- [.qoder/repowiki/en/content/Core Modules Reference/File Management (pofile).md:180-187](file://.qoder/repowiki/en/content/Core Modules Reference/File Management (pofile).md#L180-L187)
- [.qoder/repowiki/en/content/Core Modules Reference/File Management (pofile).md:192-225](file://.qoder/repowiki/en/content/Core Modules Reference/File Management (pofile).md#L192-L225)