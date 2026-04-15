from __future__ import annotations

from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from app.domain.agent.skills.final_judge import run_final_judge
from app.domain.agent.skills.impersonation_checker import run_impersonation_checker
from app.domain.agent.skills.ocr_phishing import run_ocr_phishing
from app.domain.agent.skills.pii_guard import run_pii_guard
from app.domain.agent.skills.qr_inspector import run_qr_inspector
from app.domain.agent.skills.text_rag_skill import run_text_rag_skill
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
    if _has_skill(state, "text_rag_skill"):
        return "text_rag_skill"
    return "final_judge"


def _route_after_qr(state: AgentState) -> str:
    if _has_skill(state, "ocr_phishing"):
        return "ocr_phishing"
    if _has_skill(state, "pii_guard"):
        return "pii_guard"
    if _has_skill(state, "text_rag_skill"):
        return "text_rag_skill"
    return "final_judge"


def _route_after_ocr(state: AgentState) -> str:
    if _has_skill(state, "pii_guard"):
        return "pii_guard"
    if _has_skill(state, "impersonation_checker"):
        return "impersonation_checker"
    if _has_skill(state, "text_rag_skill"):
        return "text_rag_skill"
    return "final_judge"


def _route_after_pii(state: AgentState) -> str:
    if _has_skill(state, "impersonation_checker"):
        return "impersonation_checker"
    if _has_skill(state, "text_rag_skill"):
        return "text_rag_skill"
    return "final_judge"


def _route_after_impersonation(state: AgentState) -> str:
    if _has_skill(state, "text_rag_skill"):
        return "text_rag_skill"
    return "final_judge"


@lru_cache(maxsize=1)
def get_detection_graph():
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", run_supervisor)
    graph.add_node("qr_inspector", run_qr_inspector)
    graph.add_node("ocr_phishing", run_ocr_phishing)
    graph.add_node("pii_guard", run_pii_guard)
    graph.add_node("impersonation_checker", run_impersonation_checker)
    graph.add_node("text_rag_skill", run_text_rag_skill)
    graph.add_node("final_judge", run_final_judge)

    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        _route_after_supervisor,
        {
            "qr_inspector": "qr_inspector",
            "ocr_phishing": "ocr_phishing",
            "pii_guard": "pii_guard",
            "text_rag_skill": "text_rag_skill",
            "final_judge": "final_judge",
        },
    )
    graph.add_conditional_edges(
        "qr_inspector",
        _route_after_qr,
        {
            "ocr_phishing": "ocr_phishing",
            "pii_guard": "pii_guard",
            "text_rag_skill": "text_rag_skill",
            "final_judge": "final_judge",
        },
    )
    graph.add_conditional_edges(
        "ocr_phishing",
        _route_after_ocr,
        {
            "pii_guard": "pii_guard",
            "impersonation_checker": "impersonation_checker",
            "text_rag_skill": "text_rag_skill",
            "final_judge": "final_judge",
        },
    )
    graph.add_conditional_edges(
        "pii_guard",
        _route_after_pii,
        {
            "impersonation_checker": "impersonation_checker",
            "text_rag_skill": "text_rag_skill",
            "final_judge": "final_judge",
        },
    )
    graph.add_conditional_edges(
        "impersonation_checker",
        _route_after_impersonation,
        {
            "text_rag_skill": "text_rag_skill",
            "final_judge": "final_judge",
        },
    )
    graph.add_edge("text_rag_skill", "final_judge")
    graph.add_edge("final_judge", END)

    return graph.compile()
