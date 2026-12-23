# Skill开发指南

<cite>
**本文引用的文件**   
- [skills/README.md](file://skills/README.md)
- [skills/__init__.py](file://skills/__init__.py)
- [skills/excel/__init__.py](file://skills/excel/__init__.py)
- [skills/file/__init__.py](file://skills/file/__init__.py)
- [skills/pdf/__init__.py](file://skills/pdf/__init__.py)
- [skills/excel/fake2excel/__init__.py](file://skills/excel/fake2excel/__init__.py)
- [skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- [skills/pdf/add_watermark/__init__.py](file://skills/pdf/add_watermark/__init__.py)
- [skills/pdf/add_watermark/SKILL.md](file://skills/pdf/add_watermark/SKILL.md)
- [tests/test_code/test_skills_imports.py](file://tests/test_code/test_skills_imports.py)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本指南面向希望为 python-office 贡献或扩展 Skills 的开发者，系统性说明：
- SKILL.md 文档规范与字段约定
- YAML Front Matter 的结构与用途
- __init__.py 接口暴露方式与注册机制
- Skill 目录结构与命名约定
- 参数验证、错误处理、日志记录等开发规范
- 从零开始创建新 Skill 的完整教程（含代码模板、测试方法、文档编写）
- Skill 的注册机制、导入方式和 AI 工具识别规则
- 最佳实践、性能优化建议与常见问题解决方案

## 项目结构
Skills 采用“分类目录 + 功能子目录”的组织方式。每个 Skill 是一个独立子目录，包含：
- SKILL.md：Skill 的详细说明文档，供人类阅读和 AI 工具识别
- __init__.py：对外暴露函数，支持 from skills.<category> import <skill_name>

```mermaid
graph TB
A["skills 根目录"] --> B["excel 分类"]
A --> C["file 分类"]
A --> D["pdf 分类"]
B --> B1["fake2excel 子目录<br/>SKILL.md + __init__.py"]
C --> C1["replace4filename 子目录<br/>SKILL.md + __init__.py"]
D --> D1["add_watermark 子目录<br/>SKILL.md + __init__.py"]
```

图表来源
- [skills/README.md:259-271](file://skills/README.md#L259-L271)

章节来源
- [skills/README.md:259-271](file://skills/README.md#L259-L271)

## 核心组件
- SKILL.md：描述 Skill 的功能、参数、返回值、示例、注意事项，并包含 YAML Front Matter（name、description），用于 AI 工具识别触发条件与意图匹配。
- __init__.py：在每个 Skill 子目录中暴露具体函数；在分类目录下汇总导出，并提供 __all__ 列表，便于统一管理与测试校验。
- 分类入口：如 skills/excel/__init__.py、skills/file/__init__.py、skills/pdf/__init__.py，负责将各子 Skill 函数集中再导出，形成稳定的公共 API 表面。

章节来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/file/__init__.py:1-26](file://skills/file/__init__.py#L1-L26)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 架构总览
Skills 层是对 office.api 业务实现的薄封装，提供独立导入能力与标准化文档。AI 工具通过读取 SKILL.md 中的 name、description 以及参数说明来识别用户意图并调用对应 Skill。

```mermaid
graph TB
subgraph "应用侧"
U["用户代码"]
T["测试用例"]
end
subgraph "Skills 层"
CatExcel["skills.excel"]
CatFile["skills.file"]
CatPdf["skills.pdf"]
S1["fake2excel"]
S2["add_watermark"]
end
subgraph "API 实现层"
ApiExcel["office.api.excel"]
ApiPdf["office.api.pdf"]
end
U --> CatExcel
U --> CatFile
U --> CatPdf
CatExcel --> S1
CatPdf --> S2
S1 --> ApiExcel
S2 --> ApiPdf
T --> CatExcel
T --> CatPdf
```

图表来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/pdf/add_watermark/__init__.py:1-6](file://skills/pdf/add_watermark/__init__.py#L1-L6)
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 详细组件分析

### SKILL.md 文档规范
SKILL.md 是 AI 工具识别与调用的关键元数据载体，应包含：
- YAML Front Matter
  - name：Skill 名称，需与目录名一致
  - description：触发描述，说明何时调用该 Skill
- 正文内容
  - 功能描述：用途与适用场景
  - 所属分类：目录路径
  - 调用方式：标准导入与调用示例
  - 参数说明：参数名、类型、是否必填、默认值、含义
  - 返回值：返回类型与含义
  - 使用示例：可直接运行的示例
  - 原始函数：对应的 office.api 函数名

```mermaid
flowchart TD
Start(["打开 SKILL.md"]) --> FM["解析 YAML Front Matter<br/>name / description"]
FM --> Body["解析正文段落<br/>功能/参数/返回值/示例"]
Body --> Validate{"字段齐全且语义清晰？"}
Validate --> |否| Fix["补充缺失字段或修正描述"]
Validate --> |是| Done(["完成文档规范"])
```

图表来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/pdf/add_watermark/SKILL.md:1-44](file://skills/pdf/add_watermark/SKILL.md#L1-L44)

### __init__.py 接口暴露与注册机制
- 每个 Skill 子目录的 __init__.py 仅暴露一个函数，并通过 __all__ 声明公开接口。
- 分类目录的 __init__.py 汇总导入所有子 Skill 函数，并再次通过 __all__ 暴露，形成稳定的公共 API 表面。
- 测试用例会动态检查每个分类模块是否存在 __all__，且其中所有对象均为可调用函数。

```mermaid
sequenceDiagram
participant User as "用户代码"
participant Cat as "分类 __init__.py"
participant Skill as "Skill __init__.py"
participant API as "office.api.*"
User->>Cat : from skills.<category> import func
Cat->>Skill : 从子目录导入 func
Skill->>API : 调用实际业务函数
API-->>Skill : 返回结果
Skill-->>Cat : 暴露 func
Cat-->>User : 返回 func
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [tests/test_code/test_skills_imports.py:26-36](file://tests/test_code/test_skills_imports.py#L26-L36)

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/file/__init__.py:1-26](file://skills/file/__init__.py#L1-L26)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)
- [tests/test_code/test_skills_imports.py:1-41](file://tests/test_code/test_skills_imports.py#L1-L41)

### 导入方式与 AI 工具识别规则
- 导入方式
  - 直接导入函数：from skills.<category> import <skill_name>
  - 导入子模块并重命名：from skills.<category> import <skill_name> as alias
- AI 工具识别
  - 通过读取 SKILL.md 的 name 与 description 进行意图匹配
  - 根据参数说明与示例推断调用方式

章节来源
- [skills/README.md:26-40](file://skills/README.md#L26-L40)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)

### 从零开始创建新 Skill 的完整教程
步骤概览：
1. 在 skills/<category>/ 下创建子目录
2. 编写 __init__.py 暴露接口，并在分类 __init__.py 中汇总导出
3. 编写 SKILL.md 文档，包含 YAML Front Matter 与正文规范
4. 在 office/api/ 中添加或复用 API 函数（若已有则无需新增）
5. 在 examples/ 中添加使用示例
6. 更新 skills/README.md 索引
7. 提交 PR

```mermaid
flowchart TD
A["创建目录 skills/<category>/<skill_name>/"] --> B["编写 __init__.py 暴露接口"]
B --> C["编写 SKILL.md 文档"]
C --> D["在 office/api/ 中添加或复用 API 函数"]
D --> E["在 examples/ 中添加使用示例"]
E --> F["更新 skills/README.md 索引"]
F --> G["提交 PR"]
```

图表来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-139](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L139)

### 代码模板与最小可用示例
- 子目录 __init__.py 模板
  - 仅导入并暴露一个函数，同时定义 __all__
- SKILL.md 模板
  - YAML Front Matter：name、description
  - 正文：功能描述、所属分类、调用方式、参数说明、返回值、使用示例、原始函数

章节来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)

### 测试方法与验收清单
- 分类导入回归测试
  - 检查每个分类模块均可导入
  - 检查每个分类模块存在 __all__
  - 检查 __all__ 中的所有对象均为可调用函数
- 建议补充
  - 针对新 Skill 的单元测试：覆盖正常路径、边界条件与异常分支
  - 文档校验：确保 SKILL.md 字段齐全、示例可运行

章节来源
- [tests/test_code/test_skills_imports.py:1-41](file://tests/test_code/test_skills_imports.py#L1-L41)

## 依赖分析
- 耦合关系
  - Skills 层对 office.api 存在单向依赖，保持薄封装职责
  - 分类 __init__.py 聚合子 Skill，降低上层调用复杂度
- 外部依赖
  - 部分 Skill 依赖第三方库（如 PDF、OCR、图像处理等），需在 SKILL.md 中注明平台限制与依赖要求
- 潜在循环依赖
  - 当前结构以扁平分类+子目录为主，未见明显循环依赖风险

```mermaid
graph LR
Skills["skills.*"] --> API["office.api.*"]
Cat["分类 __init__.py"] --> Sub["子 Skill __init__.py"]
Sub --> API
```

图表来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)

章节来源
- [skills/excel/__init__.py:1-30](file://skills/excel/__init__.py#L1-L30)
- [skills/file/__init__.py:1-26](file://skills/file/__init__.py#L1-L26)
- [skills/pdf/__init__.py:1-32](file://skills/pdf/__init__.py#L1-L32)

## 性能考虑
- 延迟加载
  - 分类 __init__.py 中按需导入，避免一次性加载全部依赖
- I/O 与并发
  - 批量文件处理建议使用分块与进度反馈，避免长时间阻塞
- 资源管理
  - 大文件处理注意内存占用，及时释放临时文件与句柄
- 依赖安装
  - 可选依赖仅在需要时安装，减少冷启动开销

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
常见问题与解决思路：
- Skill 导入失败
  - 确认已安装对应子库（如 popdf、poimage 等）
  - 检查分类 __init__.py 是否正确汇总导出
- Windows 专用 Skill 不可用
  - wechat、word、ppt 分类下的 Skill 仅在 Windows 上可用
- Skill 与 office API 的关系
  - Skill 是 office API 的薄封装，两者功能等价；Skill 额外提供独立导入与 SKILL.md 文档
- AI 工具无法识别 Skill
  - 检查 SKILL.md 的 name 与 description 是否准确描述触发条件
  - 确保参数说明与示例一致

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-150](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L150)

## 结论
通过标准化的 SKILL.md 文档与统一的 __init__.py 暴露方式，python-office 的 Skills 体系实现了：
- 清晰的目录结构与命名约定
- 稳定的公共 API 表面与可测试性
- AI 工具可自动识别与调用的结构化文档
遵循本指南进行 Skill 开发与维护，可显著提升可维护性与协作效率。

[本节为总结性内容，不直接分析具体文件]

## 附录
- 快速参考
  - 目录结构：skills/<category>/<skill_name>/SKILL.md + __init__.py
  - 导入方式：from skills.<category> import <skill_name>
  - 文档字段：name、description、功能描述、参数说明、返回值、示例、原始函数
- 相关文档
  - Skills 总索引与使用说明见 skills/README.md
  - Skills 系统与添加流程见 .qoder/repowiki/zh/content/Skills系统.md

章节来源
- [skills/README.md:1-40](file://skills/README.md#L1-L40)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-150](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L150)