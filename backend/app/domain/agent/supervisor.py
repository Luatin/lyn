from __future__ import annotations

from app.domain.agent.state import AgentState


def run_supervisor(state: AgentState) -> AgentState:
    selected: list[str] = []
    notes: list[str] = []
    unsupported: list[str] = []

    has_image = bool(state.get("image_paths"))
    has_text = bool((state.get("text_content") or "").strip())
    has_audio = bool(state.get("audio_paths"))
    has_video = bool(state.get("video_paths"))

    if has_image:
        selected.extend(["qr_inspector", "ocr_phishing", "pii_guard", "impersonation_checker"])
        notes.append("Detected image evidence; enabling QR, OCR, PII, and reverse-image checks.")

    if has_text or has_image:
        selected.append("text_rag_skill")
        if has_text:
            notes.append("Direct text is present; text RAG will run as the main semantic branch.")
        else:
            notes.append("No direct text was found; text RAG will only run if OCR extracts reusable text.")

    if has_text and not has_image:
        notes.append("This submission is text-first, so only the semantic text branch is active.")
    elif not has_text and not has_image:
        notes.append("No image or text content was provided for the current agent flow.")

    if has_audio:
        unsupported.append("audio")
        notes.append("Audio evidence was uploaded but audio scam analysis is not implemented yet.")

    if has_video:
        unsupported.append("video")
        notes.append("Video evidence was uploaded but video frame analysis is not implemented yet.")

    return {
        "selected_skills": selected,
        "routing_notes": notes,
        "unsupported_modalities": unsupported,
    }
