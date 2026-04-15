from __future__ import annotations

from pathlib import Path
from typing import Any


def inspect_image(path: str) -> dict[str, Any]:
    info: dict[str, Any] = {
        "path": path,
        "exists": False,
        "width": None,
        "height": None,
    }
    file_path = Path(path)
    if not file_path.exists():
        return info

    info["exists"] = True
    try:
        from PIL import Image

        with Image.open(file_path) as image:
            info["width"], info["height"] = image.size
            info["format"] = image.format
    except Exception as exc:  # noqa: BLE001
        info["error"] = str(exc)
    return info
