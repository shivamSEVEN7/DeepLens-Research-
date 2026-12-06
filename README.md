# DeepLens — AI Research Studio

[![Python](https://img.shields.io/badge/Python-3.14+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68+-red.svg)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.2+-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-4285F4.svg)](https://deepmind.google/technologies/gemini/)

An **autonomous multi-step research agent** that searches the web, extracts primary sources, synthesizes structured reports, and self-critiques for quality — all in a polished Streamlit UI.

---

## Demo

### 1. Landing Page — Clean Dark-Themed Interface
![Landing Page](assets/1.png)

### 2. Live Pipeline Tracker — 4 Stages in Real Time
![Pipeline Tracker](assets/2.png)

### 3. Research Report — Structured Output with Sources
![Research Report](assets/3.png)

### 4. Critic Audit & Raw Sources — Transparency Built In
![Critic & Sources](assets/4.png)

---

## How It Works

DeepLens runs a **4-stage LangGraph pipeline**:

| Stage | Component | Description |
|-------|-----------|-------------|
| **1. Search** | `web_search` (Tavily) | Queries recent web sources (30-day priority, fallback to all-time) |
| **2. Extract** | `scrape_url` (curl_cffi + BeautifulSoup) | Scrapes top-ranked URL, strips boilerplate, returns clean text |
| **3. Synthesize** | `writer_chain` (Gemini 2.5 Flash) | Writes structured report: Intro → Key Findings (≥3) → Conclusion → Sources |
| **4. Verify** | `critic_chain` (Gemini 2.5 Flash, structured output) | Scores 1–10, lists strengths/improvements, verdict; loops back to writer if score < 6 |

```mermaid
graph LR
    A[Search] --> B[Extract]
    B --> C[Synthesize]
    C --> D[Verify]
    D -->|Score < 6 & drafts < MAX| C
    D -->|Pass or max drafts| E[Done]
```

---

## Features

- **Autonomous pipeline** — No manual step-by-step; one query → complete report
- **Self-critique loop** — LLM-as-judge with structured feedback drives revisions
- **Live progress UI** — 4-stage tracker shows real-time status (Waiting → Active → Done)
- **Tabbed results** — Report / Critic Audit / Raw Sources in one view
- **Markdown export** — One-click download of the final report
- **Dark, polished UI** — Custom CSS, responsive layout, no default Streamlit chrome

---

## Quick Start

### Prerequisites
- Python 3.14+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- API keys: **Tavily** + **Google Gemini**

### Installation

```bash
# Clone
git clone https://github.com/yourusername/deeplens.git
cd deeplens

# Install dependencies (uv recommended)
uv sync

# Or with pip
pip install -e .

# Configure environment
cp .env.example .env  # then add your keys
```

### Environment Variables (`.env`)

```env
TAVILY_API_KEY=tvly-xxxxxxxxxxxxx
GOOGLE_API_KEY=xxxxxxxxxxxxxxxxxxxx
```

### Run

```bash
# Streamlit UI (recommended)
streamlit run app.py

# CLI mode
python -m src.deeplens.pipeline
```

---

## Project Structure

```
deeplens/
├── app.py                 # Streamlit UI entry point
├── pyproject.toml         # Project config & dependencies
├── uv.lock                # Locked dependencies
├── .env                   # API keys (gitignored)
├── assets/                # Screenshots for README
│   ├── 1.png              # Landing page
│   ├── 2.png              # Pipeline tracker
│   ├── 3.png              # Research report
│   └── 4.png              # Critic audit & sources
└── src/deeplens/
    ├── __init__.py
    ├── agents.py          # LLM chains (writer + critic)
    ├── pipeline.py        # LangGraph state machine
    └── tools.py           # Web search + scraping tools
```

---

## Configuration

Key settings in `src/deeplens/pipeline.py`:

```python
PASS_SCORE = 6      # Minimum critic score to accept (1-10)
MAX_DRAFTS = 1      # Total drafts allowed (1 = no revision loop)
```

Increase `MAX_DRAFTS` to enable iterative refinement.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Orchestration | LangGraph (StateGraph) |
| LLM | Google Gemini 2.5 Flash |
| Search | Tavily API |
| Scraping | curl_cffi (Chrome impersonation) + BeautifulSoup |
| UI | Streamlit + Custom CSS |
| Packaging | uv / pyproject.toml |

---

## License

MIT License — feel free to use, modify, and distribute.

---

## Contributing

Issues and PRs welcome. For major changes, please open an issue first to discuss.

---

*Built with LangGraph, Gemini, and Tavily.*