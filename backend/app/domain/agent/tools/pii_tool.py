from __future__ import annotations

import re
from typing import Any


PHONE_RE = re.compile(r"(?<!\d)(1[3-9]\d{9})(?!\d)")
ID_RE = re.compile(r"(?<!\d)(\d{17}[\dXx])(?!\d)")
BANK_RE = re.compile(r"(?<!\d)(\d{12,19})(?!\d)")
CODE_RE = re.compile(r"(?:验证码|校验码|动态码|短信码)[^\d]{0,6}(\d{4,8})")


def detect_sensitive_items(text: str) -> dict[str, Any]:
    hits: list[dict[str, Any]] = []
    if not text.strip():
        return {"hits": hits}

    for match in PHONE_RE.finditer(text):
        hits.append({"type": "phone_number", "value": match.group(1)})
    for match in ID_RE.finditer(text):
        hits.append({"type": "id_number", "value": match.group(1)})
    for match in BANK_RE.finditer(text):
        hits.append({"type": "bank_card", "value": match.group(1)})
    for match in CODE_RE.finditer(text):
        hits.append({"type": "verification_code", "value": match.group(1)})

    return {"hits": hits}
