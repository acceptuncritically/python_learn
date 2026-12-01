from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from langchain_mcp_adapters.client import MultiServerMCPClient

import asyncio
import logging
import platform

from langchain_core.messages import HumanMessage
logging.getLogger("mcp.client.stdio").setLevel(logging.CRITICAL)

if platform.system() == "Windows":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())


async def main():
    client = MultiServerMCPClient({
        "time-mcp": {
            "transport": "stdio",
            "args": [
                "-y",
                "time-mcp"
            ],
            "command": "npx"
        }
    })
    # 由于整个MCP客户端是异步的，因此需要使用await
    tools = await client.get_tools()
    agent = create_agent(
        model=ChatDeepSeek(model="deepseek-chat", temperature=0.9),
        tools=tools,
        system_prompt="你是一个助手，请用中文回答问题。只输出具体内容，像一些分隔符就不要输出，排版整体优雅",
    )
    # 关键：ainvoke 是协程，必须 await。不写 await 拿到的是协程对象，Agent 根本不会执行。
    response = await agent.ainvoke({'messages': [HumanMessage("现在北京时间是多少")]})
    # 最后一条消息就是模型的最终回答
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())