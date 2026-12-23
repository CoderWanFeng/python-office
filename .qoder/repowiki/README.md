# python-office RepoWiki

> **本项目由 Qoder 协助维护**：python-office 是一个正式开源项目，日常的 Issue 分类、PR 审核、回归测试、合并收尾以及文档 / Wiki 同步由 [Qoder](https://qoder.com/) 协助完成，最终合并决策由项目维护者确认。

本目录（`.qoder/repowiki`）是 Qoder 生成的 python-office Wiki 知识库，包含项目概述、核心功能、Skills 系统、API 参考、示例教程与开发者指南。仓库中只保留这一份 Wiki，不再维护单独的 `wiki/` 目录。

## 文档入口

| 语言 | 入口 | 说明 |
|------|------|------|
| 中文 | [项目概述](./zh/content/项目概述/项目概述.md) | 项目定位、架构与核心概念 |
| 中文 | [快速开始](./zh/content/快速开始.md) | 安装与最小可运行示例 |
| 中文 | [Skills 系统](./zh/content/Skills系统/Skills系统概述.md) | 86 个 Skill 的分类与调用方式 |
| 中文 | [API 参考](./zh/content/API参考文档/API参考文档.md) | 按模块整理的 API 说明 |
| 中文 | [开发者指南](./zh/content/开发者指南/开发者指南.md) | 代码结构、测试策略与开发流程 |
| 中文 | [贡献指南](./zh/content/贡献指南.md) | 标准 Issue + `develop` PR 贡献流程 |
| English | [Introduction](./en/content/Introduction.md) | English overview |
| English | [Getting Started](./en/content/Getting%20Started.md) | Installation and quick start |
| English | [Development and Contribution](./en/content/Development%20and%20Contribution.md) | Development workflow |

## 目录结构

```text
.qoder/repowiki/
├── README.md                  # 本文件（Wiki 入口与维护说明）
├── zh/
│   ├── content/               # 中文文档
│   │   ├── 项目概述/
│   │   ├── 核心概念/
│   │   ├── 功能概览/
│   │   ├── Skills系统/
│   │   ├── API参考文档/
│   │   ├── 示例教程/
│   │   ├── 开发者指南/
│   │   └── 贡献指南.md
│   └── meta/                  # RepoWiki 元数据
└── en/
    ├── content/               # English docs
    └── meta/
```

## 维护规则

- **唯一来源**：Wiki 只维护 `.qoder/repowiki/` 这一份，由 Qoder 的 RepoWiki 生成器产出，不再另外维护 `wiki/` 副本。
- **随代码更新**：涉及公开 API、Skill 数量、目录结构或贡献流程的改动，应在同一个 PR 中同步更新对应 Wiki 页面。
- **Qoder 协助维护**：Qoder 负责整理 Issue、审核 PR、运行回归测试、确认冲突与风险后给出处理建议；破坏性变更、版本发布与最终合并由维护者拍板。
- **贡献方式**：请先关联有效 Issue，基于最新 `develop` 分支修改 `office/api/`、`office/lib/`、`skills/`、`tests/` 等正式目录，详见 [贡献指南](./zh/content/贡献指南.md)。
