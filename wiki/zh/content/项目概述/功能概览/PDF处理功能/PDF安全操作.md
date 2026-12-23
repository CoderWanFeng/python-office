# PDF安全操作

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [skills/pdf/encrypt4pdf/__init__.py](file://skills/pdf/encrypt4pdf/__init__.py)
- [skills/pdf/decrypt4pdf/__init__.py](file://skills/pdf/decrypt4pdf/__init__.py)
- [examples/popdf/PDF加密.py](file://examples/popdf/PDF加密.py)
- [examples/popdf/PDF解密.py](file://examples/popdf/PDF解密.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能与安全特性](#性能与安全特性)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介
本文件面向需要安全处理PDF文档的开发者与业务用户，系统讲解 python-office 提供的两个核心技能：
- encrypt4pdf（PDF加密）
- decrypt4pdf（PDF解密）

内容涵盖API用法、参数说明、错误处理、批量处理思路、权限控制与密码强度建议，以及在实际工程中落地的最佳实践。

## 项目结构
python-office 将PDF相关能力统一暴露于 office.api.pdf 模块中，并通过 skills 子包对外提供可复用的“技能”入口。示例脚本位于 examples/popdf 下，便于快速上手。

```mermaid
graph TB
subgraph "应用层"
EX1["examples/popdf/PDF加密.py"]
EX2["examples/popdf/PDF解密.py"]
end
subgraph "技能入口"
SK1["skills/pdf/encrypt4pdf/__init__.py"]
SK2["skills/pdf/decrypt4pdf/__init__.py"]
end
subgraph "API层"
API["office/api/pdf.py"]
end
subgraph "底层实现"
POPDF["popdf.* (外部库)"]
end
EX1 --> API
EX2 --> API
SK1 --> API
SK2 --> API
API --> POPDF
```

图表来源
- [office/api/pdf.py:171-215](file://office/api/pdf.py#L171-L215)
- [skills/pdf/encrypt4pdf/__init__.py:1-6](file://skills/pdf/encrypt4pdf/__init__.py#L1-L6)
- [skills/pdf/decrypt4pdf/__init__.py:1-6](file://skills/pdf/decrypt4pdf/__init__.py#L1-L6)
- [examples/popdf/PDF加密.py:1-31](file://examples/popdf/PDF加密.py#L1-L31)
- [examples/popdf/PDF解密.py:1-7](file://examples/popdf/PDF解密.py#L1-L7)

章节来源
- [office/api/pdf.py:1-40](file://office/api/pdf.py#L1-L40)
- [skills/pdf/encrypt4pdf/__init__.py:1-6](file://skills/pdf/encrypt4pdf/__init__.py#L1-L6)
- [skills/pdf/decrypt4pdf/__init__.py:1-6](file://skills/pdf/decrypt4pdf/__init__.py#L1-L6)
- [examples/popdf/PDF加密.py:1-31](file://examples/popdf/PDF加密.py#L1-L31)
- [examples/popdf/PDF解密.py:1-7](file://examples/popdf/PDF解密.py#L1-L7)

## 核心组件
- encrypt4pdf：为PDF设置访问密码，生成受保护的PDF文件。
- decrypt4pdf：使用正确密码解锁已加密的PDF文件，输出明文PDF。

两者均通过 office.api.pdf 暴露，内部委托给 popdf 库完成具体实现。

章节来源
- [office/api/pdf.py:171-215](file://office/api/pdf.py#L171-L215)

## 架构总览
调用链从示例或技能入口进入API层，再由API层转发到 popdf 库执行实际加密/解密逻辑。

```mermaid
sequenceDiagram
participant U as "用户代码"
participant E as "office.pdf.encrypt4pdf"
participant D as "office.pdf.decrypt4pdf"
participant P as "popdf"
U->>E : 调用加密(输入PDF, 密码, 可选输出路径)
E->>P : 转发加密请求
P-->>E : 返回结果(成功/异常)
E-->>U : 返回None或抛出异常
U->>D : 调用解密(输入加密PDF, 密码, 可选输出路径)
D->>P : 转发解密请求
P-->>D : 返回结果(成功/异常)
D-->>U : 返回None或抛出异常
```

图表来源
- [office/api/pdf.py:171-215](file://office/api/pdf.py#L171-L215)

## 详细组件分析

### encrypt4pdf（PDF加密）
- 功能：对指定PDF设置用户密码，生成加密后的PDF。
- 参数要点：
  - password：必填，用于保护PDF打开权限。
  - input_file / input_path：二选一，指定输入PDF路径。
  - output_file / output_path：二选一，指定输出加密PDF路径；未指定时由底层决定默认输出位置。
- 返回值：无（None），失败时抛出异常。
- 典型用法：参考示例脚本中的调用方式。

```mermaid
flowchart TD
S["开始"] --> A["校验参数<br/>password必填"]
A --> B{"input_file/input_path<br/>是否提供?"}
B --> |否| E1["参数错误"]
B --> |是| C["调用popdf.encrypt4pdf"]
C --> D{"写入成功?"}
D --> |是| OK["完成"]
D --> |否| E2["IO或加密异常"]
E1 --> END["结束"]
E2 --> END
OK --> END
```

图表来源
- [office/api/pdf.py:171-194](file://office/api/pdf.py#L171-L194)

章节来源
- [office/api/pdf.py:171-194](file://office/api/pdf.py#L171-L194)
- [examples/popdf/PDF加密.py:1-31](file://examples/popdf/PDF加密.py#L1-L31)

### decrypt4pdf（PDF解密）
- 功能：使用密码解锁已加密PDF，输出明文PDF。
- 参数要点：
  - password：必填，必须与加密时设置的密码一致。
  - input_file / input_path：二选一，指定加密PDF路径。
  - output_file / output_path：二选一，指定输出明文PDF路径；未指定时由底层决定默认输出位置。
- 返回值：无（None），失败时抛出异常。
- 典型用法：参考示例脚本中的调用方式。

```mermaid
flowchart TD
S["开始"] --> A["校验参数<br/>password必填"]
A --> B{"input_file/input_path<br/>是否提供?"}
B --> |否| E1["参数错误"]
B --> |是| C["调用popdf.decrypt4pdf"]
C --> D{"解密成功?"}
D --> |是| OK["完成"]
D --> |否| E2["密码错误或文件损坏"]
E1 --> END["结束"]
E2 --> END
OK --> END
```

图表来源
- [office/api/pdf.py:197-215](file://office/api/pdf.py#L197-L215)

章节来源
- [office/api/pdf.py:197-215](file://office/api/pdf.py#L197-L215)
- [examples/popdf/PDF解密.py:1-7](file://examples/popdf/PDF解密.py#L1-L7)

### Skills入口封装
- skills/pdf/encrypt4pdf/__init__.py：重新导出 office.api.pdf.encrypt4pdf，作为Skill入口。
- skills/pdf/decrypt4pdf/__init__.py：重新导出 office.api.pdf.decrypt4pdf，作为Skill入口。

章节来源
- [skills/pdf/encrypt4pdf/__init__.py:1-6](file://skills/pdf/encrypt4pdf/__init__.py#L1-L6)
- [skills/pdf/decrypt4pdf/__init__.py:1-6](file://skills/pdf/decrypt4pdf/__init__.py#L1-L6)

## 依赖分析
- API层依赖：office.api.pdf 直接 import popdf，并调用其 encrypt4pdf 与 decrypt4pdf。
- 技能层依赖：skills 下的两个 __init__.py 仅做再导出，不引入额外逻辑。
- 示例层依赖：examples 中的脚本演示如何从顶层 office.pdf 调用这两个接口。

```mermaid
graph LR
EX["examples/popdf/*.py"] --> API["office/api/pdf.py"]
SK["skills/pdf/*/__init__.py"] --> API
API --> POP["popdf"]
```

图表来源
- [office/api/pdf.py:1-46](file://office/api/pdf.py#L1-L46)
- [skills/pdf/encrypt4pdf/__init__.py:1-6](file://skills/pdf/encrypt4pdf/__init__.py#L1-L6)
- [skills/pdf/decrypt4pdf/__init__.py:1-6](file://skills/pdf/decrypt4pdf/__init__.py#L1-L6)
- [examples/popdf/PDF加密.py:27-31](file://examples/popdf/PDF加密.py#L27-L31)
- [examples/popdf/PDF解密.py:3-7](file://examples/popdf/PDF解密.py#L3-L7)

章节来源
- [office/api/pdf.py:1-46](file://office/api/pdf.py#L1-L46)

## 性能与安全特性

### 加密算法与密钥长度
- 底层 popdf 基于标准PDF加密机制实现。常见支持包括RC4与AES算法，密钥长度通常包含40位、128位、256位等，具体取决于PDF版本与安全策略。
- 建议在需要更高安全性时选择AES-256（若底层允许配置）。

### 密码强度要求
- 密码不能为空；建议使用强密码（大小写字母、数字、特殊字符组合），长度建议不少于8位。
- 避免在日志、异常信息或命令行历史中泄露密码。

### 权限控制
- 标准PDF加密区分“用户密码”和“所有者密码”。用户密码限制打开文档；所有者密码控制打印、复制、编辑等权限。
- 当前API主要暴露用户密码设置；如需精细权限控制，可在上层结合业务规则进行二次封装。

### 批处理建议
- 对于批量加密/解密，推荐：
  - 使用环境变量或加密配置文件管理密码，避免硬编码。
  - 对每个文件独立捕获异常，记录失败项，继续处理其他文件。
  - 合理设置并发度，避免I/O瓶颈。

### 兼容性
- 不同PDF阅读器对加密标准的兼容存在差异，建议测试目标阅读器的行为。

[本节为通用指导，不直接分析具体源码]

## 故障排除指南

常见问题与处理建议：
- 参数缺失或类型错误
  - 现象：调用时报错提示缺少必填参数或路径无效。
  - 处理：确保传入 password，且至少提供 input_file 或 input_path 之一；检查输出路径是否存在并可写。
- 密码错误
  - 现象：解密失败，抛出异常。
  - 处理：确认密码与加密时一致；必要时交互式重试或回退到人工核对。
- 文件不存在或不可读
  - 现象：IO异常。
  - 处理：检查路径、权限与文件完整性。
- 输出路径不可写
  - 现象：写入失败。
  - 处理：检查目录权限、磁盘空间与路径合法性。

章节来源
- [office/api/pdf.py:171-215](file://office/api/pdf.py#L171-L215)

## 结论
- encrypt4pdf 与 decrypt4pdf 提供了简洁一致的PDF加解密API，适合在自动化流程中集成。
- 生产环境应重视密码管理与权限控制，遵循最小权限原则，并结合业务需求选择合适的加密强度。
- 建议在批处理场景中加入完善的错误处理与日志记录，确保可观测性与可恢复性。