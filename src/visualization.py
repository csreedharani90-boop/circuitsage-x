
import re
from collections import Counter

import networkx as nx
import plotly.graph_objects as go


STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "are",
    "was", "were", "have", "has", "had", "been", "being", "into",
    "using", "used", "use", "based", "between", "through", "their",
    "these", "those", "which", "while", "where", "when", "what",
    "how", "can", "could", "would", "should", "will", "may",
    "might", "also", "more", "most", "such", "than", "then",
    "not", "but", "our", "its", "they", "them", "we", "you",
    "paper", "study", "propose", "proposed", "approach",
    "method", "methods", "result", "results", "research",
    "system", "systems", "model", "models", "data"
}


def extract_keywords(paper, limit=5):
    """Extract frequent meaningful terms from a paper title and abstract."""
    text = (
        str(paper.get("title", "")) + " " +
        str(paper.get("abstract", ""))
    ).lower()

    words = re.findall(r"\b[a-z][a-z0-9-]{2,}\b", text)
    words = [
        word for word in words
        if word not in STOPWORDS and not word.isdigit()
    ]

    return [word for word, _ in Counter(words).most_common(limit)]


def create_knowledge_graph(papers):
    """
    Build an interactive paper-topic graph.

    Connections represent shared extracted keywords.
    They do not claim verified semantic relationships.
    """
    graph = nx.Graph()

    for index, paper in enumerate(papers):
        title = str(paper.get("title", "Untitled paper"))
        paper_id = f"paper_{index}"

        keywords = extract_keywords(paper)

        graph.add_node(
            paper_id,
            label=title[:65],
            full_title=title,
            node_type="paper",
            url=paper.get("url", "")
        )

        for keyword in keywords:
            topic_id = f"topic_{keyword}"

            if not graph.has_node(topic_id):
                graph.add_node(
                    topic_id,
                    label=keyword,
                    node_type="topic"
                )

            graph.add_edge(paper_id, topic_id)

    if graph.number_of_nodes() == 0:
        return None, {
            "papers": 0,
            "topics": 0,
            "connections": 0
        }

    positions = nx.spring_layout(
        graph,
        seed=42,
        k=0.9,
        iterations=80
    )

    edge_x = []
    edge_y = []

    for source, target in graph.edges():
        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(width=1, color="rgba(120,140,170,0.35)"),
        hoverinfo="none",
        showlegend=False
    )

    paper_x, paper_y, paper_text, paper_hover = [], [], [], []
    topic_x, topic_y, topic_text, topic_hover = [], [], [], []

    for node, attributes in graph.nodes(data=True):
        x, y = positions[node]
        degree = graph.degree(node)

        if attributes["node_type"] == "paper":
            paper_x.append(x)
            paper_y.append(y)
            paper_text.append(attributes["label"])
            paper_hover.append(
                f"<b>{attributes['full_title']}</b><br>"
                f"Shared keyword connections: {degree}<br>"
                f"<a href='{attributes['url']}'>Open paper</a>"
            )
        else:
            topic_x.append(x)
            topic_y.append(y)
            topic_text.append(attributes["label"])
            topic_hover.append(
                f"<b>Topic: {attributes['label']}</b><br>"
                f"Connected papers: {degree}"
            )

    paper_trace = go.Scatter(
        x=paper_x,
        y=paper_y,
        mode="markers+text",
        text=paper_text,
        textposition="bottom center",
        textfont=dict(size=9),
        hovertext=paper_hover,
        hoverinfo="text",
        marker=dict(
            size=18,
            symbol="circle",
            color="#FF6347",
            line=dict(width=2, color="#ffffff")
        ),
        name="Research Papers"
    )

    topic_trace = go.Scatter(
        x=topic_x,
        y=topic_y,
        mode="markers+text",
        text=topic_text,
        textposition="top center",
        textfont=dict(size=11),
        hovertext=topic_hover,
        hoverinfo="text",
        marker=dict(
            size=13,
            symbol="diamond",
            color="#00D4AA",
            line=dict(width=1, color="#ffffff")
        ),
        name="Shared Topics"
    )

    figure = go.Figure(
        data=[edge_trace, paper_trace, topic_trace]
    )

    figure.update_layout(
        title="Research Knowledge Graph",
        template="plotly_dark",
        height=650,
        showlegend=True,
        hovermode="closest",
        margin=dict(l=20, r=20, t=60, b=20),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        legend=dict(orientation="h", y=1.02)
    )

    topic_count = sum(
        1 for _, data in graph.nodes(data=True)
        if data["node_type"] == "topic"
    )

    return figure, {
        "papers": len(papers),
        "topics": topic_count,
        "connections": graph.number_of_edges()
    }


# ==========================================================
# EVIDENCE-BASED RESEARCH GAP RADAR
# ==========================================================

def create_gap_radar(papers):
    """
    Visualize the number of selected papers containing
    explicit evidence in each research category.

    This does not calculate research-gap severity.
    """

    from src.analysis_engine import analyse_paper

    categories = {
        "Research Problems": "problem_evidence",
        "Methodologies": "methodology_evidence",
        "Research Findings": "findings_evidence",
        "Reported Limitations": "limitations_evidence",
        "Future Work": "future_work_evidence"
    }

    counts = {
        name: 0 for name in categories
    }

    evidence = []

    for paper in papers:

        analysis = analyse_paper(paper)

        for label, key in categories.items():

            statements = analysis.get(key, [])

            if statements:

                # Count each paper only once per category.
                counts[label] += 1

                # Keep the actual supporting statements.
                if label in [
                    "Reported Limitations",
                    "Future Work"
                ]:

                    for statement in statements:

                        evidence.append({
                            "category": label,
                            "paper": analysis.get(
                                "title", "Untitled paper"
                            ),
                            "statement": statement,
                            "url": analysis.get("url", "")
                        })

    labels = list(counts.keys())
    values = list(counts.values())

    figure = go.Figure()

    if labels and values:

        figure.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=labels + [labels[0]],
                fill="toself",
                name="Papers containing evidence",
                line=dict(
                    color="#00D4AA",
                    width=3
                ),
                fillcolor="rgba(0, 212, 170, 0.18)"
            )
        )

    figure.update_layout(
        title="Research Evidence Radar",
        template="plotly_dark",
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, max(len(papers), 1)],
                dtick=1
            )
        ),
        showlegend=False,
        height=480,
        margin=dict(
            l=70,
            r=70,
            t=70,
            b=50
        )
    )

    return figure, counts, evidence
