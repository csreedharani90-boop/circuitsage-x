
import streamlit as st
import requests

from src.research_agent import search_papers
from src.database import create_database, save_papers, get_all_papers

from src.analysis_engine import (
    analyse_paper,
    compare_papers,
    suggest_research_gaps
)

from src.safety_monitor import (
    validate_paper,
    write_audit_event
)

from src.visualization import (
    create_knowledge_graph,
    create_gap_radar
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CircuitSage X",
    page_icon="🔬",
    layout="wide"
)

create_database()


# ============================================================
# HEADER
# ============================================================

st.title("🔬 CircuitSage X")
st.subheader("From Research Evidence to New Discoveries")

st.write(
    "An academic research discovery platform that transforms "
    "research papers into evidence-backed insights."
)

st.divider()


# ============================================================
# NAVIGATION
# ============================================================

search_tab, analysis_tab, library_tab = st.tabs([
    "🔎 Discover Papers",
    "🧠 Research Intelligence",
    "📚 Research Library"
])


# ============================================================
# TAB 1: DISCOVER PAPERS
# ============================================================

with search_tab:

    st.header("Discover Academic Research")

    topic = st.text_input(
        "Enter your research topic",
        placeholder="Artificial Intelligence in Healthcare"
    )

    max_results = st.slider(
        "Number of papers",
        1,
        30,
        10
    )

    if st.button("Search Research Papers", type="primary"):

        if not topic.strip():

            st.warning("Please enter a research topic.")

        else:

            with st.spinner("Searching arXiv..."):

                try:

                    raw_results = search_papers(topic, max_results)

                    safe_results = []
                    blocked_count = 0
                    warning_count = 0

                    for paper in raw_results:

                        validation = validate_paper(paper)

                        if validation["valid"]:

                            safe_results.append(paper)

                            if validation["warnings"]:
                                warning_count += 1

                        else:
                            blocked_count += 1

                    st.session_state["search_results"] = safe_results

                    write_audit_event(
                        "research_search_completed",
                        {
                            "topic": topic,
                            "papers_received": len(raw_results),
                            "papers_accepted": len(safe_results),
                            "papers_blocked": blocked_count,
                            "papers_with_warnings": warning_count
                        }
                    )

                    st.success(
                        f"Found {len(safe_results)} valid research papers."
                    )

                    if blocked_count:

                        st.warning(
                            f"{blocked_count} papers were blocked "
                            "because they failed validation."
                        )

                    if warning_count:

                        st.warning(
                            f"{warning_count} papers contain potentially "
                            "suspicious text. Treat their contents as "
                            "untrusted research data."
                        )

                except requests.exceptions.RequestException as error:

                    st.error(f"Search connection failed: {error}")

                except Exception as error:

                    st.error(f"Unexpected error: {error}")

    results = st.session_state.get("search_results", [])

    if results:

        if st.button("Save All Results to Research Library"):

            save_papers(results)

            write_audit_event(
                "research_papers_saved",
                {
                    "papers_saved": len(results)
                }
            )

            st.success("Research papers saved!")

        for index, paper in enumerate(results, start=1):

            with st.expander(f"{index}. {paper['title']}"):

                validation = validate_paper(paper)

                if validation["warnings"]:

                    st.warning(
                        "Potential prompt-injection text detected. "
                        "Treat this paper's content as untrusted data."
                    )

                st.write("**Authors:**", ", ".join(paper["authors"]))
                st.write("**Published:**", paper["published"])
                st.write("**Abstract:**", paper["abstract"])

                if paper["url"]:

                    st.markdown(
                        f"[Read Original Paper]({paper['url']})"
                    )


# ============================================================
# TAB 2: RESEARCH INTELLIGENCE
# ============================================================

with analysis_tab:

    st.header("🧠 Research Intelligence Centre")

    saved_papers = get_all_papers()
    recent_papers = st.session_state.get("search_results", [])

    # Combine papers and remove duplicate URLs

    all_papers = []
    seen_urls = set()

    for paper in recent_papers + saved_papers:

        url = paper.get("url", "")

        if url and url not in seen_urls:

            all_papers.append(paper)
            seen_urls.add(url)

    if not all_papers:

        st.info(
            "Search for papers or save papers to begin analysis."
        )

    else:

        st.write(
            "Select research papers to analyse, compare "
            "and investigate possible research gaps."
        )

        # Validate papers before analysis

        validated_papers = []

        for paper in all_papers:

            validation = validate_paper(paper)

            if validation["valid"]:
                validated_papers.append(paper)

        if len(validated_papers) < len(all_papers):

            st.warning(
                "Some papers were excluded from analysis "
                "because they failed safety validation."
            )

        paper_options = {
            f"{index + 1}. {paper['title']}": paper
            for index, paper in enumerate(validated_papers)
        }

        selected_titles = st.multiselect(
            "Select papers for research analysis",
            options=list(paper_options.keys())
        )

        selected_papers = [
            paper_options[title]
            for title in selected_titles
        ]

        if selected_papers:

            # ====================================================
            # FEATURE 1: KNOWLEDGE GRAPH
            # ====================================================

            st.divider()

            st.subheader(
                "🕸️ Interactive Research Knowledge Graph"
            )

            st.write(
                "Explore connections between your selected research "
                "papers and their commonly extracted topics."
            )

            try:

                figure, graph_stats = create_knowledge_graph(
                    selected_papers
                )

                if figure is not None:

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Research Papers",
                        graph_stats["papers"]
                    )

                    col2.metric(
                        "Research Topics",
                        graph_stats["topics"]
                    )

                    col3.metric(
                        "Topic Connections",
                        graph_stats["connections"]
                    )

                    st.plotly_chart(
                        figure,
                        use_container_width=True
                    )

                    st.caption(
                        "Graph connections represent shared keywords "
                        "extracted from paper titles and abstracts. "
                        "They are not verified semantic relationships."
                    )

                    st.markdown(
                        "**How to read the graph:** "
                        "Circles represent research papers. "
                        "Diamonds represent extracted research topics. "
                        "Lines represent shared keyword connections."
                    )

                else:

                    st.info(
                        "Not enough research data to build the graph."
                    )

            except Exception as error:

                st.error(
                    f"Knowledge Graph could not be generated: {error}"
                )

            # ====================================================
            # FEATURE 2: RESEARCH GAP RADAR
            # ====================================================

            st.divider()

            st.subheader(
                "🎯 Evidence-Based Research Gap Radar"
            )

            st.write(
                "Explore research problems, methodologies, findings, "
                "limitations and future-work evidence across your "
                "selected papers."
            )

            try:

                radar, evidence_counts, gap_evidence = create_gap_radar(
                    selected_papers
                )

                metric_cols = st.columns(5)

                for col, (label, count) in zip(
                    metric_cols,
                    evidence_counts.items()
                ):

                    col.metric(label, count)

                st.plotly_chart(
                    radar,
                    use_container_width=True
                )

                st.markdown(
                    "### 🔍 Supporting Research Evidence"
                )

                if gap_evidence:

                    for index, item in enumerate(
                        gap_evidence,
                        start=1
                    ):

                        with st.expander(
                            f"{index}. {item['category']} — {item['paper']}"
                        ):

                            st.write(item["statement"])

                            if item["url"]:

                                st.markdown(
                                    f"[Verify Original Paper]({item['url']})"
                                )

                else:

                    st.info(
                        "No explicit limitation or future-work statements "
                        "were detected in these abstracts."
                    )

                st.caption(
                    "Radar values represent the number of selected papers "
                    "containing matching evidence. They do not measure "
                    "research-gap severity or prove research novelty."
                )

            except Exception as error:

                st.error(
                    f"Research Gap Radar could not be generated: {error}"
                )

            # ====================================================
            # FEATURE 3: AUTONOMOUS RESEARCH MISSION
            # ====================================================

            st.divider()

            st.subheader("🚀 Autonomous Research Mission")

            st.write(
                "Launch a complete research workflow. CircuitSage X "
                "will validate, analyse, compare and identify "
                "candidate research directions from your selected papers."
            )

            st.markdown(
                """
                **Mission workflow**

                🔐 Validate → 🧠 Analyse → 📊 Compare
                → 💡 Identify Gaps → 📄 Generate Report
                """
            )

            st.info(
                f"Mission ready: {len(selected_papers)} papers selected."
            )

            if st.button(
                "🚀 Launch Autonomous Research Mission",
                type="primary",
                use_container_width=True,
                key="launch_research_mission"
            ):

                try:

                    mission_analyses = []
                    mission_report = []

                    with st.status(
                        "Research Mission in progress...",
                        expanded=True
                    ) as mission_status:

                        mission_report.append(
                            "# CircuitSage X – Research Mission Report"
                        )

                        mission_report.append("")
                        mission_report.append(
                            "Generated by CircuitSage X"
                        )

                        mission_report.append(
                            f"Selected papers: {len(selected_papers)}"
                        )

                        mission_report.append("")

                        # STAGE 1: VALIDATION

                        st.write(
                            "🔐 Stage 1/5: Validating research papers..."
                        )

                        valid_mission_papers = []

                        for paper in selected_papers:

                            validation = validate_paper(paper)

                            if validation["valid"]:
                                valid_mission_papers.append(paper)

                        mission_report.append(
                            "## 1. Source Validation"
                        )

                        mission_report.append(
                            f"- Valid papers: {len(valid_mission_papers)}"
                        )

                        mission_report.append(
                            f"- Excluded papers: "
                            f"{len(selected_papers) - len(valid_mission_papers)}"
                        )

                        mission_report.append("")

                        # STAGE 2: INDIVIDUAL ANALYSIS

                        st.write(
                            "🧠 Stage 2/5: Analysing research evidence..."
                        )

                        for paper in valid_mission_papers:

                            analysis = analyse_paper(paper)
                            mission_analyses.append(analysis)

                        mission_report.append(
                            "## 2. Individual Paper Analysis"
                        )

                        evidence_fields = [
                            ("Research Problem", "problem_evidence"),
                            ("Methodology", "methodology_evidence"),
                            ("Findings", "findings_evidence"),
                            ("Limitations", "limitations_evidence"),
                            ("Future Work", "future_work_evidence")
                        ]

                        for analysis in mission_analyses:

                            mission_report.append("")
                            mission_report.append(
                                f"### {analysis['title']}"
                            )

                            for label, field in evidence_fields:

                                mission_report.append(
                                    f"**{label}:**"
                                )

                                evidence = analysis.get(field, [])

                                if evidence:

                                    for item in evidence:

                                        mission_report.append(
                                            f"- {item}"
                                        )

                                else:

                                    mission_report.append(
                                        "- No explicit evidence detected."
                                    )

                            if analysis.get("url"):

                                mission_report.append(
                                    f"[Open original paper]({analysis['url']})"
                                )

                        mission_report.append("")

                        # STAGE 3: CROSS-PAPER COMPARISON

                        st.write(
                            "📊 Stage 3/5: Comparing selected papers..."
                        )

                        mission_report.append(
                            "## 3. Cross-Paper Comparison"
                        )

                        if len(valid_mission_papers) >= 2:

                            comparison = compare_papers(
                                valid_mission_papers
                            )

                            mission_report.append(
                                f"- Papers compared: "
                                f"{comparison['paper_count']}"
                            )

                            mission_report.append(
                                "### Keywords appearing across abstracts"
                            )

                            for term, count in comparison["common_terms"]:

                                mission_report.append(
                                    f"- {term}: {count} total occurrences"
                                )

                            mission_report.append(
                                "### Distinct-paper keyword coverage"
                            )

                            for item in comparison.get("term_coverage", []):

                                mission_report.append(
                                    f"- {item['term']}: "
                                    f"{item['paper_count']} papers; "
                                    f"{item['total_occurrences']} occurrences"
                                )

                        else:

                            mission_report.append(
                                "At least two valid papers are needed "
                                "for cross-paper comparison."
                            )

                        mission_report.append("")

                        # STAGE 4: CANDIDATE RESEARCH GAPS

                        st.write(
                            "💡 Stage 4/5: Identifying candidate research gaps..."
                        )

                        gaps = suggest_research_gaps(
                            valid_mission_papers
                        )

                        mission_report.append(
                            "## 4. Candidate Research Directions"
                        )

                        if gaps:

                            for index, gap in enumerate(
                                gaps,
                                start=1
                            ):

                                mission_report.append(
                                    f"### {index}. {gap['type']}"
                                )

                                mission_report.append(
                                    f"- Paper: {gap['paper']}"
                                )

                                mission_report.append(
                                    f"- Evidence: {gap['evidence']}"
                                )

                                if gap.get("source"):

                                    mission_report.append(
                                        f"- Source: {gap['source']}"
                                    )

                        else:

                            mission_report.append(
                                "No explicit limitations or future-work "
                                "statements were detected."
                            )

                        mission_report.append("")

                        # STAGE 5: KNOWLEDGE CONNECTIONS

                        st.write(
                            "🕸️ Stage 5/5: Preparing research connections..."
                        )

                        mission_report.append(
                            "## 5. Research Knowledge Connections"
                        )

                        mission_report.append(
                            "The knowledge graph connects papers using "
                            "commonly extracted keywords from titles "
                            "and abstracts."
                        )

                        mission_report.append(
                            "These connections are not verified "
                            "semantic relationships."
                        )

                        mission_report.append("")

                        # DISCLAIMER

                        mission_report.append(
                            "## Important Research Disclaimer"
                        )

                        mission_report.append(
                            "Evidence and candidate research directions "
                            "are generated using automated text analysis. "
                            "They require human verification. Candidate "
                            "gaps are not proof of research novelty."
                        )

                        # SAVE REPORT

                        st.session_state["mission_report"] = (
                            "\n".join(mission_report)
                        )

                        st.session_state["mission_paper_urls"] = [
                            paper.get("url", "")
                            for paper in selected_papers
                        ]

                        # AUDIT LOG

                        write_audit_event(
                            "autonomous_research_mission_completed",
                            {
                                "papers_selected": len(selected_papers),
                                "papers_analysed": len(mission_analyses),
                                "candidate_gaps": len(gaps)
                            }
                        )

                        mission_status.update(
                            label="Research Mission completed!",
                            state="complete",
                            expanded=False
                        )

                    st.success(
                        "Research Mission completed successfully! "
                        "Your report is ready."
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Papers Analysed",
                        len(mission_analyses)
                    )

                    col2.metric(
                        "Candidate Directions",
                        len(gaps)
                    )

                    col3.metric(
                        "Workflow Stages",
                        5
                    )

                except Exception as error:

                    st.error(
                        f"Research Mission failed: {error}"
                    )

            # DOWNLOAD MISSION REPORT

            current_paper_urls = [
                paper.get("url", "")
                for paper in selected_papers
            ]

            saved_report = st.session_state.get(
                "mission_report"
            )

            saved_paper_urls = st.session_state.get(
                "mission_paper_urls",
                []
            )

            if saved_report and saved_paper_urls == current_paper_urls:

                st.success(
                    "Your Research Mission report is ready."
                )

                st.download_button(
                    label="📥 Download Research Mission Report",
                    data=saved_report,
                    file_name=(
                        "CircuitSage_X_Research_Mission_Report.md"
                    ),
                    mime="text/markdown",
                    use_container_width=True,
                    key="download_mission_report"
                )

            # ====================================================
            # FEATURE 4: INDIVIDUAL PAPER ANALYSIS
            # ====================================================

            st.divider()

            st.subheader("📄 Individual Paper Analysis")

            for index, paper in enumerate(
                selected_papers,
                start=1
            ):

                analysis = analyse_paper(paper)

                with st.expander(
                    f"{index}. {analysis['title']}",
                    expanded=False
                ):

                    evidence_fields = [
                        ("Research problem evidence", "problem_evidence"),
                        ("Methodology evidence", "methodology_evidence"),
                        ("Findings evidence", "findings_evidence"),
                        ("Limitations", "limitations_evidence"),
                        ("Future research directions", "future_work_evidence")
                    ]

                    for label, field in evidence_fields:

                        st.markdown(f"**{label}**")

                        evidence = analysis.get(field, [])

                        if evidence:

                            for item in evidence:
                                st.write("- " + item)

                        else:

                            st.caption(
                                "No explicit evidence detected."
                            )

                    if analysis["url"]:

                        st.markdown(
                            f"[Verify original source]({analysis['url']})"
                        )

            # ====================================================
            # FEATURE 5: IMPROVED CROSS-PAPER COMPARISON
            # ====================================================

            st.divider()

            st.subheader("📊 Cross-Paper Comparison")

            if len(selected_papers) >= 2:

                comparison = compare_papers(selected_papers)

                st.metric(
                    "Papers Compared",
                    comparison["paper_count"]
                )

                st.write(
                    "**Keyword coverage across distinct papers**"
                )

                term_coverage = comparison.get(
                    "term_coverage",
                    []
                )

                if term_coverage:

                    comparison_rows = []

                    for item in term_coverage:

                        comparison_rows.append({
                            "Research Keyword": item["term"],
                            "Papers Containing Keyword": (
                                f"{item['paper_count']} / "
                                f"{comparison['paper_count']}"
                            ),
                            "Total Occurrences": (
                                item["total_occurrences"]
                            )
                        })

                    st.table(comparison_rows)

                    st.caption(
                        "Papers Containing Keyword counts distinct "
                        "selected papers in which the keyword appears."
                    )

                else:

                    st.info(
                        "No keywords were shared by at least two "
                        "selected papers."
                    )

                with st.expander(
                    "View total keyword frequency"
                ):

                    for term, count in comparison["common_terms"]:

                        st.write(
                            f"- {term}: {count} occurrences"
                        )

                st.caption(
                    "Keyword overlap indicates textual similarity only. "
                    "It does not establish semantic similarity, agreement "
                    "between findings or a verified research relationship."
                )

            else:

                st.info(
                    "Select at least two papers to compare them."
                )

            # ====================================================
            # FEATURE 6: CANDIDATE RESEARCH DIRECTIONS
            # ====================================================

            st.divider()

            st.subheader(
                "💡 Candidate Research Directions"
            )

            gaps = suggest_research_gaps(selected_papers)

            if gaps:

                for index, gap in enumerate(
                    gaps,
                    start=1
                ):

                    with st.expander(
                        f"{index}. {gap['type']}"
                    ):

                        st.write(
                            "**Paper:**",
                            gap["paper"]
                        )

                        st.write(
                            "**Evidence:**",
                            gap["evidence"]
                        )

                        if gap["source"]:

                            st.markdown(
                                f"[Open source paper]({gap['source']})"
                            )

                st.caption(
                    "These are candidate research directions derived "
                    "from detected abstract statements. They are not "
                    "proof that a research gap is novel."
                )

            else:

                st.info(
                    "No explicit limitations or future-work statements "
                    "were detected in the selected abstracts."
                )


# ============================================================
# TAB 3: RESEARCH LIBRARY
# ============================================================

with library_tab:

    st.header("📚 My Research Library")

    saved_papers = get_all_papers()

    st.metric(
        "Total Saved Research Papers",
        len(saved_papers)
    )

    if not saved_papers:

        st.info(
            "Your research library is empty."
        )

    else:

        for index, paper in enumerate(
            saved_papers,
            start=1
        ):

            with st.expander(
                f"{index}. {paper['title']}"
            ):

                validation = validate_paper(paper)

                if not validation["valid"]:

                    st.warning(
                        "This saved paper failed safety validation. "
                        "Verify its source before using it."
                    )

                if validation["warnings"]:

                    st.warning(
                        "Potential suspicious text detected in this paper."
                    )

                st.write(
                    "**Authors:**",
                    ", ".join(paper["authors"])
                )

                st.write(
                    "**Published:**",
                    paper["published"]
                )

                st.write(
                    "**Abstract:**",
                    paper["abstract"]
                )

                if paper["url"]:

                    st.markdown(
                        f"[Read Original Paper]({paper['url']})"
                    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "CircuitSage X | AgentWare 72-Hour Hackathon 2026"
)
