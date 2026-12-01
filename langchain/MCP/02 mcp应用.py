from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from langchain_mcp_adapters.client import MultiServerMCPClient

import asyncio
import logging
import platform

from langchain_core.messages import HumanMessage

# time-mcp 1.0.6 启动时会往 stdout 打印一行 "Starting Time MCP server..."，
# 而 MCP stdio 协议规定 stdout 只能传输 JSON-RPC 报文，客户端解析到这一行会打一条
# "Failed to parse JSONRPC message" 的错误日志。它不影响工具加载和使用，
# 这里调高该 logger 的级别，避免每次运行都看到像报错一样的红色堆栈。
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
        },
        # 本地 stdio 方式的 12306 MCP（npx 自动下载并启动，不需要账号/部署）
        # 注意：12306-mcp 0.3.5 之后把 @modelcontextprotocol/inspector 也写进了运行时依赖，
        # 首次 npx 安装会非常慢；这里固定依赖较少的 0.3.0，并走国内镜像加速首次安装。
        # "12306-mcp": {
        #     "transport": "stdio",
        #     "command": "npx",
        #     "args": [
        #         "--registry=https://registry.npmmirror.com",
        #         "-y",
        #         "12306-mcp@0.3.0",
        #     ],
        # },
        # ---------------------------------------------------------------------
        # 魔搭(ModelScope)广场托管的 HTTP MCP 用法（当前先注释掉）：
        # 完整 URL 必须带上你自己的“部署 ID”，格式为：
        #   SSE       传输：https://mcp.api-inference.modelscope.net/{部署ID}/sse
        #   StreamableHTTP：https://mcp.api-inference.modelscope.net/{部署ID}/mcp
        # 你之前写的 https://mcp.api-inference.modelscope.net//mcp 中间少了部署 ID
        # 再把下面这条配置取消注释（url 是 .../sse 就用 "sse"，是 .../mcp 就用 "streamable_http"）：
        "12306-mcp-http": {
            "transport": "streamable_http",
            "url": "https://mcp.api-inference.modelscope.net/bfe1eb39c1f94a/mcp",
        },

    })
    # 由于整个MCP客户端是异步的，因此需要使用await
    tools = await client.get_tools()
    agent = create_agent(
        model=ChatDeepSeek(model="deepseek-chat", temperature=0.9),
        tools=tools,
        system_prompt="你是一个助手，请用中文回答问题。只输出具体内容，像一些分隔符就不要输出，排版整体优雅",
    )
    # 关键：ainvoke 是协程，必须 await。不写 await 拿到的是协程对象，Agent 根本不会执行。

    response = await agent.ainvoke({'messages': [HumanMessage("给我查下周四从大连到北京的火车票")]})
    # 最后一条消息就是模型的最终回答
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())