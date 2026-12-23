import logging
# import traceback
from datetime import datetime
from functools import wraps


# 统一的异常输出
from office.lib.conf.CONST import SPLIT_LINE

logger = logging.getLogger('office')


def except_dec(msg='异常原因', raise_exc=True):
    """统一捕获并处理函数异常的装饰器。

    异常发生时：
    1. 用日志记录完整堆栈（``logger.exception``），便于排查与接入日志收集；
    2. 保留面向零基础用户的友好提示输出；
    3. 默认把原异常重新抛出（``raise_exc=True``），调用者可区分
       「函数正常返回 None」和「函数内部出错」；若需要沿用旧行为
       「吞掉异常并返回 None」，传 ``raise_exc=False``。

    Args:
        msg (str): 自定义的异常提示信息
        raise_exc (bool): 记录并提示后是否重新抛出异常，默认 True
    """

    # msg用于自定义函数的提示信息
    def except_execute(func):
        @wraps(func)
        def execept_print(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.exception('python-office 函数 %s 执行异常：%s', func.__name__, e)
                print('=' * 30)

                print('糟糕，你的程序出现了异常')
                print(
                    f'>>>异常时间：\t{datetime.now()}\n>>>异常函数：\t{func.__name__}\n>>>{msg}：\t{e}')

                print('别慌，你的异常也许【群友也遇到过】 → https://www.python4office.cn/wechat-group/')
                print('当然，也可以免费【加入星球，向我提问】 → http://t.cn/A6qeZpVt')

                print(SPLIT_LINE)

                # print(f'{sign}{traceback.format_exc()}{sign}')
                if raise_exc:
                    raise

        return execept_print

    return except_execute
