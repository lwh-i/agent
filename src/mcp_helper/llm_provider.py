import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
llm_iflow = ChatOpenAI(
  model=os.getenv("IFLOW_MODEL"),
  api_key=os.getenv("IFLOW_API_KEY"),
  base_url=os.getenv("IFLOW_BASE_URL"),
  verbose=True,
)