from tavily import TavilyClient
import os

def searcher(state: dict) -> dict:
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    results = client.search(query=state["topic"], max_results=5)
    raw = "\n\n".join(
        f"Title: {r['title']}\nURL: {r['url']}\nContent: {r['content']}"
        for r in results.get("results", [])
    )
    return {**state, "raw_research": raw}
