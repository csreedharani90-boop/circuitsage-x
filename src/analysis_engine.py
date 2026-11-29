
import re
from collections import Counter


STOP_WORDS = {
    "that", "this", "with", "from", "which", "these",
    "those", "their", "there", "they", "them", "have",
    "has", "had", "were", "been", "being", "will",
    "would", "could", "should", "about", "into", "than",
    "then", "also", "such", "more", "most", "some",
    "many", "much", "very", "over", "under", "between",
    "through", "using", "used", "use", "based", "work",
    "paper", "study", "research", "results", "result",
    "which", "while", "where", "when", "what", "their"
}


def split_sentences(text):
    """Split abstract text into sentences."""

    if not text:
        return []

    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text.strip())
        if sentence.strip()
    ]


def analyse_paper(paper):
    """Extract evidence from a research paper abstract."""

    abstract = paper.get("abstract", "")
    sentences = split_sentences(abstract)

    categories = {
        "problem": [
            "problem", "challenge", "issue",
            "difficult", "lack of", "limitation of",
            "remain a challenge", "gap in"
        ],

        "methodology": [
            "we propose", "we present", "we develop",
            "we introduce", "we employ", "we apply",
            "our approach", "our method",
            "methodology", "algorithm",
            "framework", "technique"
        ],

        "findings": [
            "we found", "our findings", "results show",
            "results indicate", "we demonstrate",
            "we observed", "outperforms",
            "improved accuracy", "experimental results",
            "significantly improves"
        ],

        "limitations": [
            "limitation", "drawback", "however",
            "shortcoming", "restricted", "not address",
            "remains unclear", "is limited by"
        ],

        "future_work": [
            "future work", "future research",
            "further investigation", "future studies",
            "should be explored", "remain unexplored"
        ]
    }

    evidence = {}

    for category, keywords in categories.items():

        evidence[category] = [
            sentence
            for sentence in sentences
            if any(
                keyword in sentence.lower()
                for keyword in keywords
            )
        ]

    return {
        "title": paper.get("title", "Unknown"),
        "authors": paper.get("authors", []),
        "url": paper.get("url", ""),
        "problem_evidence": evidence["problem"],
        "methodology_evidence": evidence["methodology"],
        "findings_evidence": evidence["findings"],
        "limitations_evidence": evidence["limitations"],
        "future_work_evidence": evidence["future_work"],
        "abstract": abstract
    }


def compare_papers(papers):
    """Compare papers using meaningful abstract terms."""

    analyses = [
        analyse_paper(paper)
        for paper in papers
    ]

    all_words = []

    for paper in papers:

        words = re.findall(
            r"\b[a-zA-Z]{4,}\b",
            paper.get("abstract", "").lower()
        )

        useful_words = [
            word for word in words
            if word not in STOP_WORDS
        ]

        all_words.extend(useful_words)

    common_terms = Counter(all_words).most_common(15)

    return {
        "paper_count": len(analyses),
        "analyses": analyses,
        "common_terms": common_terms
    }


def suggest_research_gaps(papers):
    """Extract evidence-backed candidate research directions."""

    analyses = [
        analyse_paper(paper)
        for paper in papers
    ]

    gaps = []

    for analysis in analyses:

        for sentence in analysis["limitations_evidence"]:

            gaps.append({
                "paper": analysis["title"],
                "evidence": sentence,
                "source": analysis["url"],
                "type": "Reported limitation"
            })

        for sentence in analysis["future_work_evidence"]:

            gaps.append({
                "paper": analysis["title"],
                "evidence": sentence,
                "source": analysis["url"],
                "type": "Suggested future work"
            })

    return gaps

