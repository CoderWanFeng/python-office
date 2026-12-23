# docx_replace —— Word 文档批量查找替换（保留原有格式）

`python-office` 现有方法里有文件名替换（`replace4filename`）和 PDF 水印，但没有修改 Word 正文文字的能力。本目录补上这一块：按文字内容查找替换 `.docx` 中的段落、表格、页眉和页脚，尽量保留原有格式。

## 特点

- 只依赖 `python-docx`，Windows / macOS / Linux 都能用（不依赖本机安装 Microsoft Word）
- 支持跨 run 替换：Word 常把一句话拆成多个 run，直接改 `paragraph.text` 会丢失格式，这里按字符区间定位，新文字沿用第一个命中 run 的格式
- 支持单条规则或多条规则（dict）
- 支持单文件 / 整个文件夹批量处理，可选另存到输出目录，原文件保持不变
- 页眉、页脚、表格内文字都可替换

## 安装依赖

```bash
pip install python-docx
```

## 调用方式

### 单个文件

```python
from contributors.LycheeTang.docx_replace import docx_replace

# 直接把原文件里的「旧公司名」改成「新公司名」
count = docx_replace('合同.docx', '旧公司名', '新公司名')

# 另存为新文件，原文件不变
docx_replace('合同.docx', '旧公司名', '新公司名', output_file='合同_修改后.docx')

# 多条规则一次替换
docx_replace('报告.docx', {'2025年': '2026年', '100元': '200元'})
```

### 批量处理文件夹

```python
from contributors.LycheeTang.docx_replace import docx_batch_replace

result = docx_batch_replace('待处理文档', '旧公司名', '新公司名', output_dir='输出文档')
print(result['total_files'], result['changed_files'], result['total_replacements'])
```

### 命令行

```bash
python contributors/LycheeTang/docx_replace.py ./docs 旧公司名 新公司名 --output-dir ./out
```

## 参数说明

### `docx_replace(input_file, old_text, new_text=None, output_file=None, include_headers=True, include_footers=True)`

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `input_file` | str | 是 | - | 输入 `.docx` 文件路径 |
| `old_text` | str / dict | 是 | - | 要查找的文字；传 dict 表示多条规则 |
| `new_text` | str | 否 | None | 替换后的文字，传空字符串表示删除 |
| `output_file` | str | 否 | None | 输出路径；不传则直接修改原文件 |
| `include_headers` | bool | 否 | True | 是否替换页眉 |
| `include_footers` | bool | 否 | True | 是否替换页脚 |

返回值：`int`，完成的替换次数。

### `docx_batch_replace(input_path, old_text, new_text=None, output_dir=None, recursive=True, include_headers=True, include_footers=True)`

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `input_path` | str | 是 | - | 输入文件夹或单个 `.docx` 文件 |
| `old_text` | str / dict | 是 | - | 要查找的文字，或多条规则 |
| `new_text` | str | 否 | None | 替换后的文字 |
| `output_dir` | str | 否 | None | 输出文件夹；不传则直接修改原文件 |
| `recursive` | bool | 否 | True | 是否处理子文件夹 |
| `include_headers` | bool | 否 | True | 是否替换页眉 |
| `include_footers` | bool | 否 | True | 是否替换页脚 |

返回值：`dict`，包含 `total_files`、`changed_files`、`total_replacements` 和逐文件明细 `details`。

## 测试

```bash
python -m unittest contributors.LycheeTang.test_docx_replace -v
```
