from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    db_session: Any
    submission_id: str
    text_content: str | None
    image_paths: list[str]
    audio_paths: list[str]
    video_paths: list[str]
    text_rag_input: str | None
    unsupported_modalities: list[str]
    selected_skills: list[str]
    routing_notes: list[str]
    qr_result: dict[str, Any]
    ocr_result: dict[str, Any]
    pii_result: dict[str, Any]
    impersonation_result: dict[str, Any]
    text_rag_result: dict[str, Any]
    summary_result: dict[str, Any]
