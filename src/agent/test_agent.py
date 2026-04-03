from agent.my_agent1 import agent

# 直接测试 agent
res = agent.invoke({"messages": [{"role": "user", "content": "北京今天天气怎么样？"}]})
print(res)
