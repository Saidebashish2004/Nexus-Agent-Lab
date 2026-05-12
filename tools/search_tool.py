from langchain_tavily import TavilySearch
import os

def get_web_search_tool():
    # 'include_raw_content="markdown"' is a secret weapon for 2026 agents.
    # It allows the researcher to see the full content of the page, not just a snippet.
    return TavilySearch(max_results=5, include_raw_content="markdown")