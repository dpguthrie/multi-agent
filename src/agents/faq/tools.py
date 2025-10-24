"""FAQ agent tools for searching DoorDash help articles using Tavily."""

import logging
from typing import Any

from langchain_core.tools import tool
from tavily import TavilyClient

from src.config import get_settings

logger = logging.getLogger(__name__)


@tool
def search_doordash_help(query: str, max_results: int = 5) -> dict[str, Any]:
    """
    Search DoorDash merchant help site using Tavily and return top article links.

    Args:
        query: The search query (should be condensed keywords, not full question)
        max_results: Maximum number of results to return (default: 5)

    Returns:
        Dict with 'results' list containing title, url, and content snippet for each article.
        On error, returns dict with 'error' key.
    """
    try:
        settings = get_settings()
        tavily = TavilyClient(api_key=settings.tavily_api_key)

        logger.info(f"Searching DoorDash help with Tavily: '{query}'")

        # Search with domain restriction to DoorDash help site
        response = tavily.search(
            query=f"{query} site:help.doordash.com/merchants",
            max_results=max_results,
            include_raw_content=False,  # We don't need the full HTML
            search_depth="basic",  # Basic is faster and sufficient for this use case
        )

        # Transform Tavily results to our format
        articles = []
        for result in response.get("results", []):
            articles.append({
                "title": result.get("title", "Untitled"),
                "url": result.get("url", ""),
                "snippet": result.get("content", ""),
            })

        logger.info(f"Found {len(articles)} articles via Tavily")
        return {"results": articles}

    except Exception as e:
        logger.error(f"Error searching DoorDash help with Tavily: {e}")
        return {"error": f"Unable to search help articles: {str(e)}"}


@tool
def fetch_help_article(url: str) -> str:
    """
    Fetch the full content of a DoorDash help article using Tavily.

    Args:
        url: Article URL (must be full URL)

    Returns:
        Article content as text.
        On error, returns error message as string.
    """
    try:
        settings = get_settings()
        tavily = TavilyClient(api_key=settings.tavily_api_key)

        logger.info(f"Fetching help article with Tavily: {url}")

        # Use Tavily extract to get the article content
        # This works better than scraping for getting clean content
        response = tavily.extract(urls=[url])

        if response and "results" in response and len(response["results"]) > 0:
            content = response["results"][0].get("raw_content", "")
            logger.info(f"Fetched article ({len(content)} characters)")
            return content
        else:
            logger.warning(f"No content extracted from {url}")
            return "Unable to extract article content."

    except Exception as e:
        logger.error(f"Error fetching article {url}: {e}")
        return f"Error fetching article: {str(e)}"
