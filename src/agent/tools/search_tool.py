from duckduckgo_search import DDGS
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import List, Optional


class SearchResult(BaseModel):
    """单个搜索结果"""
    title: str = Field(..., description="结果标题")
    link: str = Field(..., description="结果链接")
    snippet: str = Field(..., description="结果摘要")
    source: str = Field(default="", description="来源网站")


class SearchResults(BaseModel):
    """搜索结果集合"""
    query: str = Field(..., description="搜索查询词")
    results: List[SearchResult] = Field(default_factory=list, description="搜索结果列表")
    total_count: int = Field(default=0, description="结果数量")
    summary: Optional[str] = Field(default=None, description="结果摘要总结")


@tool("web_search1", description="用于进行互联网搜索，返回结构化的搜索结果")
def web_search1(query: str) -> str:
    """
    Args:
       query: 需要进行互联网搜索的关键词
    Returns:
        返回搜索信息，该信息是一个格式化的字符串，包含标题、链接和摘要

    """
    try:
        from ddgs import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        
        # 结构化存储结果
        search_results = SearchResults(
            query=query,
            results=[],
            total_count=len(results)
        )
        
        #格式化输出给大模型
        formatted = []
        for i ,res in enumerate(results):
            if 'title' in res and 'href' in res and 'body' in res:
                # 添加到结构化对象
                search_result = SearchResult(
                    title=res['title'],
                    link=res['href'],
                    snippet=res['body'],
                    source=res.get('source', '')
                )
                search_results.results.append(search_result)
                
                # 同时生成文本格式
                formatted.append(f"{i+1}. 标题:{res['title']} -链接:{res['href']} - 摘要:{res['body']}")

        # 生成摘要总结
        if search_results.results:
            search_results.summary = f"找到 {search_results.total_count} 条关于'{query}'的相关信息"
        
        return '\n'.join(formatted) if formatted else "未找到相关搜索结果"
    except Exception as e:
        return f"搜索失败:{str(e)}"

class SearchToolArgs(BaseModel):
  """一个搜索工具"""
  query: str = Field(..., description="搜索关键词")
  # result: str = Field(..., description="搜索结果")

@tool("web_search2", description="用于进行互联网搜索", args_schema=SearchToolArgs)
def web_search2(query: str) -> str:
    """
    Args:
       query: 需要进行互联网搜索的关键词
    Returns:
        返回搜索信息，该信息是一个字符串

    """
