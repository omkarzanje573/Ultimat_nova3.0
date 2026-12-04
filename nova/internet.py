import requests
from bs4 import BeautifulSoup


def search_web(query: str, limit: int = 5) -> list[dict]:
    response = requests.get(
        "https://html.duckduckgo.com/html/",
        params={"q": query},
        headers={"User-Agent": "NOVA-AI-OS/3.0"},
        timeout=15,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    results = []
    for item in soup.select(".result")[:limit]:
        title = item.select_one(".result__a")
        snippet = item.select_one(".result__snippet")
        if title:
            results.append({
                "title": title.get_text(" ", strip=True),
                "url": title.get("href"),
                "snippet": snippet.get_text(" ", strip=True) if snippet else "",
            })
    return results
