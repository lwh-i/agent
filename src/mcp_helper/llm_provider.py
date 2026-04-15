import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
llm_iflow = ChatOpenAI(
  model=os.getenv("IFLOW_MODEL"),
  api_key=os.getenv("IFLOW_API_KEY"),
  base_url=os.getenv("IFLOW_BASE_URL"),
  verbose=True,
  streaming=False,  # iFlow API 需要关闭流式模式
  temperature=0,  # 降低温度,让模型更倾向于调用工具
  model_kwargs={
    "tool_choice": "auto",  # 自动选择是否调用工具
  }
)