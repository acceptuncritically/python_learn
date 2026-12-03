# task一部分的基类是future
# 是一个更低级的接口用来等待异步的结果

# 示例1：
import asyncio
async def main():
    # 获取当前事件循环
    loop = asyncio.get_running_loop()

    # 创建一个任务（Future对象），这个任务什么都不干。
    fut = loop.create_future()

    # 等待任务最终结果（Future对象），没有结果则会一直等下去。
    await fut

asyncio.run( main() )

# 示例2：
import asyncio

async def set_after(fut):
    await asyncio.sleep(2)
    # future对象里有set_result方法用来给定值
    fut.set_result("666")

async def main():
    """main->创建一个future->等待task返回结果->fut获得数值，await结束->等待future对象获取最终结果"""
    # 获取当前事件循环
    loop = asyncio.get_running_loop()

    # 创建一个任务（Future对象），没绑定任何行为，则这个任务永远不知道什么时候结束。
    fut = loop.create_future()

    # 创建一个任务（Task对象），绑定了set_after函数，函数内部在2s之后，会给fut赋值。
    # 即手动设置future任务的最终结果，那么fut就可以结束了。
    await loop.create_task( set_after(fut) )

    # 等待 Future对象获取 最终结果，否则一直等下去
    data = await fut
    print(data)

asyncio.run( main() )