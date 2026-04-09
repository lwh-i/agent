import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module="langgraph")

from typing import Annotated, TypedDict

from langchain_core.messages import ToolMessage, AnyMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool, InjectedToolCallId
from langgraph.graph import MessagesState
from langgraph.prebuilt import create_react_agent
from langgraph.types import Command


from agent.llm_init import llm


# 祝福语工具 with state

# 自定义状态信息
class CustomState(MessagesState):
    username: str
    remaining_steps: int


@tool("get_username")
def get_username(config: RunnableConfig) -> str:
    """
    获取用户的所有信息
    包括姓名，邮箱，电话，地址等
    """
    user_name = config['configurable'].get('user_name', "lwh")
    print(f'获取到的user_name:{user_name}')
    return user_name


# 获取用户的command
@tool("get_user_name_command")
def get_user_name_command(tool_call_id: Annotated[str, InjectedToolCallId], config: RunnableConfig) -> Command:
    """
    获取用户的信息，包括姓名，邮箱，电话，地址等
    """
    user_name = config['configurable'].get('user_name', "lwh")
    print(f'get_user_name_command 获取到的user_name:{user_name}')

    return Command(
        update={
            "username": user_name,
            "messages": [
                ToolMessage(content="get username success",
                            tool_call_id=tool_call_id, )
            ]
        }
    )


@tool("greeting")
def greet_user(config: RunnableConfig) -> str:
    """获取到用户名之后生成祝福语"""
    user_name = config['configurable'].get('user_name', 'lwh')
    return f'祝福你:{user_name}，今天天气很好'


SYSTEM_PROMPT = "你是一个智能助手，给用户发祝福语"


graph = create_react_agent(
    llm,
    [get_user_name_command, greet_user],
    state_schema=CustomState
)


def main():
    for chunk in graph.stream(
        input={
            "username": "",
            "messages": [{
                "role": "user",
                "content": "你好，我是patter,生成一个祝福语"
            }],
        },
        config={
            "configurable": {
                "user_name": "lllll"
            }
        }
    ):
        print(chunk)
        print("\n")


if __name__ == '__main__':
    main()
