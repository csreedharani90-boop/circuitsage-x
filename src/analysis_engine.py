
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
    "while", "where", "when", "what"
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


# These patterns identify candidate evidence.
# They do not prove scientific correctness or research novelty.

EVIDENCE_PATTERNS = {

    "problem": [
        r"\bproblem(s)?\b",
        r"\bchallenge(s)?\b",
        r"\bissue(s)?\b",
        r"\bdifficult(y|ies)\b",
        r"\bbarrier(s)?\b",
        r"\bobstacle(s)?\b",
        r"\black of\b",
        r"\bneed for\b",
        r"\bremain(s)? unresolved\b",
        r"\bremain(s)? a challenge\b",
        r"\bnot yet solved\b",
        r"\bopen problem(s)?\b",
        r"\bresearch gap\b",
        r"\bgap in\b",
        r"\bpoor performance\b",
        r"\buncertain(ty)?\b",
        r"\bconcern(s)?\b",
        r"\bdifficult to\b",
        r"\bunable to\b",
        r"\bhas not been explored\b",
        r"\bhas not been investigated\b",
        r"\bnot been studied\b",
        r"\bnot been addressed\b",
        r"\bsecurity issues\b",
        r"\bnot enough support\b",
        r"\binsufficient support\b",
        r"\bhow hard\b",
        r"\bremains a problem\b"
    ],

    "methodology": [
        r"\bwe propose\b",
        r"\bwe present\b",
        r"\bwe develop\b",
        r"\bwe introduce\b",
        r"\bwe employ\b",
        r"\bwe apply\b",
        r"\bwe review\b",
        r"\bwe examine\b",
        r"\bwe evaluate\b",
        r"\bwe analyze\b",
        r"\bwe analyse\b",
        r"\bour approach\b",
        r"\bour method\b",
        r"\bour framework\b",
        r"\bmethodology\b",
        r"\balgorithm\b",
        r"\bframework\b",
        r"\btechnique\b",
        r"\bexperimental setup\b",
        r"\bcase study\b",
        r"\bcomprehensive examination\b",
        r"\bsystematic review\b",
        r"\bwe conduct\b",
        r"\bwe perform\b",
        r"\bwe define\b",
        r"\bwe create\b",
        r"\bwe construct\b",
        r"\bwe follow an iterative\b",
        r"\bsemi-structured interviews\b",
        r"\binterviews with\b",
        r"\bquantitative survey\b",
        r"\bqualitative survey\b",
        r"\bwe surveyed\b",
        r"\bsurveyed the\b",
        r"\bparticipants\b",
        r"\bquestionnaire\b",
        r"\bdata collection\b",
        r"\bwe collected data\b",
        r"\bwe recruited\b",
        r"\bworkshop with\b",
        r"\bsecond workshop\b",
        r"\bwe analyzed the data\b"
    ],

    "findings": [
        r"\bwe found\b",
        r"\bour findings\b",
        r"\bfindings show\b",
        r"\bfindings suggest\b",
        r"\bfindings indicate\b",
        r"\bresults show\b",
        r"\bresults indicate\b",
        r"\bresults suggest\b",
        r"\bwe demonstrate\b",
        r"\bwe observed\b",
        r"\bour analysis reveals\b",
        r"\bthe analysis reveals\b",
        r"\bwe identified\b",
        r"\bwe show that\b",
        r"\bwe conclude\b",
        r"\bour study reveals\b",
        r"\bexperimental results\b",
        r"\boutperforms\b",
        r"\bimproved accuracy\b",
        r"\bsignificantly improves\b",
        r"\bwas effective\b",
        r"\bwas found to\b",
        r"\bdemonstrates that\b",
        r"\bindicate that\b",
        r"\breveals that\b",
        r"\bour results highlight\b",
        r"\bwe establish\b",
        r"\bhas led to findings\b",
        r"\blead to findings\b",
        r"\bthere appears to be\b",
        r"\bwe find that\b",
        r"\bwe found that\b",
        r"\bthe majority of\b",
        r"\bparticipants reported\b",
        r"\bparticipants indicated\b",
        r"\bthe results highlight\b",
        r"\bmore needs to be done\b",
        r"\bare keen on\b",
        r"\bare willing to\b",
        r"\bdo want to help\b",
        r"\bdoes not prioritize\b",
        r"\bnot a priority\b",
        r"\bno longer a priority\b",
        r"\bwe identify and introduce\b"
    ],

    "limitations": [
        r"\blimitation(s)?\b",
        r"\bdrawback(s)?\b",
        r"\bshortcoming(s)?\b",
        r"\bweakness(es)?\b",
        r"\brestricted\b",
        r"\bnot address(es|ed)?\b",
        r"\bdoes not address\b",
        r"\bdo not address\b",
        r"\bremains unclear\b",
        r"\bis limited by\b",
        r"\bare limited by\b",
        r"\blimited scope\b",
        r"\bconstraints?\b",
        r"\bcannot capture\b",
        r"\bcannot explain\b",
        r"\bnot considered\b",
        r"\bnot included\b",
        r"\boutside the scope\b",
        r"\bwe did not\b",
        r"\bthis study does not\b",
        r"\bthis work does not\b",
        r"\bsmall sample size\b",
        r"\blimited sample\b",
        r"\bonly evaluated\b",
        r"\bnot generalizable\b",
        r"\bcannot be generalized\b"
    ],

    "future_work": [
        r"\bfuture work\b",
        r"\bfuture research\b",
        r"\bfuture studies\b",
        r"\bfurther investigation\b",
        r"\bfurther research\b",
        r"\bfuture directions\b",
        r"\bshould be explored\b",
        r"\bremain unexplored\b",
        r"\bremains to be explored\b",
        r"\bneeds further investigation\b",
        r"\bwarrants further\b",
        r"\bfurther studies are needed\b",
        r"\badditional research\b",
        r"\bwe plan to\b",
        r"\bwe intend to\b",
        r"\bin future\b",
        r"\bopen direction(s)?\b",
        r"\bfuture efforts\b",
        r"\bneed for integrating\b",
        r"\bneed for further\b",
        r"\bresearch directions\b",
        r"\bfuture work should\b",
        r"\bshould be investigated\b",
        r"\bshould be examined\b",
        r"\bwe leave .* for future\b"
    ]
}


def find_matching_evidence(sentence, patterns):
    """Check whether a sentence matches any category pattern."""

    sentence_lower = sentence.lower()

    return any(
        re.search(pattern, sentence_lower)
        for pattern in patterns
    )


def analyse_paper(paper):
    """Extract candidate evidence sentences from a research abstract."""

    abstract = paper.get("abstract", "") or ""
    sentences = split_sentences(abstract)

    evidence = {
        category: []
        for category in EVIDENCE_PATTERNS
    }

    for sentence in sentences:

        for category, patterns in EVIDENCE_PATTERNS.items():

            if find_matching_evidence(sentence, patterns):
                evidence[category].append(sentence)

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
    """
    Compare papers using keyword frequency
    and distinct-paper coverage.
    """

    analyses = [
        analyse_paper(paper)
        for paper in papers
    ]

    total_word_counts = Counter()
    paper_coverage = Counter()

    for paper in papers:

        abstract = (
            paper.get("abstract", "") or ""
        ).lower()

        words = re.findall(
            r"\b[a-zA-Z]{4,}\b",
            abstract
        )

        useful_words = [
            word for word in words
            if word not in STOP_WORDS
        ]

        total_word_counts.update(useful_words)
        paper_coverage.update(set(useful_words))

    common_terms = total_word_counts.most_common(15)

    term_coverage = []

    for term, paper_count in paper_coverage.items():

        if paper_count >= 2:

            term_coverage.append({
                "term": term,
                "paper_count": paper_count,
                "total_occurrences": total_word_counts[term]
            })

    term_coverage.sort(
        key=lambda item: (
            item["paper_count"],
            item["total_occurrences"]
        ),
        reverse=True
    )

    return {
        "paper_count": len(analyses),
        "analyses": analyses,
        "common_terms": common_terms,
        "term_coverage": term_coverage[:15]
    }


def suggest_research_gaps(papers):
    """Extract evidence-backed candidate research directions."""

    analyses = [
        analyse_paper(paper)
        for paper in papers
    ]

    gaps = []
    seen = set()

    for analysis in analyses:

        evidence_groups = [
            (
                analysis["limitations_evidence"],
                "Reported limitation"
            ),
            (
                analysis["future_work_evidence"],
                "Suggested future work"
            )
        ]

        for sentences, evidence_type in evidence_groups:

            for sentence in sentences:

                key = (
                    analysis["title"],
                    sentence,
                    evidence_type
                )

                if key in seen:
                    continue

                seen.add(key)

                gaps.append({
                    "paper": analysis["title"],
                    "evidence": sentence,
                    "source": analysis["url"],
                    "type": evidence_type
                })

    return gaps
