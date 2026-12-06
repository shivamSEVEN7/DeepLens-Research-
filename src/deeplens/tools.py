from langchain_core.tools import tool
from curl_cffi import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
import logging

from dotenv import load_dotenv


load_dotenv()

logger = logging.getLogger(__name__)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@tool
def web_search(query: str) -> str:
    """Search the web, prioritizing recent information from the last 30 days.
    If insufficient results are found, search without date restrictions."""
    logger.info("web_search: %s", query)

    results = tavily.search(
        query=query,
        max_results=5,
        search_depth="advanced",
        time_range="month"
    )

    search_results = results.get("results", [])

    if len(search_results) < 3:
        results = tavily.search(
            query=query,
            max_results=5,
            search_depth="advanced"
        )
        search_results = results.get("results", [])

    if not search_results:
        return "No relevant search results found."

    output = []
    for result in search_results:
        output.append(
            f"Title: {result['title']}\n"
            f"URL: {result['url']}\n"
            f"Snippet: {result['content'][:500]}"
        )

    return "\n\n---\n\n".join(output)


@tool
def scrape_url(url: str) -> str:
    """Scrape a webpage and return clean text content for deeper research."""
    logger.info("scrape_url: %s", url)

    try:
        resp = requests.get(url, timeout=10, impersonate="chrome")
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)
        return text[:5000] if text else "No readable content found."

    except Exception as e:
        return f"Could not process webpage: {str(e)}"