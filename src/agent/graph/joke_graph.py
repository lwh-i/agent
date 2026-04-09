#笑话生成助手
from typing import TypedDict

from click import prompt
from langgraph.graph import StateGraph


#用于存储对话状态
class JokeState(TypedDict):
    joke: str #笑话内容
    topic:str #笑话主题
    feedback:str #改进建议
    fun_or_not:str #是否好笑



def generate_joke(state: JokeState) -> str:
    # """生成笑话"""
    # prompt = (
    #     f"你是一个笑话生成专家，在该领域的专家。根据反馈改进笑话"
    #     if state.get('fun_or_not') != '好笑':
    #         f"根据{state.get('feedback')}改进笑话"
    #     else:
    #         "保持笑话不变"
    # )
    pass


#构建一个工作流
builder = StateGraph(JokeState)