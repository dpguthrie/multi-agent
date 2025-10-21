from typing import Literal

from tavily import TavilyClient

from src.config import get_settings

settings = get_settings()

tavily_client = TavilyClient(api_key=settings.tavily_api_key)


# Web search tool
def web_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
):
    """Run a web search"""
    return tavily_client.search(
        query,
        max_results=max_results,
        include_raw_content=include_raw_content,
        topic=topic,
    )


__all__ = ["web_search"]
