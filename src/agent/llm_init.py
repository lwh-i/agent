import os
from symtable import Class

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import SimpleJsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from openai import OpenAI
from pydantic import BaseModel, Field

# 加载 .env 文件中的环境变量
load_dotenv()
# client = OpenAI(
#   base_url=os.getenv("IFLOW_BASE_URL"),
#   api_key=os.getenv("IFLOW_API_KEY"),
# )
#
# completion = client.chat.completions.create(
#   extra_body={},
#   model=os.getenv("IFLOW_MODEL"),
#   messages=[
#     {
#       "role": "user",
#       "content": "你是谁?"
#     }
#   ]
# )
# print(completion.choices[0].message.content)
# llm = ChatOpenAI(
#   model=os.getenv("IFLOW_MODEL"),
#   temperature=0.9,
#   max_tokens=256,
#   top_p=1,
#   frequency_penalty=0,
#   presence_penalty=0.6,
#   stop=["\n\n"],
#   streaming=True,
#   verbose=True,
#   openai_api_key=os.getenv("IFLOW_API_KEY"),
#   base_url=os.getenv("IFLOW_BASE_URL"),
#
# )
# res=llm.invoke("你是谁?")
# 流式输出
# res=llm.stream("你是谁?")
# for chunk in res:
#   print(chunk.content)
# print( res)

# 速率控制
# from langchain_core.rate_limiters import InMemoryRateLimiter
# limiter = InMemoryRateLimiter(requests_per_second=10)
# model = init_chat_model(
#   model=os.getenv("IFLOW_MODEL"),
#   model_provider="openai",
#   rate_limiter=limiter,
#   api_key=os.getenv("IFLOW_API_KEY"),
#   base_url=os.getenv("IFLOW_BASE_URL"),
# )
#
# res=model.invoke("你是谁?")
# print(res)

#格式化输出
llm = ChatOpenAI(
  model=os.getenv("IFLOW_MODEL"),
  api_key=os.getenv("IFLOW_API_KEY"),
  base_url=os.getenv("IFLOW_BASE_URL"),
  verbose=True,

)
class Movie(BaseModel):
  """电影详情"""
  name: str = Field(..., description="电影名称")
  score: float = Field(..., description="评分")
  actors: list[str] = Field(..., description="主演")
  director: str = Field(..., description="导演")
  release_date: str = Field(..., description="上映时间")




#llm_with_structured = llm.with_structured_output(Movie)


# 创建聊天提示模版
# prompt = ChatPromptTemplate.format_prompt(
#   "回答问题前面加一个老板"
#   '你是一个电影评分系统，你需要根据电影名称给出评分，并且给出电影详情。请使用json格式给出结果。'
#   "{question}"
# )
# prompt = ChatPromptTemplate.from_template(
#   "回答问题前面加一个马小鱼老板。"
#   "\n你是一个电影评分系统，你需要根据电影名称给出评分，并且给出电影详情。请使用 json 格式给出结果。"
#   "\n{question}"
# )

# llm_with_structured = llm.with_structured_output(Movie)
# chain= prompt | llm | SimpleJsonOutputParser()
# res=llm.invoke("请给我写一个小红书视频脚本 内容是骆驼软壳衣测评 符合小红书风格")
# print(res)


