# Skill开发指南

<cite>
**本文引用的文件**   
- [skills/README.md](file://skills/README.md)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md)
- [skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- [skills/excel/fake2excel/__init__.py](file://skills/excel/fake2excel/__init__.py)
- [skills/file/get_files/SKILL.md](file://skills/file/get_files/SKILL.md)
- [skills/file/get_files/__init__.py](file://skills/file/get_files/__init__.py)
- [skills/ocr/VatInvoiceOCR2Excel/SKILL.md](file://skills/ocr/VatInvoiceOCR2Excel/SKILL.md)
- [skills/ocr/VatInvoiceOCR2Excel/__init__.py](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/file.py](file://office/api/file.py)
- [office/api/ocr.py](file://office/api/ocr.py)
- [tests/test_code/test_skills_imports.py](file://tests/test_code/test_skills_imports.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本指南面向希望从零开始开发并发布 python-office Skills 的开发者。内容覆盖：
- 从创建第一个 Skill 到发布上线的全流程
- SKILL.md 文档规范与字段定义
- 标准 Skill 模板（__init__.py 函数签名、参数校验、错误处理、日志记录）
- 测试策略（单元测试、集成测试、性能测试）
- 实战案例（简单文件操作 Skill 到复杂 OCR 识别 Skill）
- 代码审查清单、常见问题与调试技巧

## 项目结构
python-office 的 Skills 系统采用“分类目录 + 独立 Skill 子目录”的组织方式，每个 Skill 包含：
- __init__.py：暴露对外接口，通常薄封装 office.api.* 中的实现
- SKILL.md：AI 可读的说明文档，描述功能、参数、返回值和示例

```mermaid
graph TB
subgraph "Skills 系统"
ROOT["skills/"]
CAT_EXCEL["excel/"]
CAT_FILE["file/"]
CAT_OCR["ocr/"]
end
subgraph "Skill: fake2excel"
FEXCEL_INIT["__init__.py"]
FEXCEL_DOC["SKILL.md"]
end
subgraph "Skill: get_files"
GFILES_INIT["__init__.py"]
GFILES_DOC["SKILL.md"]
end
subgraph "Skill: VatInvoiceOCR2Excel"
OCR_INIT["__init__.py"]
OCR_DOC["SKILL.md"]
end
ROOT --> CAT_EXCEL
ROOT --> CAT_FILE
ROOT --> CAT_OCR
CAT_EXCEL --> FEXCEL_INIT
CAT_EXCEL --> FEXCEL_DOC
CAT_FILE --> GFILES_INIT
CAT_FILE --> GFILES_DOC
CAT_OCR --> OCR_INIT
CAT_OCR --> OCR_DOC
```

图表来源
- [skills/README.md:259-271](file://skills/README.md#L259-L271)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:61-67](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L61-L67)

章节来源
- [skills/README.md:259-271](file://skills/README.md#L259-L271)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:61-67](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L61-L67)

## 核心组件
- Skills 索引与使用说明：skills/README.md 提供分类索引、使用方式与设计说明
- SKILL.md 文档规范：统一的结构化文档，便于 AI 工具自动识别与调用
- API 聚合层：office/api/* 模块对第三方库进行统一封装，Skills 作为薄封装对外暴露
- 测试：tests/test_code/test_skills_imports.py 保证各分类可导入且公开导出对象可调用

章节来源
- [skills/README.md:1-40](file://skills/README.md#L1-L40)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)
- [office/api/excel.py:1-34](file://office/api/excel.py#L1-L34)
- [office/api/file.py:1-36](file://office/api/file.py#L1-L36)
- [office/api/ocr.py:1-16](file://office/api/ocr.py#L1-L16)
- [tests/test_code/test_skills_imports.py:1-41](file://tests/test_code/test_skills_imports.py#L1-L41)

## 架构总览
Skills 系统由三层组成：
- 用户调用层：from skills.<category> import <skill_name>
- Skills 适配层：每个 Skill 的 __init__.py 暴露接口
- API 实现层：office/api/* 对第三方库进行封装

```mermaid
sequenceDiagram
participant U as "用户代码"
participant S as "skills.<category>.__init__.py"
participant A as "office/api/<domain>.py"
participant T as "第三方库(poexcel/pofile/poocr)"
U->>S : 调用 Skill 函数
S->>A : 转发参数并调用 API
A->>T : 调用第三方库实现
T-->>A : 返回结果或副作用
A-->>S : 返回结果
S-->>U : 返回结果
```

图表来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [office/api/file.py:182-197](file://office/api/file.py#L182-L197)
- [skills/ocr/VatInvoiceOCR2Excel/__init__.py:1-6](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py#L1-L6)
- [office/api/ocr.py:22-45](file://office/api/ocr.py#L22-L45)

## 详细组件分析

### SKILL.md 文档规范
SKILL.md 是 AI 工具识别 Skill 的关键，建议包含以下字段：
- 必需字段
  - name：Skill 名称
  - description：触发条件与适用场景
  - 参数说明：参数名、类型、是否必填、默认值、含义
  - 返回值：返回类型与含义
  - 使用示例：可直接运行的 Python 示例
- 可选字段
  - 所属分类：对应目录路径
  - 视频教程：相关视频链接
  - 原始函数：对应的 office.api.* 函数路径

参考示例：
- Excel 数据模拟 Skill：[skills/excel/fake2excel/SKILL.md](file://skills/excel/fake2excel/SKILL.md)
- 文件搜索 Skill：[skills/file/get_files/SKILL.md](file://skills/file/get_files/SKILL.md)
- 增值税发票 OCR Skill：[skills/ocr/VatInvoiceOCR2Excel/SKILL.md](file://skills/ocr/VatInvoiceOCR2Excel/SKILL.md)

章节来源
- [skills/excel/fake2excel/SKILL.md:1-62](file://skills/excel/fake2excel/SKILL.md#L1-L62)
- [skills/file/get_files/SKILL.md:1-59](file://skills/file/get_files/SKILL.md#L1-L59)
- [skills/ocr/VatInvoiceOCR2Excel/SKILL.md:1-59](file://skills/ocr/VatInvoiceOCR2Excel/SKILL.md#L1-L59)
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:113-125](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L113-L125)

### 标准 Skill 模板（__init__.py）
推荐的最小模板结构：
- 文件头注释：说明 Skill 用途
- 导入：from office.api.<domain> import <function>
- 导出：__all__ = ['<function>']

示例路径：
- Excel Skill：[skills/excel/fake2excel/__init__.py](file://skills/excel/fake2excel/__init__.py)
- File Skill：[skills/file/get_files/__init__.py](file://skills/file/get_files/__init__.py)
- OCR Skill：[skills/ocr/VatInvoiceOCR2Excel/__init__.py](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py)

章节来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [skills/ocr/VatInvoiceOCR2Excel/__init__.py:1-6](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py#L1-L6)

### API 实现层要点
- Excel API：提供 fake2excel、merge2excel、sheet2excel、merge2sheet、find_excel_data、split_excel_by_column、excel2pdf 等
- File API：提供 replace4filename、file_name_insert_content、file_name_add_prefix、file_name_add_postfix、output_file_list_to_excel、add_line_by_type、search_specify_type_file、group_by_name、get_files 等
- OCR API：提供 VatInvoiceOCR2Excel

关键实现位置：
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/file.py](file://office/api/file.py)
- [office/api/ocr.py](file://office/api/ocr.py)

章节来源
- [office/api/excel.py:39-169](file://office/api/excel.py#L39-L169)
- [office/api/file.py:44-197](file://office/api/file.py#L44-L197)
- [office/api/ocr.py:22-45](file://office/api/ocr.py#L22-L45)

### 开发流程与最佳实践

#### 从零创建一个 Skill（以文件搜索为例）
步骤概览：
1. 在 skills/file/ 下新建 get_files 子目录
2. 编写 __init__.py，暴露 get_files 函数
3. 编写 SKILL.md，描述功能、参数、返回值、示例
4. 确保 office/api/file.py 中已有 get_files 实现
5. 更新 skills/README.md 索引（如需要）
6. 运行测试验证导入与调用

```mermaid
flowchart TD
Start(["开始"]) --> CreateDir["创建 skills/file/get_files 目录"]
CreateDir --> WriteInit["编写 __init__.py 暴露 get_files"]
WriteInit --> WriteDoc["编写 SKILL.md 文档"]
WriteDoc --> CheckAPI["确认 office/api/file.py 已实现 get_files"]
CheckAPI --> UpdateIndex["更新 skills/README.md 索引可选"]
UpdateIndex --> RunTests["运行测试验证导入与调用"]
RunTests --> Done(["完成"])
```

图表来源
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [skills/file/get_files/SKILL.md:1-59](file://skills/file/get_files/SKILL.md#L1-L59)
- [office/api/file.py:182-197](file://office/api/file.py#L182-L197)
- [skills/README.md:259-271](file://skills/README.md#L259-L271)

章节来源
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [skills/file/get_files/SKILL.md:1-59](file://skills/file/get_files/SKILL.md#L1-L59)
- [office/api/file.py:182-197](file://office/api/file.py#L182-L197)
- [skills/README.md:259-271](file://skills/README.md#L259-L271)

#### 复杂 Skill 案例：增值税发票 OCR 识别
该 Skill 涉及外部 OCR 服务，典型流程如下：

```mermaid
sequenceDiagram
participant U as "用户代码"
participant S as "skills.ocr.VatInvoiceOCR2Excel.__init__.py"
participant A as "office/api/ocr.py"
participant O as "poocr.ocr2excel.VatInvoiceOCR2Excel"
U->>S : 调用 VatInvoiceOCR2Excel(...)
S->>A : 转发参数并调用 API
A->>O : 调用 OCR 服务并写入 Excel
O-->>A : 返回执行结果
A-->>S : 返回执行结果
S-->>U : 返回 None直接写文件
```

图表来源
- [skills/ocr/VatInvoiceOCR2Excel/__init__.py:1-6](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py#L1-L6)
- [office/api/ocr.py:22-45](file://office/api/ocr.py#L22-L45)

章节来源
- [skills/ocr/VatInvoiceOCR2Excel/SKILL.md:1-59](file://skills/ocr/VatInvoiceOCR2Excel/SKILL.md#L1-L59)
- [skills/ocr/VatInvoiceOCR2Excel/__init__.py:1-6](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py#L1-L6)
- [office/api/ocr.py:22-45](file://office/api/ocr.py#L22-L45)

### 测试策略与实践

#### 单元测试
- 目标：验证 Skills 公共导入表面可用，所有公开导出对象可调用
- 方法：遍历 categories，import_module 后检查 __all__ 非空且每个成员 callable

参考实现：
- [tests/test_code/test_skills_imports.py](file://tests/test_code/test_skills_imports.py)

章节来源
- [tests/test_code/test_skills_imports.py:1-41](file://tests/test_code/test_skills_imports.py#L1-L41)

#### 集成测试
- 目标：端到端验证 Skill 的实际行为（例如生成文件、转换格式、调用外部服务）
- 建议：
  - 为每个 Skill 准备最小输入样例与期望输出
  - 针对网络依赖（如 OCR API）使用 mock 或环境变量注入配置
  - 清理临时文件，避免污染工作区

#### 性能测试
- 目标：评估批量处理场景下的耗时与资源占用
- 建议：
  - 使用大样本数据集（如大量 PDF/图片）
  - 监控内存峰值与 I/O 次数
  - 对比不同参数组合的性能差异（如并发、分块处理）

### 代码审查清单
- 接口设计
  - __init__.py 仅做薄封装，逻辑集中在 office/api/*
  - __all__ 明确列出公开接口
- 文档质量
  - SKILL.md 包含 name、description、参数、返回值、示例
  - 示例可运行且覆盖常见用法
- 健壮性
  - 参数校验与异常处理
  - 日志记录关键步骤与错误信息
- 可测试性
  - 单元测试覆盖导入与基本调用
  - 集成测试覆盖实际业务流
- 可维护性
  - 命名清晰、职责单一
  - 依赖声明明确，避免隐式全局状态

### 常见问题与解决方案
- 导入失败
  - 现象：from skills.<category> import <skill> 报错
  - 排查：确认已安装对应子库；检查 __all__ 是否正确导出
- Windows 专用 Skill 不可用
  - 现象：wechat、word、ppt 分类下 Skill 在非 Windows 平台不可用
  - 解决：仅在 Windows 环境启用相关依赖
- Skill 与 office API 的关系
  - 说明：Skill 是 office API 的薄封装，两者功能等价；Skill 额外提供独立导入与 SKILL.md 文档

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:144-152](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L144-L152)

## 依赖分析
Skills 系统与 API 层的依赖关系如下：

```mermaid
graph LR
SKILLS["skills/<category>/<skill>/__init__.py"] --> API_EXCEL["office/api/excel.py"]
SKILLS --> API_FILE["office/api/file.py"]
SKILLS --> API_OCR["office/api/ocr.py"]
API_EXCEL --> POEXCEL["poexcel"]
API_FILE --> POFILE["pofile"]
API_OCR --> POCRC["poocr"]
```

图表来源
- [skills/excel/fake2excel/__init__.py:1-6](file://skills/excel/fake2excel/__init__.py#L1-L6)
- [skills/file/get_files/__init__.py:1-6](file://skills/file/get_files/__init__.py#L1-L6)
- [skills/ocr/VatInvoiceOCR2Excel/__init__.py:1-6](file://skills/ocr/VatInvoiceOCR2Excel/__init__.py#L1-L6)
- [office/api/excel.py:36-58](file://office/api/excel.py#L36-L58)
- [office/api/file.py:38-61](file://office/api/file.py#L38-L61)
- [office/api/ocr.py:18-45](file://office/api/ocr.py#L18-L45)

章节来源
- [office/api/excel.py:36-58](file://office/api/excel.py#L36-L58)
- [office/api/file.py:38-61](file://office/api/file.py#L38-L61)
- [office/api/ocr.py:18-45](file://office/api/ocr.py#L18-L45)

## 性能考虑
- 批量处理时优先使用向量化或并行策略（如多进程/多线程），注意线程安全与资源释放
- 大文件处理时采用流式读写，避免一次性加载到内存
- 外部服务调用增加重试与超时控制，避免阻塞主流程
- 对 OCR 等重型任务，建议异步队列与任务调度，提升吞吐

## 故障排查指南
- 导入问题
  - 检查 category 与 skill 名称拼写
  - 确认 __all__ 列表包含目标函数
- 运行时错误
  - 查看日志定位具体步骤
  - 针对外部依赖（如 OCR API）检查密钥与网络连通性
- 输出异常
  - 核对输入参数是否符合 SKILL.md 约定
  - 检查输出路径权限与磁盘空间

章节来源
- [tests/test_code/test_skills_imports.py:1-41](file://tests/test_code/test_skills_imports.py#L1-L41)

## 结论
通过遵循统一的 SKILL.md 规范与标准的 __init__.py 模板，结合清晰的 API 分层与完善的测试策略，可以快速构建高质量、可维护、可发布的 Skills。建议在开发过程中持续完善文档与测试，确保 AI 工具与人类开发者都能顺畅使用。

## 附录

### 快速上手清单
- 创建目录：skills/<category>/<skill_name>/
- 编写 __init__.py：暴露函数，设置 __all__
- 编写 SKILL.md：name、description、参数、返回值、示例
- 实现 API：在 office/api/<domain>.py 中添加函数
- 更新索引：skills/README.md（如需要）
- 运行测试：tests/test_code/test_skills_imports.py

章节来源
- [.qoder/repowiki/zh/content/Skills系统/Skills系统.md:127-142](file://.qoder/repowiki/zh/content/Skills系统/Skills系统.md#L127-L142)
- [skills/README.md:259-271](file://skills/README.md#L259-L271)