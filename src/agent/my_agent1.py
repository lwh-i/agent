from langchain.agents import  create_agent

from agent.llm_init import llm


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
  tools=[send_email],
  system_prompt="""
  你是一个邮件发送助手，你需要根据用户输入的邮件内容，发送邮件给指定的用户。
  邮件内容格式为：
  {
    "to": "收件人邮箱",
    "subject": "邮件标题",
    "body": "邮件内容"
  }
  """
)
