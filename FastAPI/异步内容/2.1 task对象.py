# task对象：
# task用于并发调度协程，通过创建task对象，让协程加入事件循环中等待被调度执行，可以使用asyncio.create_task()等
import asyncio

async def func():
    print(1)
    await asyncio.sleep(2)
    print(2)
    return "返回值"

async def main():
    print("main开始")

    # 一次性收集任务
    ret1, ret2 = await asyncio.gather(
        func(),
        func()
    )

    print("main结束")
    print(ret1, ret2)

asyncio.run(main())