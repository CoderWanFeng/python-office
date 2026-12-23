# -*- coding: UTF-8 -*-
"""excel_find_replace Skill - 在 Excel 单元格中批量查找并替换文本。

实现代码位于 contributors/15985799932/，该目录不随 python-office 包一起发布
（setup.cfg 的 packages = find: 只收集带 __init__.py 的目录），
所以这里用 try/except 兜底：源码仓库中可直接导入，安装包中调用时给出明确提示。

注意：贡献者目录名是纯数字，不能写成 from contributors.15985799932.excel_find_replace import ...，
因此这里使用 importlib.import_module 按模块路径导入。
"""

import importlib as _importlib

try:
    _module = _importlib.import_module('contributors.15985799932.excel_find_replace')
    excel_find_replace = _module.excel_find_replace
except ImportError as _import_error:  # pragma: no cover - 仅在安装包环境触发
    # except 块结束后 Python 会自动 del 掉 as 绑定的异常名，
    # 因此把它存到模块级变量，供下面的兜底函数保留异常链。
    _CONTRIBUTORS_IMPORT_ERROR = _import_error

    def excel_find_replace(*args, **kwargs):
        """未找到贡献者实现时的兜底函数。

        Raises:
            ImportError: 该 Skill 的实现位于源码仓库的 contributors 目录中。
        """
        raise ImportError(
            '该 Skill 的实现位于仓库的 contributors/15985799932/excel_find_replace.py，'
            '该目录不随 python-office 一起发布。'
            '请克隆源码仓库后使用，或直接复制该文件到项目中。'
        ) from _CONTRIBUTORS_IMPORT_ERROR


__all__ = ['excel_find_replace']