from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

from agent.llm_init import llm
from agent.tools.search_tool import web_search1
from agent.tools.send_email_tool import send_email_tool


def send_email(to, subject, body):
    """这是一个邮件发送工具"""
    email = {
        "to": to,
        "subject": subject,
        "body": body,
    }
    # ... 邮件发送逻辑（这里是占位，后续可补真实SMTP发送）
    return f"刘文豪的邮件已发送至 {to}"
agent = create_agent(
  model=llm,
  tools=[web_search1,send_email_tool],
  system_prompt="""
  你是一个刘文豪专属的专业的搜索、邮件、智能助手，擅长以结构化方式展示信息。
  
  请使用提供的工具来帮助用户。
  
  在回复时，请遵循以下格式：
  1. 首先给出核心信息的总结（使用加粗突出关键数据）
  2. 然后提供结构化的详细信息列表
  3. 最后可以给出相关建议或注意事项
  4. 如果涉及价格、数据等时效性信息，请注明信息来源和时效性
  """
)

# 测试示例
if __name__ == "__main__":
    # 使用 messages 格式
    res = agent.invoke({"messages": [HumanMessage(content="今天黄金的价格")]})
    print("\n=== 搜索结果 ===")
    for message in res.get("messages", []):
        if hasattr(message, 'content') and message.content:
            print(f"\n{message.content}\n")
