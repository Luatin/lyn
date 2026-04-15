from __future__ import annotations

from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from app.domain.agent.skills.impersonation_checker import run_impersonation_checker
from app.domain.agent.skills.ocr_phishing import run_ocr_phishing
from app.domain.agent.skills.pii_guard import run_pii_guard
from app.domain.agent.skills.qr_inspector import run_qr_inspector
from app.domain.agent.skills.report_summarizer import run_report_summarizer
from app.domain.agent.state import AgentState
from app.domain.agent.supervisor import run_supervisor


def _has_skill(state: AgentState, name: str) -> bool:
    return name in (state.get("selected_skills") or [])


def _route_after_supervisor(state: AgentState) -> str:
    if _has_skill(state, "qr_inspector"):
        return "qr_inspector"
    if _has_skill(state, "ocr_phishing"):
        return "ocr_phishing"
    if _has_skill(state, "pii_guard"):
        return "pii_guard"
    return "report_summarizer"


def _route_after_qr(state: AgentState) -> str:
    if _has_skill(state, "ocr_phishing"):
        return "ocr_phishing"
    if _has_skill(state, "pii_guard"):
        return "pii_guard"
    return "report_summarizer"


def _route_after_ocr(state: AgentState) -> str:
    if _has_skill(state, "pii_guard"):
        return "pii_guard"
    if _has_skill(state, "impersonation_checker"):
        return "impersonation_checker"
    return "report_summarizer"


def _route_after_pii(state: AgentState) -> str:
    if _has_skill(state, "impersonation_checker"):
        return "impersonation_checker"
    return "report_summarizer"


@lru_cache(maxsize=1)
def get_detection_graph():
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", run_supervisor)
    graph.add_node("qr_inspector", run_qr_inspector)
    graph.add_node("ocr_phishing", run_ocr_phishing)
    graph.add_node("pii_guard", run_pii_guard)
    graph.add_node("impersonation_checker", run_impersonation_checker)
    graph.add_node("report_summarizer", run_report_summarizer)

    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        _route_after_supervisor,
        {
            "qr_inspector": "qr_inspector",
            "ocr_phishing": "ocr_phishing",
            "pii_guard": "pii_guard",
            "report_summarizer": "report_summarizer",
        },
    )
    graph.add_conditional_edges(
        "qr_inspector",
        _route_after_qr,
        {
            "ocr_phishing": "ocr_phishing",
            "pii_guard": "pii_guard",
            "report_summarizer": "report_summarizer",
        },
    )
    graph.add_conditional_edges(
        "ocr_phishing",
        _route_after_ocr,
        {
            "pii_guard": "pii_guard",
            "impersonation_checker": "impersonation_checker",
            "report_summarizer": "report_summarizer",
        },
    )
    graph.add_conditional_edges(
        "pii_guard",
        _route_after_pii,
        {
            "impersonation_checker": "impersonation_checker",
            "report_summarizer": "report_summarizer",
        },
    )
    graph.add_edge("impersonation_checker", "report_summarizer")
    graph.add_edge("report_summarizer", END)

    return graph.compile()
