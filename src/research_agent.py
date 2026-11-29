
import requests
import feedparser


ARXIV_API = "https://export.arxiv.org/api/query"


def search_papers(topic, max_results=10):
    """Search arXiv for real academic research papers."""

    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Research topic cannot be empty.")

    max_results = max(1, min(int(max_results), 30))

    params = {
        "search_query": f"all:{topic.strip()}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    }

    response = requests.get(
        ARXIV_API,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    feed = feedparser.parse(response.text)

    papers = []

    for entry in feed.entries:
        papers.append({
            "title": entry.get("title", "Unknown title").strip(),
            "authors": [
                author.get("name", "Unknown")
                for author in entry.get("authors", [])
            ],
            "abstract": entry.get("summary", "").strip(),
            "published": entry.get("published", ""),
            "url": entry.get("link", ""),
            "source": "arXiv",
        })

    return papers
