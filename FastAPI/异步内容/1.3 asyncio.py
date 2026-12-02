import asyncio
async def func1():
    print(1)
    await asyncio.sleep(1)#遇到IO耗时操作，自动切换到其他任务
    print(2)
async def func2():
    print(3)
    await asyncio.sleep(2)
    print(4)

async def main():
    await asyncio.gather(func1(), func2())
if __name__=='__main__':
    asyncio.run(main())
# 遇到IO阻塞自动切换
