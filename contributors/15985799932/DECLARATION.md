# 贡献声明 / Declaration

本文件声明 `contributors/15985799932/` 目录下代码的作者、维护范围、许可与边界。

---

## 1. 作者与维护者

| 项目 | 内容 |
| --- | --- |
| 作者 | **15985799932**（GitHub: [@15985799932](https://github.com/15985799932)） |
| 身份 | 本目录代码的**作者与维护责任人** |
| 维护范围 | `contributors/15985799932/` 下的全部源码、测试与文档，以及 `skills/excel/` 下由本目录提供的 3 个 Skill 包装 |
| 联系方式 | 通过 GitHub Issue / Pull Request @15985799932 |

「维护责任人」仅指对**本贡献模块**的设计、缺陷修复与文档负责，不表示对
`python-office` 上游项目的维护权、发布权或决策权。

## 2. 与上游项目的关系

`python-office` 项目由 **CoderWanFeng** 创建并维护，项目主页为
<https://www.python-office.com>，仓库为 <https://github.com/CoderWanFeng/python-office>。

本目录遵循仓库 `README-CN.md` 的贡献约定：

- 所有实现代码放在 `contributors/15985799932/`，不改动 `office/` 等核心目录；
- 新增方法按约定在 `skills/excel/<方法名>/` 下提供 `SKILL.md` 与 `__init__.py`；
- 为让 `from skills.excel import ...` 的用法保持一致，在 `skills/excel/__init__.py`
  末尾追加了 3 个新方法的导入与导出（与既有贡献者 Skill 的接入方式相同）；
  如上游维护者更倾向严格零改动，可去掉该文件改动，改用
  `from skills.excel.excel_filter import excel_filter` 的子模块导入方式；
- 对既有代码的意见通过 Issue 提出，不直接修改他人代码。

本声明**不改变**上游项目的版权归属、维护权与发布权。上游维护者仍可基于项目规则
对本目录代码提出修改要求或不予合并。

## 3. 贡献清单

### 3.1 本次新增

| 方法 | 作用 | 与既有方法的区别 |
| --- | --- | --- |
| `excel_find_replace` | 在 Excel 单元格中批量查找并替换文本，支持多工作表、正则、忽略大小写、整格匹配，返回逐格替换明细并可另存新文件 | `find_excel_data` 只定位关键词不改内容；`replace4filename` 改的是文件名；既有方法没有单元格级替换 |
| `excel_filter` | 按一个或多个条件筛选数据行，支持等于/不等/比较/包含/前后缀/在列表中/区间/判空，返回命中 Excel 行号、预览并可导出新表 | `find_excel_data` 是关键词查找；既有方法没有结构化多条件筛选 |
| `excel_sort` | 按一个或多个列排序，支持每列分别指定升降序，数字按数值、日期按时间、文本忽略大小写，空值始终排最后，稳定排序并可另存新文件 | 既有方法没有排序能力；整行一起移动，不会只排一列把数据弄乱 |

三个方法可以组合使用，例如「先 `excel_filter` 筛出目标行 → 再 `excel_sort` 排序 →
导出新表」，也可与既有贡献者的 `excel_dedupe`、`excel_diff`、`excel_column_stats` 串联。

### 3.2 配套文件

| 文件 | 说明 |
| --- | --- |
| `excel_find_replace.py` | `excel_find_replace` 的实现 |
| `excel_filter.py` | `excel_filter` 的实现 |
| `excel_sort.py` | `excel_sort` 的实现 |
| `test_excel_organize.py` | 上述 3 个方法及 3 个 Skill 包装的单元测试，共 62 个用例 |
| `skills/excel/excel_find_replace/SKILL.md`、`__init__.py` | Skill 文档与包装（含安装包环境的兜底提示） |
| `skills/excel/excel_filter/SKILL.md`、`__init__.py` | 同上 |
| `skills/excel/excel_sort/SKILL.md`、`__init__.py` | 同上 |
| `skills/excel/__init__.py` | 追加 3 个新方法的导出 |

> 说明：本目录名是纯数字，Python 语法不支持
> `from contributors.15985799932.excel_filter import ...`，因此三个 Skill 包装使用
> `importlib.import_module('contributors.15985799932.excel_filter')` 按模块路径导入，
> 兜底分支的处理方式与既有贡献者 Skill 保持一致（保留原始 `ImportError` 作为 `__cause__`）。

## 4. 许可

本目录代码以 **Apache License 2.0** 授权，与 `python-office` 项目保持一致。
你可以自由使用、修改和分发，但需保留版权与许可声明。

## 5. 边界声明

1. **只处理本地文件。** 全部方法只读写本机路径，不发起网络请求，不上传任何数据。
2. **不修改原文件。** 只有显式指定 `output_path` 时才会写出新文件，输入文件保持不变。
3. **只支持 `.xlsx`。** 与既有贡献者 Excel 工具保持一致，不处理旧版 `.xls`。
4. **只做整理操作。** 方法只做查找替换、筛选、排序，不评估数据业务含义，
   也不做任何合规判断。
5. **替换范围明确。** `excel_find_replace` 只处理文本单元格，数字、日期、布尔值保持不变；
   默认跳过公式单元格，避免改坏公式，确需处理时可显式开启 `include_formulas=True`。
6. **依赖最小化。** 仅依赖 `openpyxl`（`python-office` 依赖链中已有），不引入新的第三方包。
7. **兼容性目标。** 支持 Python 3.6 及以上版本，与仓库 `setup.cfg` 的声明保持一致。

## 6. 测试与验证

在仓库根目录运行：

```bash
python3 contributors/15985799932/test_excel_organize.py -v
```

当前 62 个用例全部通过（覆盖正常路径、边界值、非法参数与异常类型），
并验证了 `skills/excel/*` 三个 Skill 包装的导入、调用与兜底提示。

## 7. 维护承诺

- 对与本目录代码相关的 Issue 和 Pull Request，由 15985799932 负责响应与修复；
- 修复缺陷时优先保持函数签名与返回结构不变，确需变更时在提交说明中标注；
- 新增能力沿用同样的注释规范：每个函数记录参数、返回值与可能抛出的异常。

---

*Last updated: 2026-12-19*