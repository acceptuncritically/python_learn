# 可以直接调用tools_condition和ToolNode
from langgraph.prebuilt import ToolNode,tools_condition
from langchain_core.tools import tool
from langgraph.constants import  START
@tool
def get_weather(city:str):
    """获取当地城市的天气"""
    weather_data={
        "北京":"晴天",
        "上海":"多云",
        "广州":"阴天",
        "深圳":"大雨",
        "杭州":"小雨"
    }
    return weather_data.get(city,"没有查询到天气")
@tool
def square_root(x:float):
    """计算平方根"""
    return x**0.5
tools=[get_weather,square_root]
#准备模型
from langchain_deepseek import ChatDeepSeek
model=ChatDeepSeek(model="deepseek-chat",temperature=0.9)
#模型绑定工具
model_tools=model.bind_tools(tools)

#写模型节点和工具节点
from langgraph.graph import StateGraph, MessagesState
def model_node(state:MessagesState):
    response =model_tools.invoke(state["messages"])
    return {"messages":[response]}
#用调用模型后中是否包含了tool_call,如果有就进入工具节点，没有就直接进end
# 路由节点

builder=StateGraph(MessagesState)
builder.add_node("tools",ToolNode(tools))
builder.add_node('model',model_node)

builder.add_edge(START,"model")
# 由于在文档内部返回的节点是tools
builder.add_conditional_edges("model",tools_condition)
builder.add_edge('tools','model')

Graph=builder.compile()

res=Graph.invoke({"messages":[{"role":"user","content":"北京的天气如何"}]})
print(res['messages'][-1].content)
