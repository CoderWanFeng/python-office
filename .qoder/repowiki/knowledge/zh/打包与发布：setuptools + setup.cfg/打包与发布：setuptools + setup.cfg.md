---
kind: external_dependency
name: 打包与发布：setuptools + setup.cfg
slug: setuptools
category: external_dependency
category_hints:
    - framework_behavior
scope:
    - '**'
---


- 通过 `console_scripts = po = office.cli.main:main` 暴露 `po` 命令行入口。
- 通过 `[options.packages.find] exclude = skills, tests` 只发布 `office` 包，避免把 `skills/`、`tests/` 打入用户环境。
- 条件依赖用 `platform_system=='Windows'` 在 `install_requires` 内声明（poppt、poword、search4file、PyOfficeRobot）。

注意：`setup.cfg` 与 `__version__` 存在漂移风险，发布前需同步。