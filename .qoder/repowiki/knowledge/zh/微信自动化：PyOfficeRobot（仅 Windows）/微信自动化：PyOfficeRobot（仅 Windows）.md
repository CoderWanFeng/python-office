---
kind: external_dependency
name: 微信自动化：PyOfficeRobot（仅 Windows）
slug: pyofficerobot
category: external_dependency
category_hints:
    - vendor_identity
    - client_constraint
scope:
    - '**'
---

微信相关功能（发消息、群发、接收消息、关键词聊天、定时发送等）基于 `PyOfficeRobot` 库，仅在 Windows 平台安装。

- 该依赖被标记为 `platform_system=='Windows'`，Linux/macOS 上不可用，调用时应走 `MissingDependencyError` 路径而非直接抛 `ModuleNotFoundError`。