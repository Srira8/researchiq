ResearchIQ 🔬
A multi-agent research pipeline that searches, summarizes, evaluates, and audits information on any topic — powered by LangGraph, Claude, and Tavily.
What it does
Enter up to 5 topics and ResearchIQ spins up 4 specialized AI agents in sequence:

Searcher — fetches the top 5 live web results via Tavily
Summarizer — generates a structured 3–5 paragraph summary using Claude
Evaluator — scores the summary on completeness (0–10), confidence (0–10), and hallucination risk (Low/Medium/High)
Auditor — verifies claims, rates source authenticity, and assigns a trust score (0–100)

All topics run in parallel. Results are displayed in a Streamlit dashboard with a comparison table, bar chart, hallucination risk pie chart, and per-topic detail tabs.
Tech Stack

LangGraph — agent orchestration
Anthropic Claude — summarization and evaluation
Tavily — real-time web search
Streamlit — dashboard UI

Project Structure
researchiq/
├── searcher_agent.py — Agent 1: web search
├── summarizer_agent.py — Agent 2: summarization
├── evaluator_agent.py — Agent 3: scoring and evaluation
├── auditor_agent.py — Agent 4: claim verification and trust scoring
├── graph.py — LangGraph pipeline
└── app.py — Streamlit dashboard
Getting Started

Clone the repo

git clone https://github.com/Srira8/researchiq.git
cd researchiq

Install dependencies

pip install langgraph anthropic tavily-python streamlit python-dotenv

Create a .env file

ANTHROPIC_API_KEY=your_anthropic_key_here
TAVILY_API_KEY=your_tavily_key_here

Run the app

streamlit run app.py
Author
Sriram Krishna — LinkedIn | GitHub