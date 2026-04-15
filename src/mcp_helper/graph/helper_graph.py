# 智能小助手
import asyncio
import json
from typing import Dict, Any, List

from langchain_core.messages import ToolMessage, AIMessage, ToolCall, SystemMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.constants import START, END
from langgraph.graph import MessagesState, StateGraph

from mcp_helper.llm_provider import llm_iflow

# 12306查票 mcp配置
my12306_mcp_server_config = {
    "url": "https://mcp.api-inference.modelscope.net/65240771040e47/sse",
    "transport": "sse",
}
# 图表生成 mcp配置 (暂时禁用,URL已失效)
chart_mcp_server_config = {
    "url": "https://mcp.api-inference.modelscope.net/4846832b87ce48/sse",
    "transport": "sse",
}
# mcp客户端 - 暂时只使用 12306 MCP
mcp_client = MultiServerMCPClient({
    "my12306_mcp": my12306_mcp_server_config,
    # "chart_mcp": chart_mcp_server_config  # 暂时禁用,避免工具太多导致 LLM 困惑
})


# 基本节点
class BasicToolsNode:
    """异步工具节点，用于执行aimessages并发
    Args:
        tools:工具函数列表
    """

    def __init__(self, tools: list):
        """初始化工具节点
        Args:
            tools:工具函数列表
        """
        self.tools_by_name = {tool.name: tool for tool in tools}

    async def __call__(self, state: Dict[str, Any]) -> Dict[str, List[ToolMessage]]:
        """调用节点，返回工具函数列表
        Args:
            state:状态信息
        Returns:
            工具函数列表
        """
        # 1、输入验证
        if not (messages := state.get("messages")):
            raise ValueError("messages 不存在")
        message: AIMessage = messages[-1]

        # 2.并发执行 工具调用
        outputs = await self._execute_tool_calls(message.tool_calls)
        return {"messages": outputs}

    async def _execute_tool_calls(self, tool_calls: List[Dict]) -> List[ToolMessage]:
        """并发执行工具调用
        Args:
            tool_calls:工具调用列表
        Returns:
            工具调用结果列表
        """

        # try:
        #     tool = self.tools_by_name.get(tool_calls["name"])
        #     if tool:
        #         task = tool(tool_calls)
        # except Exception as e:
        #     print(e)
        # return outputs

        # 调单个工具的函数
        async def _invoke_tool(tool_call: Dict) -> ToolMessage:
            try:
                tool = self.tools_by_name.get(tool_call["name"])
                if not tool:
                    raise ValueError(f"工具函数不存在: {tool_call['name']}")
                
                print(f"[DEBUG] 调用工具: {tool_call['name']}, 参数: {tool_call['args']}")
                
                if hasattr(tool, 'ainvoke'):
                    tool_result = await tool.ainvoke(tool_call["args"])
                else:
                    # 使用线程池异步调用
                    loop = asyncio.get_running_loop()
                    tool_result = await loop.run_in_executor(
                        None,
                        tool.invoke,
                        tool_call["args"]
                    )

                print(f"[DEBUG] 工具 {tool_call['name']} 返回成功")
                return ToolMessage(
                    content=json.dumps(tool_result, ensure_ascii=False),
                    name=tool_call["name"],
                    tool_call_id=tool_call["id"], )
            except Exception as e:
                print(f"[ERROR] 工具 {tool_call.get('name', 'unknown')} 调用失败: {type(e).__name__}: {str(e)}")
                import traceback
                traceback.print_exc()
                raise ValueError(f"工具函数调用失败: {tool_call.get('name', 'unknown')} - {str(e)}") from e

        # 并发执行工具调用
        # 使用 return_exceptions=True 避免单个工具失败导致整个 gather 失败
        results = await asyncio.gather(
            *[_invoke_tool(tool_call) for tool_call in tool_calls],
            return_exceptions=True
        )
        
        # 将异常转换为 ToolMessage
        final_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                # 如果结果是异常,转换为错误消息
                tool_call = tool_calls[i]
                error_msg = ToolMessage(
                    content=f"工具调用失败: {str(result)}。请检查参数或尝试其他方式。",
                    name=tool_call.get("name", "unknown"),
                    tool_call_id=tool_call.get("id", "")
                )
                final_results.append(error_msg)
            else:
                # 正常结果
                final_results.append(result)
        
        return final_results


class State(MessagesState):
    pass


# 路由函数
def routh_func(state: State):
    if isinstance(state, list):
        aimessages = state[-1]
    elif messages := state.get("messages"):
        aimessages = messages[-1]
    else:
        raise ValueError("消息格式错误")
    if hasattr(aimessages, "tool_calls") and len(aimessages.tool_calls) > 0:
        return "tools"
    return END


async def helper_graph():
    tools = await mcp_client.get_tools()
    builder = StateGraph(State)
    
    # 添加系统提示,引导 LLM 使用工具
    system_prompt = """你是一个马小鱼同学的智能助手,可以使用各种工具来帮助用户。

当用户询问以下类型的问题时,请务必使用相应的工具:
- 查询火车票、车票信息 -> 使用 get-tickets 或 get-interline-tickets 工具
- 查询车站信息 -> 使用 get-station-code-by-names 或 get-stations-code-in-city 工具
- 查询日期 -> 使用 get-current-date 工具
- 生成图表 -> 使用 generate_*_chart 系列工具

如果用户的请求缺少必要参数(如日期),请先询问用户补充信息,或者使用 get-current-date 获取当前日期后再计算。

请优先使用工具来获取准确的信息,而不是凭自己的知识回答。"""
    
    llm_with_tools = llm_iflow.bind_tools(tools)

    async def chatbot(state: State):
        messages = state["messages"]
        
        # 检查是否已经有 system message
        has_system = any(isinstance(m, SystemMessage) for m in messages)
        
        if not has_system:
            # 第一次调用,添加 system prompt
            messages_with_system = [SystemMessage(content=system_prompt)] + list(messages)
        else:
            # 已经有 system message,直接使用
            messages_with_system = messages
        
        # 调用 LLM
        response = await llm_with_tools.ainvoke(messages_with_system)
        return {"messages": [response]}

    builder.add_node("chatbot", chatbot)
    tools_note = BasicToolsNode(tools)
    builder.add_node("tools", tools_note)
    builder.add_conditional_edges("chatbot",
                                  routh_func,
                                   {"tools": "tools",
                                    END: END},
                                  )
    builder.add_edge(START,"chatbot")
    builder.add_edge("tools","chatbot")
    graph = builder.compile()
    return graph