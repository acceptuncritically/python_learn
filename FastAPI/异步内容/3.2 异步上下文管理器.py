# 异步上下文管理器中包括 打开数据库__aenter__  内部函数 关闭数据库__aexit__
import asyncio

class AsyncContextManager:
    def __init__(self):
        self.conn = None

    async def do_something(self):
        # 异步操作数据库
        return 666

    async def __aenter__(self):
        # 异步链接数据库
        self.conn = await asyncio.sleep(1)
        return self

    async def __aexit__(self, exc_type, exc, tb):
        # 异步关闭数据库链接
        await asyncio.sleep(1)

async def func():
    # 通过异步打开
    async with AsyncContextManager() as f:
        result = await f.do_something()
        print(result)

asyncio.run( func() )