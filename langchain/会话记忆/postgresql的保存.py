
import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from database import settings

# 支持在脚本同目录放一个 .env，写 DEEPSEEK_API_KEY / DB_* 等配置（可选）
ENV_FILE = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_FILE)

DEFAULT_THREAD_ID = "workbench"
# 你的 DeepSeek 账号当前可用的模型：deepseek-flash / deepseek-v4-pro
MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-flash")
# 需要保险顾问人设时，把这里换成文档里的提示词即可
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "你是一个专业、耐心的中文助手，回答简洁清晰。",
)


async def create_agent_runtime():
    """创建连接池、checkpointer、agent（整个进程只做一次）"""
    pool = AsyncConnectionPool(
        conninfo=settings.db.checkpoint_url,
        min_size=1,
        max_size=5,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
            "row_factory": dict_row,
        },
        open=False,
    )
    await pool.open()
    await pool.wait(timeout=10)

    # 必须在事件循环里创建（内部会调用 asyncio.get_running_loop()）
    checkpointer = AsyncPostgresSaver(pool)
    await checkpointer.setup()  # 幂等：第一次运行自动建表，之后不会重复建

    #在使用这种方法时要让下面的代码缩进
    # async with AsyncPostgresSaver.from_conn_string(settings.db.checkpoint_url) as checkpointer:
    #     await checkpointer.setup()

    config = {"configurable": {"thread_id": "001"}}
    agent = create_agent(
        model=ChatDeepSeek(model=MODEL, temperature=0.7),
        tools=[],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    res=await agent.ainvoke({'messages':[HumanMessage('12个苹果分三个人，每个人分多少个苹果')]} ,config=config)
    print(res['messages'][-1].content)
    res=await agent.ainvoke({'messages':[HumanMessage('那分四个人呢')]} ,config=config)
    print(res['messages'][-1].content)
    await pool.close()


def main():
    # 根据平台选择事件循环类
    loop_class = asyncio.SelectorEventLoop if sys.platform == "win32" else None
    asyncio.run(create_agent_runtime(), loop_factory=loop_class)
if __name__ == "__main__":
    main()