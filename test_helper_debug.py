"""测试 helper_graph 的工具调用"""
import asyncio
from langchain_core.messages import HumanMessage

async def test_helper_graph():
    # 导入 graph
    from src.mcp_helper.graph.helper_graph import helper_graph, mcp_client
    
    # 先检查工具
    print("=" * 50)
    print("检查 MCP 工具加载")
    print("=" * 50)
    tools = await mcp_client.get_tools()
    print(f"加载了 {len(tools)} 个工具:")
    for tool in tools:
        print(f"\n工具名称: {tool.name}")
        print(f"工具描述: {tool.description[:200] if tool.description else 'N/A'}")
        if hasattr(tool, 'args'):
            print(f"参数 schema: {tool.args}")
    
    # 获取编译好的 graph
    print("\n" + "=" * 50)
    print("获取 Graph")
    print("=" * 50)
    graph = await helper_graph()
    
    # 打印可用节点
    print("\nGraph 节点:")
    for node_name in graph.nodes.keys():
        print(f"  - {node_name}")
    
    # 测试查询车票
    print("\n" + "=" * 50)
    print("测试查询北京到上海的车票")
    print("=" * 50)
    
    # 先测试 LLM 是否会调用工具
    from mcp_helper.llm_provider import llm_iflow
    print("\n直接测试 LLM + 工具绑定:")
    llm_with_tools = llm_iflow.bind_tools(tools)
    test_response = await llm_with_tools.ainvoke([
        HumanMessage(content="帮我查一下今天北京到上海的火车票")
    ])
    print(f"LLM 响应类型: {type(test_response).__name__}")
    if hasattr(test_response, 'tool_calls') and test_response.tool_calls:
        print(f"✅ LLM 决定调用工具: {test_response.tool_calls}")
    else:
        print(f"❌ LLM 没有调用工具,直接回答:")
        print(f"   {test_response.content[:200]}")
    
    # 测试 Graph - 提供完整信息
    print("\n" + "=" * 50)
    print("测试完整 Graph (提供日期)")
    print("=" * 50)
    
    result = await graph.ainvoke({
        "messages": [HumanMessage(content="帮我查一下2026-04-20北京到上海的火车票")]
    })
    
    print("\n最终结果:")
    print("=" * 50)
    for i, msg in enumerate(result["messages"]):
        print(f"\n消息 {i+1}:")
        print(f"类型: {type(msg).__name__}")
        if hasattr(msg, 'content'):
            content = msg.content if len(msg.content) < 300 else msg.content[:300] + "..."
            print(f"内容: {content}")
        if hasattr(msg, 'tool_calls') and msg.tool_calls:
            print(f"工具调用: {msg.tool_calls}")
        if hasattr(msg, 'name'):
            print(f"工具名称: {msg.name}")
        print("-" * 50)

if __name__ == "__main__":
    asyncio.run(test_helper_graph())
