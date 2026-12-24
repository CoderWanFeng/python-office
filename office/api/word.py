# -*- coding: UTF-8 -*-
"""Word processing functionality module.

Word处理功能模块。

This module provides Word document processing capabilities including format conversion,
file merging, image extraction, and more.

该模块提供了Word文档处理功能，包括格式转换、文件合并、图片提取等。

Author:
    程序员晚枫

Project:
    https://www.python-office.com
"""
from pathlib import Path

from office.exceptions import MissingDependencyError


def _load_poword():
    try:
        import poword
    except ModuleNotFoundError as exc:
        if exc.name != "poword":
            raise
        raise MissingDependencyError(
            "Word处理功能依赖 poword，该功能仅支持安装了 Microsoft Word "
            "和 poword 的 Windows 环境。"
        ) from exc
    return poword


def docx2pdf(path: str, output_path: str = None):
    """Convert Word to PDF.
    
    将Word转换为PDF。
    
    Args:
        path (str): Word file location / Word文件的位置。Supports batch processing / 支持批量处理: fill in folder location / 填写文件夹位置
        output_path (str, optional): output location after conversion / 转换后的输出位置。Will be created automatically if not exists / 如果不存在会自动创建
    
    Returns:
        None
    """
    if output_path is None:
        output_path = path
    poword = _load_poword()
    poword.docx2pdf(path=path, output_path=output_path)

def merge4docx(input_path: str, output_path: str, new_word_name: str = 'merge4docx'):
    """Merge multiple Docx files into one file.
    
    合并多个Docx文件为一个文件。
    
    Args:
        input_path (str): input file path / 输入文件的路径。Can be a single file or folder path / 可以是单个文件或文件夹路径
        output_path (str): output path for merged file / 输出合并后文件的路径
        new_word_name (str, optional): name of merged new file / 合并后新文件的名称。Default / 默认: 'merge4docx'
    
    Returns:
        None
    """
    poword = _load_poword()
    poword.merge4docx(input_path=input_path, output_path=output_path, new_word_name=new_word_name)


def doc2docx(input_path: str, output_path: str = r'./', output_name: str = None):
    """Convert Doc file to Docx file.
    
    将Doc文件转换为Docx文件。
    
    Args:
        input_path (str): input Doc file path / 输入Doc文件的路径
        output_path (str, optional): output Docx file path / 输出Docx文件的路径。Can be a directory or a .docx file path / 可以是目录或 .docx 文件路径。Default / 默认: current directory / 当前目录
        output_name (str, optional): output Docx file name / 输出Docx文件的名称。Default / 默认: original filename / 原文件名
    
    Returns:
        None
    """
    if output_name is None and Path(output_path).suffix.lower() == ".docx":
        output_file = Path(output_path)
        output_path = str(output_file.parent)
        output_name = output_file.name

    poword = _load_poword()
    poword.doc2docx(input_path=input_path, output_path=output_path, output_name=output_name)


def docx2doc(input_path: str, output_path: str = r'./', output_name: str = None):
    """Convert Docx file to Doc file.
    
    将Docx文件转换为Doc文件。
    
    Args:
        input_path (str): input Docx file path / 输入Docx文件的路径
        output_path (str, optional): output Doc file path / 输出Doc文件的路径。Default / 默认: current directory / 当前目录
        output_name (str, optional): output Doc file name / 输出Doc文件的名称。Default / 默认: original filename / 原文件名
    
    Returns:
        None
    """
    poword = _load_poword()
    poword.docx2doc(input_path=input_path, output_path=output_path, output_name=output_name)

def docx4imgs(word_path, img_path):
    """Extract images from Word document.
    
    从Word里提取图片。
    
    Args:
        word_path (str): Word document path / Word文档的路径
        img_path (str): storage location for extracted images / 提取图片的存储位置。Will automatically generate a subdirectory / 会自动根据word名称在指定文件夹下生成一个子目录
    
    Returns:
        None
    """
    poword = _load_poword()
    poword.docx4imgs(word_path=word_path, img_path=img_path)


# 由社区贡献并已合并进正式代码，实现位于 office/lib/word/，只依赖 python-docx。
def docx_replace(input_file: str, old_text, new_text=None, output_file: str = None,
                 include_headers: bool = True, include_footers: bool = True) -> int:
    """Find and replace text in a Word document while preserving formatting.

    在单个 Word 文档中查找并替换文字，尽量保留原有格式，支持跨 run 替换。

    Args:
        input_file (str): input .docx file / 输入 .docx 文件路径
        old_text (str | dict): text to find, or a dict of rules / 要查找的文字或规则字典
        new_text (str, optional): replacement text / 替换后的文字
        output_file (str, optional): output path, default modifies in place / 输出路径
        include_headers (bool, optional): replace in headers / 是否替换页眉
        include_footers (bool, optional): replace in footers / 是否替换页脚

    Returns:
        int: number of replacements / 替换次数
    """
    from office.lib.word.docx_replace import docx_replace as _impl
    return _impl(input_file=input_file, old_text=old_text, new_text=new_text,
                 output_file=output_file, include_headers=include_headers,
                 include_footers=include_footers)


def docx_batch_replace(input_path: str, old_text, new_text=None, output_dir: str = None,
                       recursive: bool = True, include_headers: bool = True,
                       include_footers: bool = True) -> dict:
    """Find and replace text across a folder of Word documents.

    批量在文件夹内的 Word 文档中查找并替换文字，尽量保留原有格式。

    Args:
        input_path (str): input folder or single .docx file / 输入文件夹或单个文件
        old_text (str | dict): text to find, or a dict of rules / 要查找的文字或规则字典
        new_text (str, optional): replacement text / 替换后的文字
        output_dir (str, optional): output directory / 输出目录
        recursive (bool, optional): process subdirectories / 是否处理子目录
        include_headers (bool, optional): replace in headers / 是否替换页眉
        include_footers (bool, optional): replace in footers / 是否替换页脚

    Returns:
        dict: batch result with per-file details / 包含逐文件明细的批量结果
    """
    from office.lib.word.docx_replace import docx_batch_replace as _impl
    return _impl(input_path=input_path, old_text=old_text, new_text=new_text,
                 output_dir=output_dir, recursive=recursive,
                 include_headers=include_headers, include_footers=include_footers)


def word2excel(input_path: str, output_path: str = './', mode: str = None,
               template_file: str = None, table_index=None, header: bool = True,
               include_source: bool = True, recursive: bool = True) -> dict:
    """Extract and aggregate tables from one or more Word (.docx) files into Excel.

    从单个或多个 Word (.docx) 文档中提取并汇总表格到 Excel，支持列表汇总（rows）、
    表单键值汇总（kv，可配空白模板自动定位字段）与分表导出（sheets），跨平台可用。

    Args:
        input_path (str): input .docx file or folder / 输入 .docx 文件或文件夹路径
        output_path (str, optional): output directory or .xlsx path / 输出目录或 .xlsx 路径
        mode (str, optional): aggregation mode: 'rows', 'kv', or 'sheets' / 汇总模式
        template_file (str, optional): blank .docx form template for kv mode / 空白模板路径
        table_index (int | list, optional): 0-based table index(es) to extract / 指定表格序号
        header (bool, optional): treat first row as header / 首行是否作为表头
        include_source (bool, optional): include source filename column / 是否附带来源列
        recursive (bool, optional): scan subdirectories when input_path is a folder / 是否递归子目录

    Returns:
        dict: extraction summary including output_file, files, tables_extracted and rows_written / 汇总结果
    """
    from office.lib.word.word2excel import word2excel as _impl
    return _impl(input_path=input_path, output_path=output_path, mode=mode,
                 template_file=template_file, table_index=table_index,
                 header=header, include_source=include_source,
                 recursive=recursive)
