# 测试API功能

<cite>
**本文引用的文件**   
- [office/api/testApi/ruiming.py](file://office/api/testApi/ruiming.py)
- [office/core/TestTypes/RuimingType.py](file://office/core/TestTypes/RuimingType.py)
- [skills/ruiming/screen_unmarked_image/__init__.py](file://skills/ruiming/screen_unmarked_image/__init__.py)
- [skills/ruiming/change_label_in_xml/__init__.py](file://skills/ruiming/change_label_in_xml/__init__.py)
- [skills/ruiming/screen_without_label_json_file/__init__.py](file://skills/ruiming/screen_without_label_json_file/__init__.py)
- [examples/poruiming/测试API功能演示.py](file://examples/poruiming/测试API功能演示.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与可扩展性](#性能与可扩展性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：使用示例与最佳实践](#附录使用示例与最佳实践)

## 简介
本章节介绍 Python-Office 的“测试API”模块，聚焦三个用于机器学习数据标注与质量检查的技能：
- screen_unmarked_image（筛选未标注图片）
- change_label_in_xml（批量修改XML标签）
- screen_without_label_json_file（筛选无标签JSON文件）

这些能力面向图像标注、数据集清洗与自动化质检场景，提供简洁的API入口，便于在脚本或工程中直接调用。

## 项目结构
围绕测试API的相关代码主要分布在以下位置：
- API暴露层：office/api/testApi/ruiming.py
- 核心实现：office/core/TestTypes/RuimingType.py
- Skills封装：skills/ruiming/*（每个技能一个子包）
- 示例脚本：examples/poruiming/测试API功能演示.py

```mermaid
graph TB
A["示例脚本<br/>examples/poruiming/测试API功能演示.py"] --> B["Skills封装<br/>skills/ruiming/*"]
B --> C["API暴露层<br/>office/api/testApi/ruiming.py"]
C --> D["核心实现类<br/>office/core/TestTypes/RuimingType.py"]
```

图表来源
- [examples/poruiming/测试API功能演示.py:1-158](file://examples/poruiming/测试API功能演示.py#L1-L158)
- [skills/ruiming/screen_unmarked_image/__init__.py:1-6](file://skills/ruiming/screen_unmarked_image/__init__.py#L1-L6)
- [skills/ruiming/change_label_in_xml/__init__.py:1-6](file://skills/ruiming/change_label_in_xml/__init__.py#L1-L6)
- [skills/ruiming/screen_without_label_json_file/__init__.py:1-6](file://skills/ruiming/screen_without_label_json_file/__init__.py#L1-L6)
- [office/api/testApi/ruiming.py:1-19](file://office/api/testApi/ruiming.py#L1-L19)
- [office/core/TestTypes/RuimingType.py:1-92](file://office/core/TestTypes/RuimingType.py#L1-L92)

章节来源
- [office/api/testApi/ruiming.py:1-19](file://office/api/testApi/ruiming.py#L1-L19)
- [office/core/TestTypes/RuimingType.py:1-92](file://office/core/TestTypes/RuimingType.py#L1-L92)
- [examples/poruiming/测试API功能演示.py:1-158](file://examples/poruiming/测试API功能演示.py#L1-L158)

## 核心组件
- MainRuiming：核心业务逻辑类，包含三项能力的具体实现。
- ruiming.py：对外暴露的函数式API，内部委托给 MainRuiming 实例。
- skills/ruiming/*：以Skill形式对API进行再封装，便于按功能模块导入。

章节来源
- [office/core/TestTypes/RuimingType.py:7-92](file://office/core/TestTypes/RuimingType.py#L7-L92)
- [office/api/testApi/ruiming.py:1-19](file://office/api/testApi/ruiming.py#L1-L19)
- [skills/ruiming/screen_unmarked_image/__init__.py:1-6](file://skills/ruiming/screen_unmarked_image/__init__.py#L1-L6)
- [skills/ruiming/change_label_in_xml/__init__.py:1-6](file://skills/ruiming/change_label_in_xml/__init__.py#L1-L6)
- [skills/ruiming/screen_without_label_json_file/__init__.py:1-6](file://skills/ruiming/screen_without_label_json_file/__init__.py#L1-L6)

## 架构总览
测试API采用“示例 → Skills → API层 → 核心实现”的分层结构，职责清晰、耦合度低。

```mermaid
sequenceDiagram
participant Demo as "示例脚本"
participant Skill as "Skills封装"
participant API as "API暴露层"
participant Core as "核心实现(MainRuiming)"
Demo->>Skill : 调用screen_unmarked_image(...)
Skill->>API : 转发至office.api.testApi.ruiming.screen_unmarked_image(...)
API->>Core : 调用MainRuiming.screen_unmarked_image(...)
Core-->>API : 返回结果(移动文件/打印提示)
API-->>Skill : 返回
Skill-->>Demo : 返回
Note over Core : 其他两个能力遵循相同调用链
```

图表来源
- [examples/poruiming/测试API功能演示.py:94-132](file://examples/poruiming/测试API功能演示.py#L94-L132)
- [skills/ruiming/screen_unmarked_image/__init__.py:1-6](file://skills/ruiming/screen_unmarked_image/__init__.py#L1-L6)
- [office/api/testApi/ruiming.py:1-19](file://office/api/testApi/ruiming.py#L1-L19)
- [office/core/TestTypes/RuimingType.py:20-49](file://office/core/TestTypes/RuimingType.py#L20-L49)

## 详细组件分析

### 组件A：筛选未标注图片（screen_unmarked_image）
- 功能说明
  - 扫描指定目录下的图片与对应标注文件（默认图片后缀 .jpg，标注后缀 .xml）。
  - 将没有对应标注文件的图片移动到“未标注图片”子目录。
- 关键参数
  - dir_path：待处理目录路径
  - image_name_extension：图片后缀，默认“.jpg”
  - marked_file_name_extension：标注后缀，默认“.xml”
- 行为要点
  - 若目标子目录已存在且非空，会终止并提示检查。
  - 通过集合差集计算未标注图片名，然后批量移动。
- 复杂度
  - 时间复杂度 O(N)，N为目录下文件数；空间复杂度 O(K)，K为不同文件名数量。
- 错误处理
  - 路径不存在时输出提示信息。
  - 目标目录非空时直接退出并提示。

```mermaid
flowchart TD
Start(["进入screen_unmarked_image"]) --> Resolve["解析并校验目录路径"]
Resolve --> CheckDir{"目录有效?"}
CheckDir --> |否| PrintErr["输出路径错误提示"] --> End(["结束"])
CheckDir --> |是| MakeDir["创建'未标注图片'子目录(非空则退出)"]
MakeDir --> Scan["遍历目录收集图片名与标注名集合"]
Scan --> Diff["计算未标注图片名(集合差集)"]
Diff --> Move["逐个移动未标注图片到子目录"]
Move --> Done["输出完成提示"] --> End
```

图表来源
- [office/core/TestTypes/RuimingType.py:20-49](file://office/core/TestTypes/RuimingType.py#L20-L49)

章节来源
- [office/core/TestTypes/RuimingType.py:20-49](file://office/core/TestTypes/RuimingType.py#L20-L49)
- [office/api/testApi/ruiming.py:8-10](file://office/api/testApi/ruiming.py#L8-L10)
- [skills/ruiming/screen_unmarked_image/__init__.py:1-6](file://skills/ruiming/screen_unmarked_image/__init__.py#L1-L6)

### 组件B：批量修改XML标签（change_label_in_xml）
- 功能说明
  - 遍历目录中所有XML文件，查找 object/name 节点文本等于旧标签的元素，替换为新标签后写回。
- 关键参数
  - dir_path：待处理目录路径
  - old_label：需要替换的旧标签
  - new_label：新标签
- 行为要点
  - 仅处理后缀为.xml的文件。
  - 使用ElementTree解析与序列化，保持UTF-8编码。
- 复杂度
  - 时间复杂度 O(M + S)，M为XML文件数，S为各文件中object/name节点总数。
- 错误处理
  - 路径无效时输出提示信息。

```mermaid
flowchart TD
Start(["进入change_label_in_xml"]) --> Resolve["解析并校验目录路径"]
Resolve --> CheckDir{"目录有效?"}
CheckDir --> |否| PrintErr["输出路径错误提示"] --> End(["结束"])
CheckDir --> |是| ListFiles["列出目录下所有文件"]
ListFiles --> ForXml{"是否为.xml文件?"}
ForXml --> |否| NextFile["下一个文件"] --> ListFiles
ForXml --> |是| Parse["解析XML并获取根节点"]
Parse --> Find["定位./object/name节点列表"]
Find --> Replace{"文本是否等于旧标签?"}
Replace --> |是| SetText["设置为新标签"] --> WriteBack["写回XML(UTF-8)"] --> NextFile
Replace --> |否| WriteBack --> NextFile
WriteBack --> End
```

图表来源
- [office/core/TestTypes/RuimingType.py:51-72](file://office/core/TestTypes/RuimingType.py#L51-L72)

章节来源
- [office/core/TestTypes/RuimingType.py:51-72](file://office/core/TestTypes/RuimingType.py#L51-L72)
- [office/api/testApi/ruiming.py:13-14](file://office/api/testApi/ruiming.py#L13-L14)
- [skills/ruiming/change_label_in_xml/__init__.py:1-6](file://skills/ruiming/change_label_in_xml/__init__.py#L1-L6)

### 组件C：筛选无标签JSON文件（screen_without_label_json_file）
- 功能说明
  - 扫描目录中的.json文件，若其shapes字段为空数组，则移动到“无标签json文件”子目录。
- 关键参数
  - dir_path：待处理目录路径
- 行为要点
  - 若目标子目录已存在且非空，会终止并提示检查。
  - 读取JSON并判断 shapes == []。
- 复杂度
  - 时间复杂度 O(N + T)，N为文件数，T为JSON内容大小（解析开销）。
- 错误处理
  - 路径无效时输出提示信息。

```mermaid
flowchart TD
Start(["进入screen_without_label_json_file"]) --> Resolve["解析并校验目录路径"]
Resolve --> CheckDir{"目录有效?"}
CheckDir --> |否| PrintErr["输出路径错误提示"] --> End(["结束"])
CheckDir --> |是| MakeDir["创建'无标签json文件'子目录(非空则退出)"]
MakeDir --> Scan["遍历目录"]
Scan --> IsJson{"是否为.json文件?"}
IsJson --> |否| Next["下一个文件"] --> Scan
IsJson --> |是| Load["加载JSON"]
Load --> CheckShapes{"shapes是否为空数组?"}
CheckShapes --> |是| Move["移动到'无标签json文件'目录"] --> Next
CheckShapes --> |否| Next
Move --> End
```

图表来源
- [office/core/TestTypes/RuimingType.py:74-91](file://office/core/TestTypes/RuimingType.py#L74-L91)

章节来源
- [office/core/TestTypes/RuimingType.py:74-91](file://office/core/TestTypes/RuimingType.py#L74-L91)
- [office/api/testApi/ruiming.py:18-19](file://office/api/testApi/ruiming.py#L18-L19)
- [skills/ruiming/screen_without_label_json_file/__init__.py:1-6](file://skills/ruiming/screen_without_label_json_file/__init__.py#L1-L6)

## 依赖关系分析
- 模块间依赖
  - examples/poruiming/测试API功能演示.py 通过 office.ruiming.* 调用API。
  - skills/ruiming/* 分别从 office.api.testApi.ruiming 导入对应函数。
  - office.api.testApi.ruiming 实例化 MainRuiming 并转发调用。
  - MainRuiming 依赖 pathlib、shutil、xml.etree.ElementTree、json。

```mermaid
graph LR
Demo["示例脚本<br/>examples/poruiming/测试API功能演示.py"] --> SkillA["skills/ruiming/screen_unmarked_image"]
Demo --> SkillB["skills/ruiming/change_label_in_xml"]
Demo --> SkillC["skills/ruiming/screen_without_label_json_file"]
SkillA --> API["office/api/testApi/ruiming.py"]
SkillB --> API
SkillC --> API
API --> Core["office/core/TestTypes/RuimingType.py"]
```

图表来源
- [examples/poruiming/测试API功能演示.py:1-158](file://examples/poruiming/测试API功能演示.py#L1-L158)
- [skills/ruiming/screen_unmarked_image/__init__.py:1-6](file://skills/ruiming/screen_unmarked_image/__init__.py#L1-L6)
- [skills/ruiming/change_label_in_xml/__init__.py:1-6](file://skills/ruiming/change_label_in_xml/__init__.py#L1-L6)
- [skills/ruiming/screen_without_label_json_file/__init__.py:1-6](file://skills/ruiming/screen_without_label_json_file/__init__.py#L1-L6)
- [office/api/testApi/ruiming.py:1-19](file://office/api/testApi/ruiming.py#L1-L19)
- [office/core/TestTypes/RuimingType.py:1-92](file://office/core/TestTypes/RuimingType.py#L1-L92)

章节来源
- [office/api/testApi/ruiming.py:1-19](file://office/api/testApi/ruiming.py#L1-L19)
- [office/core/TestTypes/RuimingType.py:1-92](file://office/core/TestTypes/RuimingType.py#L1-L92)

## 性能与可扩展性
- 性能特征
  - 三者均为I/O密集型操作，整体线性于输入规模。
  - XML解析与JSON解析为CPU与内存消耗点，建议在大文件场景下分批处理。
- 可扩展建议
  - 支持更多图片/标注后缀（如.png/.jpeg等），可在API层增加扩展参数。
  - 对大目录可引入并行遍历与分片写入，提升吞吐。
  - 对XML/JSON结构更复杂的场景，可增加schema校验与容错策略。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 常见错误与处理
  - 路径无效：当传入目录不存在时，会输出路径错误提示。请检查dir_path是否正确。
  - 目标目录非空：若“未标注图片”或“无标签json文件”子目录已存在且非空，程序会终止并提示检查。请先清空或更换目录。
  - JSON结构异常：若JSON不包含shapes字段或类型不符，可能抛出异常。建议在调用前确保JSON符合预期结构。
  - XML节点缺失：若XML中不存在./object/name节点，不会报错但也不会替换。请确认XML结构与命名空间。
- 调试建议
  - 先在小目录验证，再扩展到生产目录。
  - 备份原始数据，避免误移动或覆盖。
  - 结合日志输出观察中间状态（例如统计未标注图片数量、被替换标签数量）。

章节来源
- [office/core/TestTypes/RuimingType.py:17-18](file://office/core/TestTypes/RuimingType.py#L17-L18)
- [office/core/TestTypes/RuimingType.py:48-49](file://office/core/TestTypes/RuimingType.py#L48-L49)
- [office/core/TestTypes/RuimingType.py:71-72](file://office/core/TestTypes/RuimingType.py#L71-L72)
- [office/core/TestTypes/RuimingType.py:90-91](file://office/core/TestTypes/RuimingType.py#L90-L91)

## 结论
测试API模块以清晰的层次结构提供了三类实用的数据标注与质检能力。通过统一的API暴露与核心实现分离，既保证了易用性，也便于后续扩展与维护。在实际项目中，建议结合示例脚本快速上手，并根据业务需求定制参数与流程。

[本节为总结性内容，不直接分析具体文件]

## 附录：使用示例与最佳实践
- 快速开始
  - 参考示例脚本，创建测试目录与样例文件，依次调用三个API，观察输出与文件移动结果。
- 调用方式
  - 通过 office.ruiming.screen_unmarked_image(dir_path=...)
  - 通过 office.ruiming.change_label_in_xml(dir_path=..., old_label=..., new_label=...)
  - 通过 office.ruiming.screen_without_label_json_file(dir_path=...)
- 最佳实践
  - 预处理：统一图片与标注命名规范（如 image.jpg 对应 image.xml）。
  - 安全操作：在执行前备份数据，或使用只读模式验证后再执行移动/改写。
  - 批量化：将多个目录作为任务队列，串行或并行调度API调用。
  - 监控与审计：记录每次调用的目录、文件数量、变更统计，便于回溯。

章节来源
- [examples/poruiming/测试API功能演示.py:15-158](file://examples/poruiming/测试API功能演示.py#L15-L158)