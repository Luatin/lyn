from __future__ import annotations

from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.domain.agent.graph import get_detection_graph
from app.domain.detection.entity import DetectionSubmission
from app.shared.core.config import settings
from app.shared.storage.upload_paths import resolved_upload_root


def _absolute_upload_path(relative_path: str) -> str:
    root = resolved_upload_root(settings.upload_root)
    return str((root / Path(relative_path)).resolve())


def _serialize_detail(state: dict[str, Any]) -> dict[str, Any]:
    return {
        "selected_skills": state.get("selected_skills", []),
        "routing_notes": state.get("routing_notes", []),
        "unsupported_modalities": state.get("unsupported_modalities", []),
        "text_rag_input": state.get("text_rag_input"),
        "qr_result": state.get("qr_result"),
        "ocr_result": state.get("ocr_result"),
        "pii_result": state.get("pii_result"),
        "impersonation_result": state.get("impersonation_result"),
        "text_rag_result": state.get("text_rag_result"),
    }


def analyze_submission(*, db: Session, submission: DetectionSubmission) -> dict[str, Any]:
    graph = get_detection_graph()
    initial_state = {
        "db_session": db,
        "submission_id": str(submission.id),
        "text_content": submission.text_content,
        "image_paths": [_absolute_upload_path(path) for path in submission.image_paths],
        "audio_paths": list(submission.audio_paths),
        "video_paths": list(submission.video_paths),
    }
    final_state = graph.invoke(initial_state)
    summary = dict(final_state.get("summary_result") or {})
    summary.setdefault("status", "completed")
    result_detail = summary.get("result_detail")
    if not isinstance(result_detail, dict):
        result_detail = {}
    result_detail.update(_serialize_detail(final_state))
    summary["result_detail"] = result_detail
    return summary
