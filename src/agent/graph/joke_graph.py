#笑话生成助手
from typing import TypedDict, Literal

from click import prompt
from langchain_core.output_parsers import StrOutputParser
from langgraph.constants import END, START
from langgraph.graph import StateGraph
from pydantic import BaseModel, Field

from build.lib.langgraph.templates.agent.llm_init import llm


#用于存储对话状态
class JokeState(TypedDict):
    joke: str #笑话内容
    topic:str #笑话主题
    feedback:str #改进建议
    fun_or_not:str #是否好笑
    step: int #循环次数



def generate_joke(state: JokeState) :
    # """生成笑话"""
    prompt = (
        f"根据反馈改进笑话：{state['feedback']}\n主题：{state['topic']}"
        if state.get("feedback", None)
        else f"创作一个关于{state['topic']}的笑话"
    )
    chain = llm | StrOutputParser()
    resp = chain.invoke(prompt)
    return {"joke": resp, "step": state.get("step", 0) + 1}

#结构化输出模型
class FeedBack(BaseModel):
    """结构化输出模型"""
    grade:Literal["funny","not_funny"] =Field(..., description="笑话的好坏")
    feedback: str =Field(..., description="改进建议")

def evaluator_fun(state:JokeState):
    """评估状态中的冷函数"""
    chain = llm.bind_tools([FeedBack])
    evaluator = chain.invoke(
        f"评估这个笑话好笑吗：\n{state['joke']}\n"
    )
    
    # 检查是否有 tool_calls
    if hasattr(evaluator, "tool_calls") and evaluator.tool_calls:
        evaluation = evaluator.tool_calls[-1]['args']
        return {
            "feedback": evaluation["feedback"],
            "fun_or_not": evaluation["grade"],
        }
    # 如果没有 tool_calls，检查消息内容
    else:
        content = evaluator.content
        # 尝试解析返回内容
        return {"fun_or_not": "not_funny", "feedback": content}

def route_func(state:JokeState):
    """路由函数"""
    # 最多循环5次
    if state.get("step", 0) >= 5:
        return END
    if state.get("fun_or_not", None) in ["funny"]:
        return END
    return "generate_joke"


#构建一个工作流
builder = StateGraph(JokeState)
builder.add_node('generate_joke', generate_joke)
builder.add_node('evaluator', evaluator_fun)
builder.add_edge(START, 'generate_joke')
builder.add_edge('generate_joke', 'evaluator')
builder.add_conditional_edges('evaluator', route_func)
graph_joke = builder.compile()