---
kind: external_dependency
name: 网页转电子书下载器：you-get
slug: you-get
category: external_dependency
category_hints:
    - vendor_identity
scope:
    - '**'
---

项目通过 `you-get` 实现「网页 → 电子书」能力（Skill `web/url2ebook`，对应 `office/api/web.py` 与 `office/lib/web/url2ebook_service.py`）。

- 属于第三方视频/资源下载工具，被直接作为依赖安装。