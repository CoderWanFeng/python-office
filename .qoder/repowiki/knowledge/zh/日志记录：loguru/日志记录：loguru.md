---
kind: external_dependency
name: 日志记录：loguru
slug: loguru
category: external_dependency
category_hints:
    - framework_behavior
scope:
    - '**'
---

项目使用 `loguru` 作为日志框架，主要用在 `office/lib/utils/except_utils.py` 的 `except_dec` 装饰器中。

- 当前 `except_dec` 捕获异常后只做 `print` 并返回 `None`，未调用 `logger.exception` 记录，也未重新抛出；修复方案是增加 `logger.exception` 记录，并把默认行为改为 `raise_exc=True` 重抛，传 `raise_exc=False` 保留旧行为。