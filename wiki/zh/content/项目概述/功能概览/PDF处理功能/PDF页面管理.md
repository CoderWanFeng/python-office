# PDF页面管理

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [skills/pdf/split4pdf/__init__.py](file://skills/pdf/split4pdf/__init__.py)
- [skills/pdf/del4pdf/__init__.py](file://skills/pdf/del4pdf/__init__.py)
- [skills/pdf/split4pdf/SKILL.md](file://skills/pdf/split4pdf/SKILL.md)
- [skills/pdf/del4pdf/SKILL.md](file://skills/pdf/del4pdf/SKILL.md)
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

## 简介
本文件聚焦于PDF页面管理的两个核心技能：split4pdf（PDF拆分）与del4pdf（删除页面）。文档从调用入口、参数语义、页面选择规则、拆分策略、批量处理模式到性能优化与常见问题进行系统化说明，帮助读者快速掌握并高效使用。

## 项目结构
- skills层提供面向用户的Skill封装，便于统一导入与使用。
- api层作为对外API门面，负责参数校验、默认值处理与底层库调用。
- 实际PDF操作由外部库popdf实现，本仓库通过api层进行统一封装。

```mermaid
graph TB
subgraph "Skills层"
S1["skills/pdf/split4pdf"]
S2["skills/pdf/del4pdf"]
end
subgraph "API层"
A1["office.api.pdf.split4pdf"]
A2["office.api.pdf.del4pdf"]
end
subgraph "底层库"
L1["popdf"]
end
S1 --> A1
S2 --> A2
A1 --> L1
A2 --> L1
```

图表来源
- [skills/pdf/split4pdf/__init__.py:1-6](file://skills/pdf/split4pdf/__init__.py#L1-L6)
- [skills/pdf/del4pdf/__init__.py:1-6](file://skills/pdf/del4pdf/__init__.py#L1-L6)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

章节来源
- [skills/pdf/split4pdf/SKILL.md:1-59](file://skills/pdf/split4pdf/SKILL.md#L1-L59)
- [skills/pdf/del4pdf/SKILL.md:1-57](file://skills/pdf/del4pdf/SKILL.md#L1-L57)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

## 核心组件
- split4pdf：按页码范围从源PDF中抽取指定区间生成新PDF。
- del4pdf：从源PDF中删除指定的页码集合，输出剩余页面组成的新PDF。

两者均通过skills层暴露统一接口，并在api层完成参数处理与底层调用。

章节来源
- [skills/pdf/split4pdf/__init__.py:1-6](file://skills/pdf/split4pdf/__init__.py#L1-L6)
- [skills/pdf/del4pdf/__init__.py:1-6](file://skills/pdf/del4pdf/__init__.py#L1-L6)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

## 架构总览
以下序列图展示从用户调用到最终落盘的完整流程。

```mermaid
sequenceDiagram
participant U as "用户代码"
participant SK as "skills.pdf.split4pdf / del4pdf"
participant API as "office.api.pdf"
participant POP as "popdf"
U->>SK : 调用 split4pdf / del4pdf
SK->>API : 转发至 office.api.pdf
API->>POP : 执行具体PDF操作
POP-->>API : 返回结果/无返回值
API-->>SK : 返回None
SK-->>U : 返回None
```

图表来源
- [skills/pdf/split4pdf/__init__.py:1-6](file://skills/pdf/split4pdf/__init__.py#L1-L6)
- [skills/pdf/del4pdf/__init__.py:1-6](file://skills/pdf/del4pdf/__init__.py#L1-L6)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

## 详细组件分析

### split4pdf（PDF拆分）
- 功能目标：根据起始页与结束页，将源PDF的指定区间抽取为新的PDF文件。
- 关键参数
  - input_file：输入PDF路径
  - output_file：输出PDF路径；未提供时采用默认路径
  - from_page：起始页码；-1表示从第一页开始
  - to_page：结束页码；-1表示到最后一页结束
- 行为要点
  - 当output_file未传入时，函数内部会设置默认输出路径
  - 最终调用底层popdf.split4pdf完成读取与写入

```mermaid
flowchart TD
Start(["进入 split4pdf"]) --> CheckOut["检查 output_file 是否为空"]
CheckOut --> |为空| SetDefault["设置默认输出路径"]
CheckOut --> |非空| CallPopdf["调用 popdf.split4pdf"]
SetDefault --> CallPopdf
CallPopdf --> End(["返回 None"])
```

图表来源
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)

章节来源
- [skills/pdf/split4pdf/SKILL.md:1-59](file://skills/pdf/split4pdf/SKILL.md#L1-L59)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)

#### 页面选择规则与拆分策略
- 页码范围选择
  - from_page与to_page共同决定抽取区间
  - -1作为边界占位符，分别表示“首尾”
- 拆分策略
  - 基于页码区间直接抽取，不改变原PDF内容
  - 输出为新PDF，保留原始页面的结构与内容

注意：具体区间计算与边界处理逻辑在底层popdf实现中，本仓库API层仅做参数透传与默认值处理。

### del4pdf（删除页面）
- 功能目标：删除指定页码集合，输出剩余页面组成的新PDF。
- 关键参数
  - input_file：输入PDF路径
  - output_file：输出PDF路径
  - page_nums：要删除的页码列表
- 行为要点
  - 直接调用底层popdf.del4pdf完成删除与写出

```mermaid
flowchart TD
Start(["进入 del4pdf"]) --> CallPopdf["调用 popdf.del4pdf"]
CallPopdf --> End(["返回 None"])
```

图表来源
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

章节来源
- [skills/pdf/del4pdf/SKILL.md:1-57](file://skills/pdf/del4pdf/SKILL.md#L1-L57)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

#### 页面选择规则与删除策略
- 页码列表page_nums用于精确排除指定页
- 删除策略：构建不包含被删页的新PDF，其余页面顺序保持不变

注意：具体遍历与过滤逻辑在底层popdf实现中，本仓库API层仅做参数透传。

## 依赖关系分析
- Skills层对API层的依赖：skills/pdf/split4pdf与skills/pdf/del4pdf分别from office.api.pdf导入对应函数，作为统一入口。
- API层对底层库的依赖：office.api.pdf直接调用popdf提供的split4pdf与del4pdf能力。

```mermaid
graph LR
SKS["skills/pdf/split4pdf/__init__.py"] --> API["office.api.pdf.split4pdf"]
SKD["skills/pdf/del4pdf/__init__.py"] --> API
API --> POP["popdf"]
```

图表来源
- [skills/pdf/split4pdf/__init__.py:1-6](file://skills/pdf/split4pdf/__init__.py#L1-L6)
- [skills/pdf/del4pdf/__init__.py:1-6](file://skills/pdf/del4pdf/__init__.py#L1-L6)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

章节来源
- [skills/pdf/split4pdf/__init__.py:1-6](file://skills/pdf/split4pdf/__init__.py#L1-L6)
- [skills/pdf/del4pdf/__init__.py:1-6](file://skills/pdf/del4pdf/__init__.py#L1-L6)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)

## 性能与优化建议
- I/O路径优化
  - 尽量使用绝对路径，避免相对路径在不同工作目录下产生歧义
  - 合理组织输出目录，减少磁盘碎片与权限问题
- 内存与并发
  - 大文件拆分/删除属于I/O密集型任务，建议在批处理时使用进程级并行（如多进程），避免单线程阻塞
  - 控制并发度，结合CPU核数与磁盘吞吐进行调优
- 参数预校验
  - 在业务侧预先校验from_page/to_page/page_nums的有效性，减少无效调用带来的开销
- 缓存与复用
  - 若多次对同一源文件进行不同区间的拆分，可考虑在应用层缓存已读入的页面索引或中间结果（需自行实现）

[本节为通用指导，不涉及具体文件分析]

## 故障排查指南
- 常见错误与定位
  - 输入文件不存在：检查input_file路径是否正确、是否具备读取权限
  - 输出路径不可写：检查output_file所在目录是否存在且具备写入权限
  - 页码越界：确保from_page、to_page、page_nums在有效范围内
- 调试建议
  - 打印或记录关键参数（input_file、output_file、from_page、to_page、page_nums）
  - 先在小样本PDF上验证逻辑，再扩展到大批量文件
  - 关注底层popdf抛出的异常信息，以便快速定位问题

[本节为通用指导，不涉及具体文件分析]

## 结论
split4pdf与del4pdf提供了简洁稳定的PDF页面管理能力。通过skills层统一入口与api层参数处理，用户只需关注页码选择与输出路径即可完成任务。对于大规模场景，建议结合进程级并行与严格的参数预校验，以获得更好的性能与稳定性。