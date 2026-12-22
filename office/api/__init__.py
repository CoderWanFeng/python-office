# -*- coding: UTF-8 -*-
"""office.api 子包刻意保持为空，不做任何导入。

office/__init__.py 通过 PEP 562 按需加载各 api 模块。这里写 `from . import *`
（无 __all__）在 Python 3 下是空操作；写显式导入则会把全部 po* 重型依赖拖回
`import office`，破坏懒加载。请保持为空。
"""
