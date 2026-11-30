# 🔬 CircuitSage X
### From Research Evidence to New Discoveries

CircuitSage X is an academic research discovery and intelligence platform that helps users discover research papers, extract evidence, compare studies, and identify candidate research directions.

It uses arXiv as its research-paper source and provides a structured workflow for exploring academic literature.

## 🚀 Key Features

- **Research Paper Discovery:** Search academic papers using research topics through the arXiv API.
- **Paper Validation:** Validate paper records and source URLs before analysis.
- **Evidence-Based Analysis:** Extract potential research problem, methodology, findings, limitations, and future-work statements from abstracts.
- **Cross-Paper Comparison:** Compare selected papers using shared terms and paper coverage.
- **Research Knowledge Graph:** Visualize paper and topic connections using extracted keywords.
- **Research Gap Radar:** Explore evidence categories across selected papers.
- **Research Mission Workflow:** Orchestrate paper discovery, validation, analysis, comparison, and report generation.
- **Research Library:** Save and retrieve papers using SQLite.
- **Safety Monitoring:** Detect suspicious prompt-injection patterns and record audit events.
- **Downloadable Reports:** Generate research summaries for further review.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Streamlit | Interactive web interface |
| arXiv API | Research-paper discovery |
| SQLite | Research-paper storage |
| Plotly | Interactive visualizations |
| NetworkX | Knowledge graph construction |
| Pytest | Automated testing |

## 📁 Project Structure

```text
circuitsage-x/
│
├── app.py
├── requirements.txt
├── README.md
├── AGENT.md
├── SAFETY.md
├── .env.example
├── .gitignore
│
├── src/
│   ├── analysis_engine.py
│   ├── database.py
│   ├── research_agent.py
│   ├── safety_monitor.py
│   └── visualization.py
│
├── tests/
│   ├── test_agent.py
│   └── evidence/
│       └── SAFETY_TEST_RESULTS.md
│
├── data/
└── traces/
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/csreedharani90-boop/circuitsage-x.git
cd circuitsage-x
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 🧪 Run Automated Tests

```bash
python -m pytest -q
```

The current project test suite contains 15 automated tests covering paper validation, source checks, prompt-injection detection, audit logging, analysis, comparison, research-gap suggestions, and database operations.

## 🔐 Safety and Reliability

CircuitSage X includes safety-oriented checks:

- Validation of research-paper records.
- Trusted-host checks for paper source URLs.
- Detection of selected prompt-injection patterns.
- Audit-event logging.
- Evidence-linked research analysis.

See [SAFETY.md](SAFETY.md) for further

## ?? Live Demo

[Click here to open CircuitSage X](https://circuitsage-x-bjd8j2wzyvrd6vcffcjybi.streamlit.app/)

