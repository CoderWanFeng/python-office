---
kind: external_dependency
name: CLI 与兼容性横幅渲染：rich >= 9.13.0
slug: rich
category: external_dependency
category_hints:
    - client_constraint
scope:
    - '**'
---


- 横幅逻辑位于 `office/compatibility.py`，导入期执行；非 Windows 平台会向 stderr 打印提示，可能污染 `po --json` 的输出通道。
- 若未来要支持无终端环境或 JSON 输出，需要补齐该环境变量开关。