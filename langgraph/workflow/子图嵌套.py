# 1.定义模型
from typing import Literal
from langchain_core.tools import tool
from langchain_core.messages import AIMessage, HumanMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.constants import START, END

model=ChatDeepSeek(model="deepseek-chat",temperature=0.9)


# 2.定义state
from langgraph.graph import MessagesState, StateGraph
from langchain.agents import create_agent


class IntentState(MessagesState):
    intent:str
# 采用直接嵌入模式，父类将共享key的值给子图
# 子图修改state的key如果父图也有，则按父图的reducer写回
class WeatherState(MessagesState):
    # 这里只是故意展示与父不同的字段
    foo:str
@tool
def get_weather(city:str):
    """获取城市天气"""
    weather_data={
        '北京':' 晴天 26℃',
        '上海':'今天是多云，22℃',
        '广州':'今天是阴天，28℃'
    }
    return weather_data.get(city, '未知城市')
tools=[get_weather]
model=ChatDeepSeek(model="deepseek-chat",temperature=0.9)
weather_agent=create_agent(model,tools)
# 3.定义node
def intent_node(state:IntentState):
    messages=f"""
    请根据用户的请求判断用户的意图，可选择意图weather，translate，chat
    user_query:{state['messages'][-1].content}
    """
    # 让模型选择三个意图中的一个
    response=model.invoke(messages)
    return {'intent':response.text}
def chat_node(state:IntentState):
    # 闲聊直接调用模型 生成回复 是AIMessage
    response =model.invoke(state['messages'])
    return {'messages':[response]}
def translate_node(state:IntentState):
    message=f"""你是一个专业的翻译助手。请将以下文本进行翻译：
规则：默认中文翻译成英文，英文翻译成中文。，并根据描述翻译为对应的语言
要求：直接返回翻译结果，不要添加任何解释或额外内容。
待翻译文本：{state['messages'][-1].content}
"""
    response=model.invoke(message)
    return {'messages':response}
# 定义一个路由函数通过意图路由到目标节点
def intent_router(state:IntentState)->Literal['chat','weather','translate']:
    return state['intent']
# 4.创建Graph用Edge连接Node
builder=StateGraph(IntentState)
builder.add_node('router',intent_node)
builder.add_node('chat',chat_node)
builder.add_node('weather',weather_agent)
builder.add_node('translate',translate_node)

builder.add_edge(START,'router')
builder.add_conditional_edges('router',intent_router)
builder.add_edge('chat',END)
builder.add_edge('weather',END)
builder.add_edge('translate',END)

Graph=builder.compile()
print(Graph.get_graph().draw_mermaid())
query=("翻译成日语，我喜欢你")
result=Graph.invoke({"messages":[HumanMessage(query)]})
for message in result['messages']:
    message.pretty_print()
