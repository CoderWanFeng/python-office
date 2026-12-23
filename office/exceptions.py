# -*- coding: UTF-8 -*-
"""python-office 统一异常体系。

用户想统一捕获「python-office 抛出的错误」时，只需要::

    from office.exceptions import OfficeError
    try:
        ...
    except OfficeError:
        ...

所有自定义异常都继承自 ``OfficeError``，同时尽量保留底层异常类型作为基类，
确保既有的 ``except ModuleNotFoundError`` / ``except ImportError`` 等写法不受影响。
"""


class OfficeError(Exception):
    """python-office 所有自定义异常的基类。"""


class MissingDependencyError(OfficeError, ModuleNotFoundError):
    """可选依赖缺失时抛出。

    同时继承 ``OfficeError`` 与 ``ModuleNotFoundError``：
    调用方既可以用 ``except OfficeError`` 统一兜底，也可以用原有的
    ``except ModuleNotFoundError`` / ``except ImportError`` 精确捕获。
    """
