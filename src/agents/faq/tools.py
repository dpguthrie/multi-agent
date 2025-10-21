"""FAQ agent tools for searching and fetching DoorDash help articles."""

import logging
import urllib.parse
from typing import Any

from bs4 import BeautifulSoup
from firecrawl import FirecrawlApp
from langchain_core.tools import tool

from src.config import get_settings

logger = logging.getLogger(__name__)


@tool
def search_doordash_help(query: str, max_results: int = 5) -> dict[str, Any]:
    """
    Search DoorDash merchant help site and return top article links.

    Args:
        query: The search query
        max_results: Maximum number of results to return (default: 5)

    Returns:
        Dict with 'results' list containing title, url, and snippet for each article.
        On error, returns dict with 'error' key.
    """
    try:
        # Initialize Firecrawl client
        settings = get_settings()
        firecrawl = FirecrawlApp(api_key=settings.firecrawl_api_key)

        # Construct search URL
        encoded_query = urllib.parse.quote(query)
        search_url = (
            f"https://help.doordash.com/merchants/s/global-search/"
            f"{encoded_query}?language=en_US"
        )

        logger.info(f"Searching DoorDash help: {search_url}")

        # Scrape search results page
        response = firecrawl.scrape_url(search_url, formats=['markdown', 'html'])
        html_content = response.get('html', '')

        # Parse HTML to extract article links
        soup = BeautifulSoup(html_content, 'html.parser')
        list_content = soup.find('div', class_='listContent')

        if not list_content:
            logger.warning("No listContent div found in search results")
            return {"results": []}

        articles = []
        result_items = list_content.find_all('li', class_='kbResultStencil', limit=max_results)

        for item in result_items:
            # Extract link and title
            link_elem = item.find('a')
            if not link_elem:
                continue

            url = link_elem.get('href', '')
            title = link_elem.get_text(strip=True)

            # Extract snippet from resultBody
            snippet_elem = item.find('div', class_='resultBody')
            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""

            articles.append({
                "title": title,
                "url": url,
                "snippet": snippet
            })

        logger.info(f"Found {len(articles)} articles")
        return {"results": articles}

    except Exception as e:
        logger.error(f"Error searching DoorDash help: {e}")
        return {"error": f"Unable to fetch help articles: {str(e)}"}


@tool
def fetch_help_article(url: str) -> str:
    """
    Fetch the full content of a DoorDash help article as markdown.

    Args:
        url: Article URL (relative path like '/merchants/s/article/...' or full URL)

    Returns:
        Clean markdown content of the article.
        On error, returns error message as string.
    """
    try:
        # Initialize Firecrawl client
        settings = get_settings()
        firecrawl = FirecrawlApp(api_key=settings.firecrawl_api_key)

        # Prepend base URL if relative path
        if url.startswith('/'):
            full_url = f"https://help.doordash.com{url}"
        else:
            full_url = url

        logger.info(f"Fetching help article: {full_url}")

        # Scrape article content
        response = firecrawl.scrape_url(full_url, formats=['markdown'])
        markdown_content = response.get('markdown', '')

        logger.info(f"Fetched article ({len(markdown_content)} characters)")
        return markdown_content

    except Exception as e:
        logger.error(f"Error fetching article {url}: {e}")
        return f"Error fetching article: {str(e)}"
