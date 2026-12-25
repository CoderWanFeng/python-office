# -*- coding: UTF-8 -*-
"""`po` 命令的声明式注册表。

Declarative registry of the `po` command.

注册表自包含全部参数信息：构建 argparse 解析器时无需 import 任何 ``office.api``
模块（只有真正分发调用时才延迟导入），因此 ``po --help`` 的构建过程零依赖。

每个模块条目的字段：

- ``module``：延迟导入的 ``office.api`` 模块路径
- ``help``：模块级帮助文本
- ``platforms``：``None`` 表示全平台；否则为允许的 ``sys.platform`` 列表。
  命令级 ``platforms`` 可覆盖模块级限制（例如跨平台的 Word 文档替换命令）。
- ``commands``：子命令名 -> {help, params, platforms?}

参数字段：

- ``name``：对应 api 函数的形参名（分发时按此名传 kwargs）
- ``positional``：True 为位置参数，否则为 ``--kebab-case`` 选项
- ``flag``：store_true 布尔开关（仅选项）
- ``type`` / ``nargs`` / ``default`` / ``choices`` / ``required``：直传 argparse

刻意不收录的函数：交互式或长任务（weather、net_speed_test 等）、已废弃
（open_soft 等）、参数为遗留兼容别名的（add_mark / add_watermark）。
"""

import json


def _json_arg(text):
    """把 JSON 字符串解析成 Python 对象，供结构化参数（如筛选条件）使用。"""
    return json.loads(text)


MODULES = {
    "pdf": {
        "module": "office.api.pdf",
        "help": "PDF: merge, split, convert, watermark, encrypt",
        "platforms": None,
        "commands": {
            "pdf2docx": {
                "help": "Convert PDF to docx",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "output_file", "help": "output docx file"},
                ],
            },
            "pdf2imgs": {
                "help": "Convert PDF to images",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "output_file", "help": "output image (or dir)"},
                    {"name": "merge", "flag": True,
                     "help": "merge into one long image"},
                ],
            },
            "txt2pdf": {
                "help": "Convert txt to PDF",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "TXT",
                     "help": "input txt file"},
                    {"name": "output_file", "help": "output PDF file"},
                ],
            },
            "split4pdf": {
                "help": "Split PDF by page range",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "output_file", "help": "output PDF file"},
                    {"name": "from_page", "type": int, "default": 1,
                     "help": "first page number (1-based)"},
                    {"name": "to_page", "type": int, "default": -1,
                     "help": "last page number (1-based), -1 for the last page"},
                ],
            },
            "merge2pdf": {
                "help": "Merge multiple PDF files",
                "params": [
                    {"name": "input_file_list", "positional": True, "nargs": "+",
                     "metavar": "PDF",
                     "help": "input PDF files"},
                    {"name": "output_file", "default": "merged.pdf",
                     "help": "output file"},
                ],
            },
            "del4pdf": {
                "help": "Delete pages from PDF",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "page_nums", "required": True, "nargs": "+", "type": int,
                     "metavar": "PAGE",
                     "help": "page numbers to delete (1-based)"},
                    {"name": "output_file", "help": "output PDF file"},
                ],
            },
            "encrypt4pdf": {
                "help": "Encrypt PDF with password",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "password", "required": True,
                     "help": "password"},
                    {"name": "output_file", "help": "output PDF file"},
                ],
            },
            "decrypt4pdf": {
                "help": "Decrypt PDF",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "password", "required": True,
                     "help": "password"},
                    {"name": "output_file", "help": "output PDF file"},
                ],
            },
            "add_text_watermark": {
                "help": "Add text watermark",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "text", "default": "python-office",
                     "help": "watermark text"},
                    {"name": "output_file", "help": "output PDF file"},
                    {"name": "fontname", "default": "Helvetica",
                     "help": "font name"},
                    {"name": "fontsize", "type": int, "default": 12,
                     "help": "font size"},
                ],
            },
            "add_img_water": {
                "help": "Add image watermark",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "mark_file", "required": True,
                     "help": "watermark image"},
                    {"name": "output_file", "help": "output PDF file"},
                ],
            },
            "add_watermark_by_parameters": {
                "help": "Add watermark by parameters",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "PDF",
                     "help": "input PDF file"},
                    {"name": "mark_str", "required": True,
                     "help": "watermark text"},
                    {"name": "output_file", "help": "output PDF file"},
                ],
            },
        },
    },
    "excel": {
        "module": "office.api.excel",
        "help": "Excel: fake data, merge/split, convert, search, clean, diff",
        "platforms": None,
        "commands": {
            "fake2excel": {
                "help": "Create Excel with fake data",
                "params": [
                    {"name": "columns", "nargs": "+", "default": ["name"],
                     "metavar": "COL",
                     "help": "column names"},
                    {"name": "rows", "type": int, "default": 1,
                     "help": "number of rows"},
                    {"name": "path", "default": "./fake2excel.xlsx",
                     "help": "output file"},
                    {"name": "language", "default": "zh_CN",
                     "choices": ["zh_CN", "english"],
                     "help": "data language"},
                ],
            },
            "merge2excel": {
                "help": "Merge Excel files (one sheet each)",
                "params": [
                    {"name": "dir_path", "positional": True, "metavar": "DIR",
                     "help": "input directory"},
                    {"name": "output_file", "default": "merge2excel.xlsx",
                     "help": "output file"},
                ],
            },
            "sheet2excel": {
                "help": "Split sheets into files",
                "params": [
                    {"name": "file_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                ],
            },
            "merge2sheet": {
                "help": "Merge files into one sheet",
                "params": [
                    {"name": "dir_path", "positional": True, "metavar": "DIR",
                     "help": "input directory"},
                    {"name": "output_sheet_name",
                     "help": "sheet name to merge (default: merge by existing sheet names)"},
                    {"name": "output_excel_name", "default": "merge2sheet",
                     "help": "output file name"},
                ],
            },
            "find_excel_data": {
                "help": "Search content in Excel files",
                "params": [
                    {"name": "search_key", "positional": True, "metavar": "KEY",
                     "help": "search key"},
                    {"name": "target_dir", "positional": True, "metavar": "DIR",
                     "help": "directory to search"},
                ],
            },
            "split_excel_by_column": {
                "help": "Split Excel by column values",
                "params": [
                    {"name": "filepath", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "column", "positional": True, "type": int, "metavar": "COL",
                     "help": "column index (1-based)"},
                    {"name": "worksheet_name",
                     "help": "worksheet name"},
                ],
            },
            "excel2pdf": {
                "help": "Convert Excel to PDF",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "pdf_path", "positional": True, "metavar": "PDF",
                     "help": "output PDF file"},
                    {"name": "sheet_id", "type": int, "default": 0,
                     "help": "sheet index (0-based)"},
                ],
            },
            "excel2csv": {
                "help": "Export a worksheet to CSV",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "output_dir",
                     "help": "output directory"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "encoding", "default": "utf-8-sig",
                     "help": "CSV encoding"},
                    {"name": "delimiter", "default": ",",
                     "help": "CSV delimiter"},
                ],
            },
            "excel2json": {
                "help": "Convert a worksheet to JSON",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "orient", "default": "records",
                     "choices": ["records", "columns", "values"],
                     "help": "JSON structure"},
                    {"name": "output_path",
                     "help": "output JSON file"},
                    {"name": "indent", "type": int, "default": 2,
                     "help": "JSON indentation"},
                    {"name": "ensure_ascii", "type": "bool", "default": False,
                     "help": "escape non-ASCII characters"},
                ],
            },
            "excel_column_stats": {
                "help": "Summarize fill rate and value distribution per column",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "top_n", "type": int, "default": 5,
                     "help": "top N frequent values for text columns"},
                ],
            },
            "excel_dedupe": {
                "help": "Deduplicate rows by the given columns",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "key_columns", "nargs": "+", "metavar": "COL",
                     "help": "columns used to detect duplicates"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "keep", "default": "first",
                     "choices": ["first", "last"],
                     "help": "which duplicate to keep"},
                    {"name": "case_sensitive", "type": "bool", "default": True,
                     "help": "case sensitive comparison"},
                    {"name": "output_path",
                     "help": "output Excel file"},
                ],
            },
            "excel_diff": {
                "help": "Compare two Excel workbooks",
                "params": [
                    {"name": "before_path", "positional": True, "metavar": "XLSX",
                     "help": "original Excel file"},
                    {"name": "after_path", "positional": True, "metavar": "XLSX",
                     "help": "updated Excel file"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "key_column",
                     "help": "key column for row matching"},
                    {"name": "ignore_case", "type": "bool", "default": False,
                     "help": "ignore case when comparing"},
                    {"name": "output_path",
                     "help": "output Excel file for the diff"},
                ],
            },
            "excel_filter": {
                "help": "Filter rows by conditions and export matched rows",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "conditions", "type": _json_arg, "required": True,
                     "metavar": "JSON",
                     "help": "conditions as JSON, e.g. '[{\"column\":\"amount\",\"op\":\">\",\"value\":100}]'"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "match_all", "type": "bool", "default": True,
                     "help": "all conditions must match (AND), otherwise any (OR)"},
                    {"name": "output_path",
                     "help": "output Excel file for matched rows"},
                    {"name": "preview_limit", "type": int, "default": 10,
                     "help": "preview row count"},
                ],
            },
            "excel_find_replace": {
                "help": "Find and replace text in cells",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "find", "positional": True, "metavar": "TEXT",
                     "help": "text to find"},
                    {"name": "replace", "default": "",
                     "help": "replacement text"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "use_regex", "type": "bool", "default": False,
                     "help": "treat find as a regular expression"},
                    {"name": "case_sensitive", "type": "bool", "default": True,
                     "help": "case sensitive matching"},
                    {"name": "whole_cell", "type": "bool", "default": False,
                     "help": "match whole cell only"},
                    {"name": "include_formulas", "type": "bool", "default": False,
                     "help": "also replace inside formulas"},
                    {"name": "output_path",
                     "help": "output Excel file"},
                ],
            },
            "excel_sort": {
                "help": "Sort rows by one or more columns",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "sort_columns", "nargs": "+", "metavar": "COL",
                     "required": True,
                     "help": "columns to sort by, highest priority first"},
                    {"name": "ascending", "type": "bool", "default": True,
                     "help": "ascending order"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "output_path",
                     "help": "output Excel file"},
                    {"name": "preview_limit", "type": int, "default": 10,
                     "help": "preview row count"},
                ],
            },
            "excel2word": {
                "help": "Convert worksheets to Word tables",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory or .docx path"},
                    {"name": "sheet_names", "nargs": "+", "metavar": "SHEET",
                     "help": "worksheets to convert (default: all visible)"},
                    {"name": "header", "type": "bool", "default": True,
                     "help": "bold the header row"},
                    {"name": "table_style", "default": "Table Grid",
                     "help": "Word table style"},
                ],
            },
        },
    },
    "tools": {
        "module": "office.api.tools",
        "help": "Utilities: translate, URL-to-IP, QR code, password",
        "platforms": None,
        "commands": {
            "url2ip": {
                "help": "Resolve URL to IP address",
                "params": [
                    {"name": "url", "positional": True, "metavar": "URL",
                     "help": "URL or domain"},
                ],
            },
            "transtools": {
                "help": "Translate text",
                "params": [
                    {"name": "to_lang", "positional": True, "metavar": "LANG",
                     "help": "target language"},
                    {"name": "content", "positional": True, "metavar": "TEXT",
                     "help": "content to translate"},
                    {"name": "from_lang", "default": "zh",
                     "help": "source language"},
                ],
            },
            "qrcodetools": {
                "help": "Generate QR code for URL",
                "params": [
                    {"name": "url", "positional": True, "metavar": "URL",
                     "help": "URL to encode"},
                    {"name": "output", "default": "./qrcode_img.png",
                     "help": "output image"},
                ],
            },
            "passwordtools": {
                "help": "Generate random password",
                "params": [
                    {"name": "len", "type": int, "default": 8,
                     "help": "password length"},
                ],
            },
            "lottery8ticket": {
                "help": "Random lottery numbers",
                "params": [],
            },
            "create_article": {
                "help": "Generate an article",
                "params": [
                    {"name": "theme", "positional": True, "metavar": "THEME",
                     "help": "article theme"},
                    {"name": "line_num", "type": int, "default": 200,
                     "help": "number of lines"},
                ],
            },
        },
    },
    "image": {
        "module": "office.api.image",
        "help": "Image: compress, watermark, download, word cloud, QR, sketch",
        "platforms": None,
        "commands": {
            "compress_image": {
                "help": "Compress an image",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "IMG",
                     "help": "input image"},
                    {"name": "output_file", "default": "./compress_img.jpg",
                     "help": "output image"},
                    {"name": "quality", "type": int, "default": 95,
                     "help": "compression quality (0-95)"},
                ],
            },
            "add_watermark": {
                "help": "Add text watermark",
                "params": [
                    {"name": "file", "positional": True, "metavar": "IMG",
                     "help": "input image"},
                    {"name": "mark", "positional": True, "metavar": "TEXT",
                     "help": "watermark text"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "color", "default": "#eaeaea",
                     "help": "watermark color"},
                    {"name": "size", "type": int, "default": 30,
                     "help": "font size"},
                    {"name": "opacity", "type": float, "default": 0.35,
                     "help": "opacity"},
                    {"name": "space", "type": int, "default": 200,
                     "help": "watermark spacing"},
                    {"name": "angle", "type": int, "default": 30,
                     "help": "rotation angle"},
                ],
            },
            "img2Cartoon": {
                "help": "Image to cartoon style (Baidu API)",
                "params": [
                    {"name": "path", "positional": True, "metavar": "IMG",
                     "help": "input image"},
                    {"name": "client_api", "required": True,
                     "help": "Baidu API key"},
                    {"name": "client_secret", "required": True,
                     "help": "Baidu secret key"},
                ],
            },
            "down4img": {
                "help": "Download an image",
                "params": [
                    {"name": "url", "positional": True, "metavar": "URL",
                     "help": "image URL"},
                    {"name": "output_path", "default": ".",
                     "help": "output directory"},
                    {"name": "output_name", "default": "down4img",
                     "help": "output file name"},
                    {"name": "type", "default": "jpg",
                     "help": "image format"},
                ],
            },
            "txt2wordcloud": {
                "help": "Text to word cloud",
                "params": [
                    {"name": "filename", "positional": True, "metavar": "TXT",
                     "help": "input text file"},
                    {"name": "color", "default": "white",
                     "help": "background color"},
                    {"name": "result_file", "default": "your_wordcloud.png",
                     "help": "output image"},
                ],
            },
            "pencil4img": {
                "help": "Image to pencil sketch",
                "params": [
                    {"name": "input_img", "positional": True, "metavar": "IMG",
                     "help": "input image"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name", "default": "pencil4img.jpg",
                     "help": "output file name"},
                ],
            },
            "decode_qrcode": {
                "help": "Decode a QR code",
                "params": [
                    {"name": "qrcode_path", "positional": True, "metavar": "IMG",
                     "help": "QR code image"},
                ],
            },
            "del_watermark": {
                "help": "Remove image watermark",
                "params": [
                    {"name": "input_image", "positional": True, "metavar": "IMG",
                     "help": "input image"},
                    {"name": "output_image", "default": "./del_water_mark.jpg",
                     "help": "output image"},
                ],
            },
        },
    },
    "file": {
        "module": "office.api.file",
        "help": "File management: batch rename, search, group, list export",
        "platforms": None,
        "commands": {
            "replace4filename": {
                "help": "Batch replace in file names",
                "params": [
                    {"name": "path", "positional": True, "metavar": "PATH",
                     "help": "directory or file"},
                    {"name": "del_content", "positional": True, "metavar": "TEXT",
                     "help": "content to remove"},
                    {"name": "replace_content", "default": "",
                     "help": "replacement content"},
                    {"name": "dir_rename", "type": "bool", "default": True,
                     "help": "rename directories"},
                    {"name": "file_rename", "type": "bool", "default": True,
                     "help": "rename files"},
                    {"name": "suffix", "help": "file suffix filter"},
                ],
            },
            "file_name_insert_content": {
                "help": "Insert content into file name",
                "params": [
                    {"name": "file_path", "positional": True, "metavar": "PATH",
                     "help": "file path"},
                    {"name": "insert_position", "positional": True, "type": int,
                     "metavar": "POS",
                     "help": "insert position"},
                    {"name": "insert_content", "positional": True, "metavar": "TEXT",
                     "help": "content to insert"},
                ],
            },
            "file_name_add_prefix": {
                "help": "Add prefix to file name",
                "params": [
                    {"name": "file_path", "positional": True, "metavar": "PATH",
                     "help": "file path"},
                    {"name": "prefix_content", "required": True,
                     "help": "prefix content"},
                ],
            },
            "file_name_add_postfix": {
                "help": "Add postfix to file name",
                "params": [
                    {"name": "file_path", "positional": True, "metavar": "PATH",
                     "help": "file path"},
                    {"name": "postfix_content", "required": True,
                     "help": "postfix content"},
                ],
            },
            "output_file_list_to_excel": {
                "help": "Export file list to Excel",
                "params": [
                    {"name": "dir_path", "positional": True, "metavar": "DIR",
                     "help": "directory"},
                ],
            },
            "search_specify_type_file": {
                "help": "Search files by type",
                "params": [
                    {"name": "file_path", "positional": True, "metavar": "DIR",
                     "help": "directory to search"},
                    {"name": "file_type", "required": True,
                     "help": "file type"},
                ],
            },
            "group_by_name": {
                "help": "Group files by name",
                "params": [
                    {"name": "path", "positional": True, "metavar": "DIR",
                     "help": "directory"},
                    {"name": "output_path", "help": "output directory"},
                    {"name": "del_old_file", "type": "bool",
                     "help": "delete old files"},
                ],
            },
            "get_files": {
                "help": "Find files by name/suffix",
                "params": [
                    {"name": "path", "positional": True, "metavar": "DIR",
                     "help": "directory to search"},
                    {"name": "name", "default": "",
                     "help": "name contains"},
                    {"name": "suffix", "help": "suffix filter"},
                    {"name": "sub", "flag": True,
                     "help": "include subdirectories"},
                    {"name": "level", "type": int, "default": 0,
                     "help": "subdirectory level"},
                ],
            },
            "batch_rename_by_excel": {
                "help": "Rename files by names listed in Excel",
                "params": [
                    {"name": "excel_path", "positional": True, "metavar": "XLSX",
                     "help": "Excel file with the old and new names"},
                    {"name": "folder_path", "positional": True, "metavar": "DIR",
                     "help": "directory containing the files"},
                    {"name": "old_name_column", "default": "原文件名",
                     "help": "header of the old name column"},
                    {"name": "new_name_column", "default": "新文件名",
                     "help": "header of the new name column"},
                    {"name": "sheet_name",
                     "help": "worksheet name (default: first sheet)"},
                    {"name": "dry_run", "flag": True,
                     "help": "only report the planned renames"},
                ],
            },
        },
    },
    "markdown": {
        "module": "office.api.markdown",
        "help": "Markdown processing",
        "platforms": None,
        "commands": {
            "excel2markdown": {
                "help": "Excel to Markdown table",
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "XLSX",
                     "help": "input Excel file"},
                    {"name": "output_file", "default": "./excel2markdown.md",
                     "help": "output file"},
                    {"name": "sheet_name", "help": "sheet name"},
                ],
            },
        },
    },
    "finance": {
        "module": "office.api.finance",
        "help": "T+0 trading cost",
        "platforms": None,
        "commands": {
            "t0": {
                "help": "T+0 profit calculation",
                "params": [
                    {"name": "buy_price", "positional": True, "type": float,
                     "metavar": "BUY",
                     "help": "buy price"},
                    {"name": "sale_price", "positional": True, "type": float,
                     "metavar": "SALE",
                     "help": "sale price"},
                    {"name": "shares", "positional": True, "type": int,
                     "metavar": "N",
                     "help": "number of shares"},
                    {"name": "w_rate", "type": float, "default": 0.00025,
                     "help": "commission rate"},
                    {"name": "min_rate", "type": float, "default": 5,
                     "help": "minimum commission"},
                    {"name": "stamp_tax", "type": float, "default": 0.001,
                     "help": "stamp tax"},
                ],
            },
        },
    },
    "word": {
        "module": "office.api.word",
        "help": "Word: convert to PDF, merge, doc/docx convert, extract images, replace",
        "platforms": ["win32"],
        "commands": {
            "docx2pdf": {
                "help": "Convert Word to PDF",
                "params": [
                    {"name": "path", "positional": True, "metavar": "DOCX",
                     "help": "input Word file or folder (batch)"},
                    {"name": "output_path",
                     "help": "output PDF file or folder (default: same as input)"},
                ],
            },
            "merge4docx": {
                "help": "Merge multiple docx files",
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "PATH",
                     "help": "input file or folder path"},
                    {"name": "output_path", "positional": True, "metavar": "DIR",
                     "help": "output directory for merged file"},
                    {"name": "new_word_name", "default": "merge4docx",
                     "help": "name of merged new file"},
                ],
            },
            "doc2docx": {
                "help": "Convert Doc file to Docx file",
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "DOC",
                     "help": "input Doc file path"},
                    {"name": "output_path", "default": "./",
                     "help": "output Docx path (dir or .docx file)"},
                    {"name": "output_name",
                     "help": "output Docx file name"},
                ],
            },
            "docx2doc": {
                "help": "Convert Docx file to Doc file",
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "DOCX",
                     "help": "input Docx file path"},
                    {"name": "output_path", "default": "./",
                     "help": "output Doc file path"},
                    {"name": "output_name",
                     "help": "output Doc file name"},
                ],
            },
            "docx4imgs": {
                "help": "Extract images from Word document",
                "params": [
                    {"name": "word_path", "positional": True, "metavar": "DOCX",
                     "help": "Word document path"},
                    {"name": "img_path", "positional": True, "metavar": "DIR",
                     "help": "storage location for extracted images"},
                ],
            },
            "docx_replace": {
                "help": "Replace text in a docx file keeping the formatting",
                "platforms": None,
                "params": [
                    {"name": "input_file", "positional": True, "metavar": "DOCX",
                     "help": "input docx file"},
                    {"name": "old_text", "positional": True, "metavar": "OLD",
                     "help": "text to replace"},
                    {"name": "new_text", "positional": True, "metavar": "NEW",
                     "help": "replacement text"},
                    {"name": "output_file",
                     "help": "output docx file (default: overwrite the input file)"},
                    {"name": "include_headers", "type": "bool", "default": True,
                     "help": "also replace in headers"},
                    {"name": "include_footers", "type": "bool", "default": True,
                     "help": "also replace in footers"},
                ],
            },
            "docx_batch_replace": {
                "help": "Replace text in docx files under a folder",
                "platforms": None,
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "DIR",
                     "help": "input docx file or folder"},
                    {"name": "old_text", "positional": True, "metavar": "OLD",
                     "help": "text to replace"},
                    {"name": "new_text", "positional": True, "metavar": "NEW",
                     "help": "replacement text"},
                    {"name": "output_dir",
                     "help": "output directory (default: alongside each input)"},
                    {"name": "recursive", "type": "bool", "default": True,
                     "help": "walk sub folders"},
                    {"name": "include_headers", "type": "bool", "default": True,
                     "help": "also replace in headers"},
                    {"name": "include_footers", "type": "bool", "default": True,
                     "help": "also replace in footers"},
                ],
            },
        },
    },
    "ppt": {
        "module": "office.api.ppt",
        "help": "PPT: convert to PDF/images, merge",
        "platforms": ["win32"],
        "commands": {
            "ppt2pdf": {
                "help": "Convert PowerPoint to PDF",
                "params": [
                    {"name": "path", "positional": True, "metavar": "PPT",
                     "help": "input PowerPoint file path"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory for PDF (default: current directory)"},
                ],
            },
            "ppt2img": {
                "help": "Convert PowerPoint to images",
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "PPT",
                     "help": "input PowerPoint file or folder path"},
                    {"name": "output_path", "default": "./",
                     "help": "storage location for result images (default: current directory)"},
                    {"name": "merge", "flag": True,
                     "help": "merge into one long image"},
                ],
            },
            "merge4ppt": {
                "help": "Merge multiple PowerPoint files",
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "PATH",
                     "help": "input folder containing PPT files to merge"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory for merged file (default: current directory)"},
                    {"name": "output_name", "default": "merge4ppt.pptx",
                     "help": "merged PowerPoint filename"},
                ],
            },
        },
    },
    "video": {
        "module": "office.api.video",
        "help": "Video: convert, watermark, text-to-speech, edit and merge",
        "platforms": None,
        "commands": {
            "video2mp3": {
                "help": "Extract audio from video as MP3",
                "params": [
                    {"name": "path", "positional": True, "metavar": "VIDEO",
                     "help": "input video file"},
                    {"name": "mp3_name", "help": "output MP3 file name"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                ],
            },
            "audio2txt": {
                "help": "Speech recognition: audio to text",
                "params": [
                    {"name": "audio_path", "positional": True, "metavar": "AUDIO",
                     "help": "input audio file (max 5MB)"},
                    {"name": "appid", "required": True,
                     "help": "speech recognition API appid"},
                    {"name": "secret_id", "required": True,
                     "help": "speech recognition API secret id"},
                    {"name": "secret_key", "required": True,
                     "help": "speech recognition API secret key"},
                ],
            },
            "mark2video": {
                "help": "Add text watermark to video",
                "params": [
                    {"name": "video_path", "positional": True, "metavar": "VIDEO",
                     "help": "input video file"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name", "default": "mark2video.mp4",
                     "help": "output file name (include .mp4)"},
                    {"name": "mark_str", "default": "www.python-office.com",
                     "help": "watermark text (English only)"},
                    {"name": "font_size", "type": int, "default": 28,
                     "help": "watermark font size"},
                    {"name": "font_type", "default": "Arial",
                     "help": "watermark font type"},
                    {"name": "font_color", "default": "white",
                     "help": "watermark font color"},
                ],
            },
            "txt2mp3": {
                "help": "Convert text to speech (MP3)",
                "params": [
                    {"name": "content", "default": "程序员晚枫",
                     "help": "text to convert"},
                    {"name": "file",
                     "help": "text file to read (highest priority)"},
                    {"name": "mp3", "default": "./程序员晚枫.mp3",
                     "help": "output MP3 file (None to skip saving)"},
                    {"name": "speak", "type": "bool", "default": True,
                     "help": "read aloud (true/false)"},
                ],
            },
            "cut_video": {
                "help": "Cut a video segment",
                "params": [
                    {"name": "video_path", "positional": True, "metavar": "VIDEO",
                     "help": "input video file"},
                    {"name": "start_time", "default": 0,
                     "help": "start time in seconds or HH:MM:SS"},
                    {"name": "end_time",
                     "help": "end time in seconds or HH:MM:SS"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name",
                     "help": "output file name"},
                ],
            },
            "cut_audio": {
                "help": "Cut an audio segment",
                "params": [
                    {"name": "audio_path", "positional": True, "metavar": "AUDIO",
                     "help": "input audio file"},
                    {"name": "start_time", "default": 0,
                     "help": "start time in seconds or HH:MM:SS"},
                    {"name": "end_time",
                     "help": "end time in seconds or HH:MM:SS"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name",
                     "help": "output file name"},
                ],
            },
            "crop_video": {
                "help": "Crop a video region",
                "params": [
                    {"name": "video_path", "positional": True, "metavar": "VIDEO",
                     "help": "input video file"},
                    {"name": "x1", "type": int, "default": 0,
                     "help": "left x coordinate"},
                    {"name": "y1", "type": int, "default": 0,
                     "help": "top y coordinate"},
                    {"name": "x2", "type": int,
                     "help": "right x coordinate"},
                    {"name": "y2", "type": int,
                     "help": "bottom y coordinate"},
                    {"name": "width", "type": int,
                     "help": "crop width"},
                    {"name": "height", "type": int,
                     "help": "crop height"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name",
                     "help": "output file name"},
                ],
            },
            "concat_videos": {
                "help": "Concatenate videos in sequence",
                "params": [
                    {"name": "video_list", "positional": True, "nargs": "+",
                     "metavar": "VIDEO",
                     "help": "input video files"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name", "default": "concat_video.mp4",
                     "help": "output file name"},
                ],
            },
            "concat_audios": {
                "help": "Concatenate audios in sequence",
                "params": [
                    {"name": "audio_list", "positional": True, "nargs": "+",
                     "metavar": "AUDIO",
                     "help": "input audio files"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name", "default": "concat_audio.mp3",
                     "help": "output file name"},
                ],
            },
            "add_audio_to_video": {
                "help": "Add or replace the audio track of a video",
                "params": [
                    {"name": "video_path", "positional": True, "metavar": "VIDEO",
                     "help": "input video file"},
                    {"name": "audio_path", "positional": True, "metavar": "AUDIO",
                     "help": "input audio file"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_name",
                     "help": "output file name"},
                ],
            },
        },
    },
    "web": {
        "module": "office.api.web",
        "help": "Web: save a web page as an ebook",
        "platforms": None,
        "commands": {
            "url2ebook": {
                "help": "Save a web page as an ebook",
                "params": [
                    {"name": "url", "positional": True, "metavar": "URL",
                     "help": "web page URL"},
                    {"name": "tile", "positional": True, "metavar": "TITLE",
                     "help": "ebook title"},
                ],
            },
        },
    },
    "ocr": {
        "module": "office.api.ocr",
        "help": "OCR: recognize VAT invoices into an Excel file",
        "platforms": None,
        "commands": {
            "VatInvoiceOCR2Excel": {
                "help": "Recognize VAT invoice fields into an Excel file (Baidu OCR)",
                "params": [
                    {"name": "input_path", "positional": True, "metavar": "IMAGE",
                     "help": "invoice image or folder"},
                    {"name": "output_path", "default": "./",
                     "help": "output directory"},
                    {"name": "output_excel", "default": "VatInvoiceOCR2Excel.xlsx",
                     "help": "output Excel file name"},
                    {"name": "img_url", "help": "online invoice image URL"},
                    {"name": "id", "help": "Baidu OCR API id"},
                    {"name": "key", "help": "Baidu OCR API key"},
                    {"name": "file_name", "type": "bool", "default": False,
                     "help": "use the image file name as sheet name"},
                    {"name": "trans", "type": "bool", "default": False,
                     "help": "translate the recognition result"},
                ],
            },
        },
    },
    # 微信模块只收录一次性的发送动作：chat_robot / chat_by_keywords /
    # receive_message 是常驻循环，group_send 依赖手动确认的群发界面，
    # send_message_by_time 会阻塞到预定时间，都按本文件头部的约定不予收录。
    "wechat": {
        "module": "office.api.wechat",
        "help": "WeChat: send a message or a file (Windows only)",
        "platforms": ["win32"],
        "commands": {
            "send_message": {
                "help": "Send a message to a contact",
                "params": [
                    {"name": "who", "positional": True, "metavar": "NAME",
                     "help": "contact name"},
                    {"name": "message", "positional": True, "metavar": "TEXT",
                     "help": "message content"},
                ],
            },
            "send_file": {
                "help": "Send a file to a contact",
                "params": [
                    {"name": "who", "positional": True, "metavar": "NAME",
                     "help": "contact name"},
                    {"name": "file", "positional": True, "metavar": "PATH",
                     "help": "file to send"},
                ],
            },
        },
    },
}
