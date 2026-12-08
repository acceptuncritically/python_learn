from dataclasses import dataclass

from langchain_core.utils.uuid import uuid7
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_deepseek import ChatDeepSeek
store = InMemoryStore()


# dataclass:单纯处理数据，自动生成__init__()、__repr__() 和 __eq__()（比较函数）
@dataclass
class Context:
    user_id: str

model=ChatDeepSeek(model="deepseek-chat", temperature=0.9)

async def call_model(state: MessagesState, runtime: Runtime[Context]):
    # runtime.context:图表运行的静态上下文，`user_id`, `db_conn`,等
    user_id = runtime.context.user_id
    namespace = (user_id, "memories")
    # 跨会话的键值数据库：存入数据
    await runtime.store.aput(
        namespace,  # 逻辑命名空间（1，"memories"）,相当于’假的文件夹‘
        str(uuid7()),  # 键，相当于文件名
        {"data": state["messages"][-1].content},  # 存真实输入
    )
    # Search for relevant memories
    """返回值是一个列表，每个元素都是一个SearchItem对象，包含namespace、key、value和score四个属性
    SearchItem(namespace=('1', 'memories'), key='xxxx', value={'data': '用户喜欢苹果'}, score=0.83)
    """

    memories = await runtime.store.asearch(
        namespace,#在哪个文件夹里搜索
        # 底层自动用embedding进行相似度匹配
        query=state["messages"][-1].content,#拿这句话和记忆进行相似度匹配
        limit=3,#最多返回三条检索
    )

    info = "\n".join([d.value["data"] for d in memories])
    print(f"===== 检索到 {len(memories)} 条历史记忆 =====")


    #把记忆放进 system prompt,模型才能"用上"记忆
    system_msg = SystemMessage(
        content=f"以下是关于用户的已知信息:\n{info}" if info else "你是助手"
    )
    # 将所有消息拼成列表的形式
    response = await model.ainvoke([system_msg, *state["messages"]])
    return {"messages": [response]}
    # 假装大模型调用
    # return {"messages": [AIMessage(content="I saved your preference.")]}

builder = StateGraph(MessagesState, context_schema=Context)  # 用来提供runtime.context
builder.add_node(call_model, "call_model")
builder.add_edge(START, "call_model")
graph = builder.compile(store=store)


async def main():
    config = {"configurable": {"thread_id": "1"}}
    # 第一次提问:此时还没有记忆 -> 会写入
    await graph.ainvoke(
        {"messages": [HumanMessage("你好,我喜欢苹果")]},
        config,
        context=Context(user_id="1"),
    )

    # 第二次提问:应该能检索到上次存的记忆
    res = await graph.ainvoke(
        {"messages": [HumanMessage("你知道我有什么偏好吗?")]},
        config,
        context=Context(user_id="1"),
    )
    print("模型回答:", res["messages"][-1].content)

    # 最后直接翻 store,眼见为实
    print("store 里的内容:", store.search(("1", "memories")))

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())