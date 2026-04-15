from __future__ import annotations

from typing import Any

from app.domain.agent.state import AgentState


def _risk_level_from_score(score: float) -> str:
    if score >= 0.75:
        return "high"
    if score >= 0.4:
        return "medium"
    if score > 0:
        return "low"
    return "info"


def _pick_fraud_type(labels: list[str]) -> str | None:
    if any(label.startswith("impersonation_") for label in labels):
        return "impersonation_or_stolen_image"
    if any(label.startswith("qr_") for label in labels):
        return "suspicious_qr"
    if any(label.startswith("copy_") for label in labels):
        return "phishing_image"
    if any(label.startswith("pii_") for label in labels):
        return "sensitive_information_exposure"
    return None


def _skill_payloads(state: AgentState) -> list[dict[str, Any]]:
    payloads: list[dict[str, Any]] = []
    for key in ("qr_result", "ocr_result", "pii_result", "impersonation_result"):
        item = state.get(key)
        if isinstance(item, dict) and item:
            payloads.append(item)
    return payloads


def run_report_summarizer(state: AgentState) -> dict[str, object]:
    skills = _skill_payloads(state)
    evidence: list[dict[str, Any]] = []
    recommendations: list[str] = []
    labels: list[str] = []
    max_score = 0.0

    for skill in skills:
        max_score = max(max_score, float(skill.get("risk_score") or 0.0))
        for label in skill.get("labels", []) or []:
            if label not in labels:
                labels.append(label)
        for item in skill.get("evidence", []) or []:
            evidence.append(item)
        for recommendation in skill.get("recommendations", []) or []:
            if recommendation not in recommendations:
                recommendations.append(recommendation)

    unsupported = state.get("unsupported_modalities", [])
    if unsupported:
        recommendations.append(
            "Audio/video evidence was stored successfully, but those modalities still need dedicated analysis skills."
        )

    risk_level = _risk_level_from_score(max_score)
    fraud_type = _pick_fraud_type(labels)

    if evidence:
        summary = f"Detected {len(evidence)} evidence item(s) across {len(skills)} skill checks."
    else:
        summary = "No high-confidence risk signal was detected by the current first-version skills."
        if unsupported:
            summary += " Some uploaded modalities are not analyzed yet."

    return {
        "summary_result": {
            "status": "completed",
            "summary": summary,
            "risk_level": risk_level,
            "fraud_type": fraud_type,
            "risk_score": round(max_score, 3),
            "risk_labels": labels,
            "skills_triggered": skills,
            "evidence": evidence,
            "recommendations": recommendations,
        }
    }
