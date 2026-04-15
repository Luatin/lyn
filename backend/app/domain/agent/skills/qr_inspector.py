from __future__ import annotations

from urllib.parse import urlparse

from app.domain.agent.state import AgentState
from app.domain.agent.tools.qr_tool import decode_qr_codes
from app.domain.agent.types import EvidenceItem, SkillResult


SUSPICIOUS_TERMS = ("login", "verify", "payment", "refund", "transfer", "wallet")


def run_qr_inspector(state: AgentState) -> dict[str, object]:
    image_paths = state.get("image_paths", [])
    scan = decode_qr_codes(image_paths)
    matches = scan.get("matches", [])
    warnings = scan.get("warnings", [])

    result = SkillResult(name="qr_inspector", summary="No QR code was detected.")
    if not matches:
        if warnings:
            result.raw["warnings"] = warnings
        return {"qr_result": result.to_dict()}

    result.triggered = True
    result.summary = "Decoded one or more QR codes from the submitted image set."
    max_score = 0.3

    for item in matches:
        payload = str(item.get("payload", "")).strip()
        evidence_detail = payload
        risk_score = 0.2
        labels: list[str] = ["qr_code_detected"]

        parsed = urlparse(payload) if payload.startswith(("http://", "https://")) else None
        if parsed and parsed.netloc:
            risk_score += 0.2
            labels.append("qr_contains_link")
            host = parsed.netloc.lower()
            if any(term in payload.lower() for term in SUSPICIOUS_TERMS):
                risk_score += 0.2
                labels.append("qr_link_has_sensitive_action")
            if host.replace(".", "").isdigit():
                risk_score += 0.2
                labels.append("qr_points_to_ip_host")
        elif payload.lower().startswith(("wxp://", "alipays://")):
            risk_score += 0.2
            labels.append("qr_payment_scheme")

        max_score = max(max_score, min(risk_score, 1.0))
        for label in labels:
            if label not in result.labels:
                result.labels.append(label)
        result.evidence.append(
            EvidenceItem(
                skill="qr_inspector",
                title="QR payload detected",
                detail=evidence_detail,
                severity="warning" if risk_score >= 0.5 else "info",
                source_path=str(item.get("source_path") or ""),
            )
        )

    result.risk_score = round(max_score, 3)
    if result.risk_score >= 0.5:
        result.recommendations.append("Do not scan or open QR payloads until the destination is verified.")
    if warnings:
        result.raw["warnings"] = warnings

    return {"qr_result": result.to_dict()}
