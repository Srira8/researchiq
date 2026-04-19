from langgraph.graph import StateGraph, END
from typing import TypedDict
from searcher_agent import searcher
from summarizer_agent import summarizer
from evaluator_agent import evaluator
from auditor_agent import auditor


class ResearchState(TypedDict):
    topic: str
    raw_research: str
    summary: str
    evaluation: dict
    audit: dict


def build_graph():
    g = StateGraph(ResearchState)
    g.add_node("searcher", searcher)
    g.add_node("summarizer", summarizer)
    g.add_node("evaluator", evaluator)
    g.add_node("auditor", auditor)
    g.set_entry_point("searcher")
    g.add_edge("searcher", "summarizer")
    g.add_edge("summarizer", "evaluator")
    g.add_edge("evaluator", "auditor")
    g.add_edge("auditor", END)
    return g.compile()


def run_research(topic: str) -> dict:
    graph = build_graph()
    return graph.invoke({"topic": topic, "raw_research": "", "summary": "", "evaluation": {}, "audit": {}})
