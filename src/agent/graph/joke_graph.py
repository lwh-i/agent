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
    current_step = state.get("step", 0)
    prompt = (
        f"根据反馈改进笑话：{state['feedback']}\n主题：{state['topic']}"
        if state.get("feedback", None)
        else f"创作一个关于{state['topic']}的笑话"
    )
    chain = llm | StrOutputParser()
    resp = chain.invoke(prompt)
    print(f"[Step {current_step}] Generated joke: {resp[:50]}...")
    return {"joke": resp, "step": current_step + 1}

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
    step = state.get("step", 0)
    fun_or_not = state.get("fun_or_not")
    
    print(f"[Route] step={step}, fun_or_not={fun_or_not}")
    
    # 最多循环2次
    if step >= 2:
        print(f"[Route] Step {step} >= 2, returning END")
        return "judge_end"
    if fun_or_not == "funny":
        print(f"[Route] fun_or_not={fun_or_not}, returning END")
        return "judge_end"
    
    print(f"[Route] Returning generate_joke")
    return "generate_joke"



def init_state(state: JokeState) -> JokeState:
    """初始化状态"""
    return {"step": 0}

def judge_end(state: JokeState) :
    print(f"judge_end: {state['step']}")


#构建一个工作流
builder = StateGraph(JokeState)
builder.add_node('init', init_state)
builder.add_node('generate_joke', generate_joke)
builder.add_node('judge_end', judge_end)
builder.add_node('evaluator', evaluator_fun)
builder.add_edge(START, 'init')
builder.add_edge('init', 'generate_joke')
builder.add_edge('generate_joke', 'evaluator')
builder.add_edge('judge_end', END)
builder.add_conditional_edges(
    source="evaluator",
    path=route_func,
    path_map={
        "generate_joke": "generate_joke",
        "judge_end": "judge_end",
        END: END
    }
)
graph_joke = builder.compile()