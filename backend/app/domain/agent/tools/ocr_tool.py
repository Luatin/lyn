from __future__ import annotations

from pathlib import Path
from typing import Any

from app.shared.core.config import settings


def extract_texts(*, image_paths: list[str], fallback_text: str | None) -> dict[str, Any]:
    provider = settings.ocr_provider.strip().lower()
    observations: list[dict[str, Any]] = []
    aggregated: list[str] = []

    if fallback_text and fallback_text.strip():
        aggregated.append(fallback_text.strip())
        observations.append(
            {
                "source": "text_content",
                "text": fallback_text.strip(),
                "provider": "submission",
            }
        )

    if provider != "stub":
        observations.append(
            {
                "source": "ocr",
                "text": "",
                "provider": provider,
                "warning": "OCR provider is configured in settings but not implemented in this first version.",
            }
        )
        return {
            "provider": provider,
            "aggregated_text": "\n".join(aggregated).strip(),
            "observations": observations,
            "warnings": ["OCR provider integration is pending."],
        }

    for path in image_paths:
        filename_hint = Path(path).stem.replace("_", " ").replace("-", " ").strip()
        observations.append(
            {
                "source": path,
                "text": filename_hint,
                "provider": "stub",
                "warning": "Stub OCR only uses the filename as a text hint.",
            }
        )
        if filename_hint:
            aggregated.append(filename_hint)

    return {
        "provider": "stub",
        "aggregated_text": "\n".join(part for part in aggregated if part).strip(),
        "observations": observations,
        "warnings": ["Stub OCR is active; replace it with a real OCR provider later."],
    }
