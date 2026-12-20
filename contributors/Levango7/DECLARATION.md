# 贡献声明 / Declaration

本文件声明 `contributors/Levango7/` 目录下代码的作者、维护范围、许可与边界。

---

## 1. 作者与维护者

| 项目 | 内容 |
| --- | --- |
| 作者 | **Levango7**（GitHub: [@Levango7](https://github.com/Levango7)） |
| 身份 | 本目录代码的**作者与核心维护者** |
| 维护范围 | `contributors/Levango7/` 下的全部源码、测试与文档，以及 `skills/excel/excel2word/` 下的 Skill 包装 |
| 联系方式 | 通过 GitHub Issue / Pull Request @Levango7 |

「核心维护者」在本文件中指**本贡献模块的维护责任人**：这部分代码的设计、缺陷修复、
向后兼容和文档由 Levango7 负责。它不表示、也不应被理解为对 `python-office`
上游项目的维护权、发布权或决策权。

## 2. 与上游项目的关系

`python-office` 项目由 **CoderWanFeng** 创建并维护，项目主页为
<https://www.python-office.com>，仓库为 <https://github.com/CoderWanFeng/python-office>。

本目录是该项目开放给贡献者的代码目录，遵循仓库的贡献约定：

- 所有实现放在 `contributors/Levango7/`，不改动 `office/` 等核心目录；
- 新增方法按约定在 `skills/<分类>/<方法>/` 下提供 Skill 包装；
- 对既有代码的意见通过 Issue 提出，不直接修改他人代码。

本声明**不改变**上游项目的版权归属、维护权与发布权。上游维护者仍可基于项目规则
对本目录代码提出修改要求或不予合并。

## 3. 贡献清单

### 3.1 本次新增

| 方法 | 作用 | 与既有方法的区别 |
| --- | --- | --- |
| `excel2word` | 把 Excel 工作表转换为 Word 表格文档：每个工作表一个章节（表名为标题、表格带边框、首行加粗表头），支持指定工作表与输出路径 | `excel2pdf` 输出 PDF（适合打印定稿），本方法输出 .docx（转换后还能继续编辑）；对应 Issue #55 的功能请求 |

### 3.2 配套文件

| 文件 | 说明 |
| --- | --- |
| `test_excel2word.py` | 单元测试，15 个用例：常规转换、多工作表、表头开关、指定/隐藏工作表、输出路径两种形态、日期与公式取值、异常分支 |
| `skills/excel/excel2word/SKILL.md` | 参数表、返回值说明与调用示例 |
| `skills/excel/excel2word/__init__.py` | Skill 包装，含安装包环境的兜底提示 |

## 4. 设计说明

- **依赖**：仅使用 `openpyxl`（python-office 生态既有依赖）和 `python-docx`
  （poword 生态既有依赖），不引入新的第三方依赖。
- **格式支持**：支持 `.xlsx` / `.xlsm`；`.xls` 是老格式 openpyxl 不支持，
  报错信息中提示用户先用 Excel 另存为 `.xlsx`。
- **合并单元格**：openpyxl 只在合并区域左上角读到值，其余位置转换为空单元格，
  已在函数 docstring 的 Note 中说明。
- **公式**：以 `data_only=True` 打开，取 Excel 上次保存时的计算结果，不输出公式本身。
- **隐藏工作表**：默认跳过（和 Excel 界面所见一致），并在返回值中列出跳过清单。

## 5. 许可

本目录代码按上游项目的 Apache-2.0 许可证随仓库发布。
