from __future__ import annotations

from typing import Any


def decode_qr_codes(image_paths: list[str]) -> dict[str, Any]:
    matches: list[dict[str, Any]] = []
    warnings: list[str] = []

    try:
        import cv2
    except Exception as exc:  # noqa: BLE001
        return {"matches": matches, "warnings": [f"OpenCV is unavailable: {exc}"]}

    detector = cv2.QRCodeDetector()
    for path in image_paths:
        image = cv2.imread(path)
        if image is None:
            warnings.append(f"Unable to read image: {path}")
            continue

        decoded, points, _straight = detector.detectAndDecode(image)
        if decoded:
            matches.append(
                {
                    "source_path": path,
                    "payload": decoded,
                    "has_points": points is not None,
                }
            )

    return {"matches": matches, "warnings": warnings}
