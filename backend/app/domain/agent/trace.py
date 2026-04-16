from __future__ import annotations

from typing import Any


ACTION_LABELS: dict[str, str] = {
    "planner": "Planner",
    "qr_inspector": "QR Inspector",
    "ocr_phishing": "OCR Phishing",
    "official_document_checker": "Official Document Checker",
    "pii_guard": "PII Guard",
    "impersonation_checker": "Impersonation Checker",
    "text_rag_skill": "Text RAG",
    "image_similarity_verifier": "Image Similarity Verifier",
    "document_review": "Document Review",
    "conflict_resolver": "Conflict Resolver",
    "final_judge": "Final Judge",
}


def action_label(action_name: str) -> str:
    return ACTION_LABELS.get(action_name, action_name)


def build_trace_step_id(sequence: int, action_name: str) -> str:
    safe_sequence = max(1, int(sequence))
    return f"step_{safe_sequence}:{action_name}"


def build_execution_trace_item(
    *,
    sequence: int,
    action_name: str,
    iteration: int | None = None,
    status: str = "completed",
) -> dict[str, Any]:
    safe_sequence = max(1, int(sequence))
    return {
        "id": build_trace_step_id(safe_sequence, action_name),
        "action": action_name,
        "key": action_name,
        "label": action_label(action_name),
        "status": status,
        "iteration": int(iteration or safe_sequence),
    }


def build_planner_trace_item() -> dict[str, Any]:
    return {
        "id": "planner:bootstrap",
        "action": "planner",
        "key": "planner",
        "label": action_label("planner"),
        "status": "completed",
        "iteration": 0,
    }
