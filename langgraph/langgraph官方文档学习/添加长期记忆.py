from dataclasses import dataclass

from langchain_core.utils.uuid import uuid7
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage, AIMessage

store = InMemoryStore()

#dataclass:单纯处理数据，自动生成__init__()、__repr__() 和 __eq__()（比较函数）
@dataclass
class Context:
    user_id: str

async def call_model(state: MessagesState, runtime: Runtime[Context]):
    # runtime.context:图表运行的静态上下文，`user_id`, `db_conn`,等
    user_id = runtime.context.user_id
    namespace = (user_id, "memories")

    # Search for relevant memories
    memories = await runtime.store.asearch(
        namespace, query=state["messages"][-1].content, limit=3
    )
    info = "\n".join([d.value["data"] for d in memories])

    # ... Use memories in model call

    # Store a new memory
    await runtime.store.aput(
        namespace, str(uuid7()), {"data": "User prefers dark mode"}
    )

    # 假装大模型调用
    return {"messages": [AIMessage(content="I saved your preference.")]}

builder = StateGraph(MessagesState, context_schema=Context)#用来提供runtime.context
builder.add_node(call_model, "call_model")
builder.add_edge(START, "call_model")
graph = builder.compile(store=store)
async def main():
    # Pass context at invocation time
    res=await graph.ainvoke(
    {"messages": [{"role": "user", "content": "hi"}]},
    {"configurable": {"thread_id": "1"}},
    context=Context(user_id="1"),#会将Context(user_id="1")给runtime.context
    )
    print(res)
if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
