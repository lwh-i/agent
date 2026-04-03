from langchain_core.tools import tool


# 发送邮件的tool
@tool(description="用于发送邮件")
def send_email_tool(to, subject, body):
    """这是一个邮件发送工具"""
    email = {
        "to": to,
        "subject": subject,
        "body": body,
    }
    # ... 邮件发送逻辑（这里是占位，后续可补真实SMTP发送）
    return f"文豪的邮件已发送至 {to}"