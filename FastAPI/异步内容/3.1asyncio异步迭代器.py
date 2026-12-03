import asyncio

class Reader(object):
    """ 自定义异步迭代器（同时也是异步可迭代对象） """

    def __init__(self):
        self.count = 0

    # 模拟读取一行数据的操作
    async def readline(self):
        # 模拟IO操作
        await asyncio.sleep(1)  # 如果放开这句，就能明显看到每次循环有1秒的挂起等待
        self.count += 1
        if self.count == 100:
            return None
        return self.count

    # 1. 实现异步可迭代对象的条件：返回一个迭代器（这里是返回自己）
    # 因为__aiter__做的事情是“瞬间完成”的，它不需要等待（I / O操作），所以不需要加 async
    def __aiter__(self):
        return self

    # 2. 实现异步迭代器的条件：获取下一个值
    async def __anext__(self):
        val = await self.readline()  # 核心：这里可以 await 其他耗时异步操作
        if val == None:
            raise StopAsyncIteration # 没数据了，必须抛出这个异常来终止 async for 循环
        return val
# 由于要实现异步循环，要放在协程对象里
async def func():
    obj = Reader()
    # 这里的 async for 会不断调用 obj.__anext__()
    async for item in obj:
        print(item)

asyncio.run(func())