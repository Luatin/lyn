from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx

from app.shared.core.config import settings


FIRST_URL_PATTERNS = (
    re.compile(r'"firstUrl"\s*:\s*"([^"]+)"'),
    re.compile(r"firstUrl\\?\":\\?\"([^\"]+)"),
)


@dataclass(slots=True)
class ReverseImageProviderResult:
    provider: str
    status: str
    matches: list[dict[str, Any]]
    warnings: list[str]
    raw: dict[str, Any]


def _domain(url: str | None) -> str | None:
    if not url:
        return None
    parsed = urlparse(url)
    return parsed.netloc.lower() or None


def _replace_escaped(value: str) -> str:
    return value.replace("\\/", "/").replace("\\u0026", "&")


def _extract_first_url(html: str, base_url: str) -> str | None:
    for pattern in FIRST_URL_PATTERNS:
        match = pattern.search(html)
        if match:
            raw = _replace_escaped(match.group(1))
            return urljoin(base_url, raw)
    return None


def _normalize_baidu_list(payload: dict[str, Any]) -> list[dict[str, Any]]:
    data = payload.get("data")
    if not isinstance(data, dict):
        return []

    items = data.get("list")
    if not isinstance(items, list):
        return []

    normalized: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        source_url = (
            item.get("fromUrl")
            or item.get("from_url")
            or item.get("pageUrl")
            or item.get("url")
        )
        image_url = (
            item.get("imageUrl")
            or item.get("objUrl")
            or item.get("detail_url")
            or item.get("origin")
        )
        thumb_url = item.get("thumbUrl") or item.get("thumbnailUrl") or item.get("thumb_url")
        title = item.get("title") or item.get("brief") or item.get("fromTitle") or ""
        normalized.append(
            {
                "thumbnail_url": thumb_url,
                "image_url": image_url,
                "source_url": source_url,
                "title": title,
                "domain": _domain(str(source_url) if source_url else None),
                "provider": "baidu",
                "match_type": "unknown",
                "raw": item,
            }
        )
    return normalized


def _request_headers() -> dict[str, str]:
    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/135.0.0.0 Safari/537.36"
        ),
        "Referer": "https://graph.baidu.com/pcpage/index?tpl_from=pc",
        "Origin": "https://graph.baidu.com",
    }


def search_baidu_reverse_image(image_bytes: bytes, filename: str = "upload.png") -> ReverseImageProviderResult:
    warnings: list[str] = []
    raw: dict[str, Any] = {}

    with httpx.Client(
        timeout=settings.reverse_image_timeout_seconds,
        follow_redirects=True,
        headers=_request_headers(),
    ) as client:
        upload_url = "https://graph.baidu.com/upload"
        response = client.post(upload_url, files={"image": (filename, image_bytes, "image/png")})
        response.raise_for_status()
        upload_json = response.json()
        raw["upload"] = upload_json

        if upload_json.get("msg") != "Success":
            return ReverseImageProviderResult(
                provider="baidu",
                status="failed",
                matches=[],
                warnings=["Baidu upload succeeded at HTTP level but did not return Success."],
                raw=raw,
            )

        result_page_url = str(upload_json.get("data", {}).get("url") or "").strip()
        if not result_page_url:
            return ReverseImageProviderResult(
                provider="baidu",
                status="failed",
                matches=[],
                warnings=["Baidu upload did not include a result page URL."],
                raw=raw,
            )

        page_response = client.get(result_page_url)
        page_response.raise_for_status()
        html = page_response.text
        raw["result_page_url"] = result_page_url

        first_url = _extract_first_url(html, result_page_url)
        if not first_url:
            return ReverseImageProviderResult(
                provider="baidu",
                status="partial",
                matches=[],
                warnings=["Unable to extract firstUrl from the Baidu result page."],
                raw=raw,
            )

        raw["first_url"] = first_url
        data_response = client.get(first_url)
        data_response.raise_for_status()

        try:
            data_json = data_response.json()
        except json.JSONDecodeError:
            return ReverseImageProviderResult(
                provider="baidu",
                status="partial",
                matches=[],
                warnings=["Baidu firstUrl did not return JSON."],
                raw={**raw, "first_url_response_text": data_response.text[:1000]},
            )

        raw["first_payload"] = data_json
        matches = _normalize_baidu_list(data_json)
        if not matches:
            warnings.append("Baidu provider returned no structured matches.")

        return ReverseImageProviderResult(
            provider="baidu",
            status="completed" if matches else "partial",
            matches=matches,
            warnings=warnings,
            raw=raw,
        )
