# -*- coding:utf-8 -*-
"""PowerPoint processing functionality module.

PowerPoint处理功能模块。

This module provides PowerPoint file processing capabilities including format conversion,
file merging, and more.

该模块提供了PowerPoint文件处理功能，包括格式转换、文件合并等。

Author:
    程序员晚枫

Project:
    https://www.python-office.com
"""

from office.exceptions import MissingDependencyError


def _load_poppt():
    try:
        import poppt
    except ModuleNotFoundError as exc:
        if exc.name != "poppt":
            raise
        raise MissingDependencyError(
            "PPT处理功能依赖 poppt，该功能仅支持安装了 Microsoft PowerPoint "
            "和 poppt 的 Windows 环境。"
        ) from exc
    return poppt


def ppt2pdf(path: str, output_path=r'./'):
    """Convert PowerPoint to PDF.
    
    将PPT转换为PDF。
    
    Args:
        path (str): PowerPoint file path / PPT文件路径
        output_path (str, optional): output PDF file path / 输出PDF文件路径。Default / 默认: current directory / 当前目录
    
    Returns:
        None
    """
    poppt = _load_poppt()
    poppt.ppt2pdf(path=path, output_path=output_path)


def ppt2img(input_path: str, output_path=r'./', merge: bool = False):
    """Convert PowerPoint to images, can convert to long image.
    
    将PPT转换为图片，可以转为长图。
    
    Args:
        input_path (str): PowerPoint file location / 存放PPT的位置。For single file, write file path / 转换单个文件可以写文件的路径; for folder, write folder path / 转换文件夹可以写文件夹的路径
        output_path (str, optional): storage location for result images / 结果图片的存储位置。Default / 默认: current directory / 当前目录
        merge (bool, optional): True converts to 1 image / True转为1张图片, False converts to multiple images / False转为多张图片。Default / 默认: False
    
    Returns:
        None
    """
    poppt = _load_poppt()
    poppt.ppt2img(input_path=input_path, output_path=output_path, merge=merge)


def merge4ppt(input_path: str, output_path=r'./', output_name: str = 'merge4ppt.pptx'):
    """Merge multiple PowerPoint files.
    
    合并多个PPT文件。
    
    Args:
        input_path (str): input PowerPoint file path / 输入PPT文件路径
        output_path (str, optional): output PowerPoint file path / 输出PPT文件路径。Default / 默认: current directory / 当前目录
        output_name (str, optional): merged PowerPoint filename / 合并后的PPT文件名。Default / 默认: 'merge4ppt.pptx'
    
    Returns:
        None
    """
    poppt = _load_poppt()
    poppt.merge4ppt(input_path=input_path, output_path=output_path, output_name=output_name)
