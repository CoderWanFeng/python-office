# 微信自动化API

<cite>
**本文引用的文件**   
- [office/api/wechat.py](file://office/api/wechat.py)
- [skills/wechat/__init__.py](file://skills/wechat/__init__.py)
- [examples/PyOfficeRobot/001-发一条信息.py](file://examples/PyOfficeRobot/001-发一条信息.py)
- [examples/PyOfficeRobot/002-发文件.py](file://examples/PyOfficeRobot/002-发文件.py)
- [examples/PyOfficeRobot/003-根据关键词回复.py](file://examples/PyOfficeRobot/003-根据关键词回复.py)
- [examples/PyOfficeRobot/004-定时发送.py](file://examples/PyOfficeRobot/004-定时发送.py)
- [examples/PyOfficeRobot/007-收集群消息.py](file://examples/PyOfficeRobot/007-收集群消息.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与限制](#性能与限制)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件为“微信自动化API”的完整参考文档，聚焦于通过 PyOfficeRobot 实现的微信机器人能力。涵盖以下函数：
- send_message（发送消息）
- group_send（群发消息）
- chat_by_keywords（关键词自动回复）
- receive_message（接收消息并落盘）
- send_file（发送文件）
- send_message_by_time（定时发送）
- chat_robot（智能聊天）

该实现基于桌面端微信 + PyOfficeRobot 库，在 Windows 环境下运行。所有对外暴露的 API 均位于 office.api.wechat 模块中，并通过 skills.wechat 子包进行统一导出。

## 项目结构
围绕微信自动化相关代码，主要涉及三层：
- API 层：office/api/wechat.py，封装对 PyOfficeRobot 的调用
- Skills 层：skills/wechat/*，按功能拆分的技能包，统一从 API 层导入
- 示例层：examples/PyOfficeRobot/*，演示各函数的使用方式

```mermaid
graph TB
subgraph "API层"
A["office/api/wechat.py"]
end
subgraph "Skills层"
S1["skills/wechat/send_message/__init__.py"]
S2["skills/wechat/group_send/__init__.py"]
S3["skills/wechat/receive_message/__init__.py"]
S4["skills/wechat/chat_by_keywords/__init__.py"]
S5["skills/wechat/send_file/__init__.py"]
S6["skills/wechat/__init__.py"]
end
subgraph "示例层"
E1["examples/PyOfficeRobot/001-发一条信息.py"]
E2["examples/PyOfficeRobot/002-发文件.py"]
E3["examples/PyOfficeRobot/003-根据关键词回复.py"]
E4["examples/PyOfficeRobot/004-定时发送.py"]
E5["examples/PyOfficeRobot/007-收集群消息.py"]
end
S1 --> A
S2 --> A
S3 --> A
S4 --> A
S5 --> A
S6 --> S1
S6 --> S2
S6 --> S3
S6 --> S4
S6 --> S5
E1 --> A
E2 --> A
E3 --> A
E4 --> A
E5 --> A
```

图表来源
- [office/api/wechat.py:19-145](file://office/api/wechat.py#L19-L145)
- [skills/wechat/__init__.py:1-19](file://skills/wechat/__init__.py#L1-L19)
- [examples/PyOfficeRobot/001-发一条信息.py:1-52](file://examples/PyOfficeRobot/001-发一条信息.py#L1-L52)
- [examples/PyOfficeRobot/002-发文件.py:1-9](file://examples/PyOfficeRobot/002-发文件.py#L1-L9)
- [examples/PyOfficeRobot/003-根据关键词回复.py:1-16](file://examples/PyOfficeRobot/003-根据关键词回复.py#L1-L16)
- [examples/PyOfficeRobot/004-定时发送.py:1-9](file://examples/PyOfficeRobot/004-定时发送.py#L1-L9)
- [examples/PyOfficeRobot/007-收集群消息.py:1-10](file://examples/PyOfficeRobot/007-收集群消息.py#L1-L10)

章节来源
- [office/api/wechat.py:19-145](file://office/api/wechat.py#L19-L145)
- [skills/wechat/__init__.py:1-19](file://skills/wechat/__init__.py#L1-L19)

## 核心组件
本节概述微信自动化相关的核心函数及其职责。

- send_message(who, message)
  - 作用：向指定联系人发送文本消息
  - 参数：who（联系人名称）、message（消息内容）
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 chat.send_message

- send_message_by_time(who, message, time)
  - 作用：在指定时间向联系人发送消息
  - 参数：who、message、time（24小时制字符串）
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 chat.send_message_by_time

- chat_by_keywords(who, keywords)
  - 作用：监听指定联系人的消息，匹配关键词后自动回复
  - 参数：who（联系人名称）、keywords（关键词列表或映射）
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 chat.chat_by_keywords

- send_file(who, file)
  - 作用：向指定联系人发送文件
  - 参数：who（联系人名称）、file（文件路径）
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 file.send_file

- group_send()
  - 作用：触发群发消息流程
  - 参数：无
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 group.send

- receive_message(who='文件传输助手', txt='userMessage.txt', output_path='./')
  - 作用：接收微信消息并保存到本地文件
  - 参数：who（消息来源联系人）、txt（输出文件名）、output_path（保存路径）
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 chat.receive_message

- chat_robot(who='程序员晚枫')
  - 作用：开启智能聊天模式
  - 参数：who（聊天对象）
  - 返回：无
  - 行为：加载 PyOfficeRobot，调用其 chat.chat_robot

章节来源
- [office/api/wechat.py:32-145](file://office/api/wechat.py#L32-L145)

## 架构总览
微信自动化采用“薄封装 + 外部驱动”的架构：
- API 层仅做参数透传与依赖懒加载
- 实际交互由 PyOfficeRobot 完成，依赖桌面端微信进程
- Skills 层提供按功能划分的入口，便于扩展与维护
- 示例层展示典型用法，覆盖单发、文件、关键词、定时、群消息等场景

```mermaid
sequenceDiagram
participant App as "应用代码"
participant API as "office/api/wechat.py"
participant POR as "PyOfficeRobot"
participant WX as "桌面端微信"
App->>API : 调用 send_message(who, message)
API->>POR : chat.send_message(who, message)
POR->>WX : 模拟输入/点击，发送消息
WX-->>POR : 操作结果
POR-->>API : 返回
API-->>App : 返回
```

图表来源
- [office/api/wechat.py:32-46](file://office/api/wechat.py#L32-L46)
- [examples/PyOfficeRobot/001-发一条信息.py:1-52](file://examples/PyOfficeRobot/001-发一条信息.py#L1-L52)

## 详细组件分析

### send_message（发送消息）
- 功能：向指定联系人发送文本消息
- 参数
  - who: str，联系人名称（支持备注名）
  - message: str，消息内容
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.chat.send_message
- 注意事项
  - 依赖桌面端微信处于可交互状态
  - 示例中展示了 Emoji 发送的兼容方案（剪贴板+键盘模拟）

```mermaid
flowchart TD
Start(["调用 send_message"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 chat.send_message(who, message)"]
Call --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:32-46](file://office/api/wechat.py#L32-L46)
- [examples/PyOfficeRobot/001-发一条信息.py:1-52](file://examples/PyOfficeRobot/001-发一条信息.py#L1-L52)

章节来源
- [office/api/wechat.py:32-46](file://office/api/wechat.py#L32-L46)
- [examples/PyOfficeRobot/001-发一条信息.py:1-52](file://examples/PyOfficeRobot/001-发一条信息.py#L1-L52)

### send_file（发送文件）
- 功能：向指定联系人发送文件
- 参数
  - who: str，联系人名称
  - file: str，文件路径（Windows 建议使用原始字符串 r'...'）
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.file.send_file

```mermaid
flowchart TD
Start(["调用 send_file"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 file.send_file(who, file)"]
Call --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:81-94](file://office/api/wechat.py#L81-L94)
- [examples/PyOfficeRobot/002-发文件.py:1-9](file://examples/PyOfficeRobot/002-发文件.py#L1-L9)

章节来源
- [office/api/wechat.py:81-94](file://office/api/wechat.py#L81-L94)
- [examples/PyOfficeRobot/002-发文件.py:1-9](file://examples/PyOfficeRobot/002-发文件.py#L1-L9)

### chat_by_keywords（关键词自动回复）
- 功能：监听指定联系人消息，匹配关键词后自动回复
- 参数
  - who: str，联系人名称
  - keywords: list 或 dict，关键词集合或键值映射
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.chat.chat_by_keywords

```mermaid
flowchart TD
Start(["调用 chat_by_keywords"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 chat.chat_by_keywords(who, keywords)"]
Call --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:65-78](file://office/api/wechat.py#L65-L78)
- [examples/PyOfficeRobot/003-根据关键词回复.py:1-16](file://examples/PyOfficeRobot/003-根据关键词回复.py#L1-L16)

章节来源
- [office/api/wechat.py:65-78](file://office/api/wechat.py#L65-L78)
- [examples/PyOfficeRobot/003-根据关键词回复.py:1-16](file://examples/PyOfficeRobot/003-根据关键词回复.py#L1-L16)

### receive_message（接收消息）
- 功能：接收微信消息并保存到本地文件
- 参数
  - who: str，消息来源联系人（默认“文件传输助手”）
  - txt: str，输出文件名（默认“userMessage.txt”）
  - output_path: str，保存路径（默认当前目录）
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.chat.receive_message

```mermaid
flowchart TD
Start(["调用 receive_message"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 chat.receive_message(who, txt, output_path)"]
Call --> Save["将消息写入本地文件"]
Save --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:109-129](file://office/api/wechat.py#L109-L129)

章节来源
- [office/api/wechat.py:109-129](file://office/api/wechat.py#L109-L129)

### group_send（群发消息）
- 功能：触发群发消息流程
- 参数：无
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.group.send

```mermaid
flowchart TD
Start(["调用 group_send"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 group.send()"]
Call --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:97-106](file://office/api/wechat.py#L97-L106)

章节来源
- [office/api/wechat.py:97-106](file://office/api/wechat.py#L97-L106)

### send_message_by_time（定时发送）
- 功能：在指定时间向联系人发送消息
- 参数
  - who: str，联系人名称
  - message: str，消息内容
  - time: str，24小时制时间字符串
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.chat.send_message_by_time

```mermaid
flowchart TD
Start(["调用 send_message_by_time"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 chat.send_message_by_time(who, message, time)"]
Call --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:48-62](file://office/api/wechat.py#L48-L62)
- [examples/PyOfficeRobot/004-定时发送.py:1-9](file://examples/PyOfficeRobot/004-定时发送.py#L1-L9)

章节来源
- [office/api/wechat.py:48-62](file://office/api/wechat.py#L48-L62)
- [examples/PyOfficeRobot/004-定时发送.py:1-9](file://examples/PyOfficeRobot/004-定时发送.py#L1-L9)

### chat_robot（智能聊天）
- 功能：开启智能聊天模式
- 参数
  - who: str，聊天对象（默认“程序员晚枫”）
- 返回值：None
- 关键流程
  - 懒加载 PyOfficeRobot
  - 调用 PyOfficeRobot.chat.chat_robot

```mermaid
flowchart TD
Start(["调用 chat_robot"]) --> Load["懒加载 PyOfficeRobot"]
Load --> Call["调用 chat.chat_robot(who)"]
Call --> End(["返回 None"])
```

图表来源
- [office/api/wechat.py:132-145](file://office/api/wechat.py#L132-L145)

章节来源
- [office/api/wechat.py:132-145](file://office/api/wechat.py#L132-L145)

## 依赖关系分析
- 运行时依赖
  - PyOfficeRobot：负责与桌面端微信交互（消息发送、文件发送、关键词监听、消息接收等）
  - 桌面端微信：必须安装且处于可交互状态
- 模块耦合
  - skills.wechat.* 仅作为 re-export 层，直接依赖 office.api.wechat
  - office.api.wechat 通过 _load_py_office_robot 懒加载 PyOfficeRobot，避免未安装时报错影响其他功能

```mermaid
graph LR
SKILLS["skills/wechat/*"] --> API["office/api/wechat.py"]
API --> POR["PyOfficeRobot"]
POR --> WX["桌面端微信"]
```

图表来源
- [skills/wechat/__init__.py:1-19](file://skills/wechat/__init__.py#L1-L19)
- [office/api/wechat.py:19-29](file://office/api/wechat.py#L19-L29)

章节来源
- [skills/wechat/__init__.py:1-19](file://skills/wechat/__init__.py#L1-L19)
- [office/api/wechat.py:19-29](file://office/api/wechat.py#L19-L29)

## 性能与限制
- 频率控制
  - 由于底层依赖桌面端微信与 UI 自动化，频繁调用可能触发平台或微信客户端的限制
  - 建议在批量发送时加入合理延时，避免被判定为异常行为
- 合规性注意
  - 遵守微信平台规则，避免高频、重复、营销类自动化行为
  - 谨慎处理用户隐私数据，尤其是 receive_message 落盘的文件路径与内容
- 稳定性建议
  - 确保微信窗口在前台或可被激活
  - 对于复杂内容（如 Emoji），可参考示例中的剪贴板+键盘模拟方案提升兼容性

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 常见错误与定位
  - ModuleNotFoundError: PyOfficeRobot 未安装或未正确安装
    - 现象：调用任意微信 API 抛出模块缺失异常
    - 处理：安装 PyOfficeRobot，并确保 Windows 环境已安装桌面端微信
  - AttributeError: 'NoneType' object has no attribute 'Name'
    - 现象：示例 007 中出现，可能与群列表获取逻辑有关
    - 处理：检查 PyOfficeRobot 版本与微信客户端版本兼容性；必要时降级或升级依赖
  - 消息发送失败或乱码
    - 现象：Emoji 或特殊字符无法正确显示
    - 处理：参考示例 001 的兼容方案，先复制内容到剪贴板再粘贴发送
- 调试建议
  - 逐步验证：先调用 send_message，确认基础通信正常后再尝试文件、关键词、定时等功能
  - 日志记录：在 receive_message 中将消息持久化到本地文件，便于后续分析与审计
  - 权限与环境：确保脚本以当前登录用户身份运行，避免权限问题导致 UI 自动化失败

章节来源
- [office/api/wechat.py:19-29](file://office/api/wechat.py#L19-L29)
- [examples/PyOfficeRobot/001-发一条信息.py:1-52](file://examples/PyOfficeRobot/001-发一条信息.py#L1-L52)
- [examples/PyOfficeRobot/007-收集群消息.py:1-10](file://examples/PyOfficeRobot/007-收集群消息.py#L1-L10)

## 结论
本仓库提供的微信自动化 API 以轻量封装的方式，将 PyOfficeRobot 的能力暴露给上层应用。通过 office.api.wechat 与 skills.wechat 的分层设计，既保证了易用性，也便于扩展与维护。在实际使用中，应关注频率控制与合规性，结合示例代码快速上手，并根据业务需求选择合适的自动化策略。