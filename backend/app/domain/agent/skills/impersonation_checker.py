from __future__ import annotations

from collections import Counter

from app.domain.agent.state import AgentState
from app.domain.agent.tools.reverse_image_search_tool import reverse_image_search
from app.domain.agent.types import EvidenceItem, SkillResult


HIGH_RISK_DOMAINS = (
    "xiaohongshu.com",
    "weibo.com",
    "instagram.com",
    "facebook.com",
    "x.com",
    "twitter.com",
    "pinterest.com",
    "pixiv.net",
    "zhihu.com",
)

IMAGE_FARM_DOMAINS = (
    "baidu.com",
    "bilibili.com",
    "qq.com",
    "toutiao.com",
)


def _score_domains(domains: list[str]) -> tuple[float, list[str]]:
    score = 0.0
    labels: list[str] = []
    if not domains:
        return score, labels

    unique_domains = set(domains)
    if len(unique_domains) >= 3:
        score += 0.3
        labels.append("impersonation_multi_site_match")
    elif len(unique_domains) >= 1:
        score += 0.15
        labels.append("impersonation_public_match")

    if any(any(marker in domain for marker in HIGH_RISK_DOMAINS) for domain in unique_domains):
        score += 0.2
        labels.append("impersonation_social_media_source")

    if any(any(marker in domain for marker in IMAGE_FARM_DOMAINS) for domain in unique_domains):
        score += 0.1
        labels.append("impersonation_public_content_site")

    return min(score, 0.9), labels


def run_impersonation_checker(state: AgentState) -> dict[str, object]:
    payload = reverse_image_search(state.get("image_paths", []))
    matches = payload.get("matches", [])

    result = SkillResult(
        name="impersonation_checker",
        summary="No public reverse-image match was found by the configured provider.",
        raw=payload,
    )

    if not matches:
        warnings = payload.get("warnings", [])
        if warnings:
            result.summary = "Reverse-image lookup returned no matches or only partial data."
        return {"impersonation_result": result.to_dict()}

    domains = [str(item.get("domain")) for item in matches if item.get("domain")]
    score, labels = _score_domains(domains)
    result.triggered = True
    result.risk_score = round(score, 3)
    result.labels = labels

    domain_counter = Counter(domains)
    top_domains = ", ".join(f"{domain} x{count}" for domain, count in domain_counter.most_common(3))
    result.summary = (
        "Public reverse-image matches were found, which may indicate that the image has been reused online."
    )
    if top_domains:
        result.summary += f" Top sources: {top_domains}."

    result.recommendations.append(
        "Treat profile photos or identity images with public web matches as potentially reused or stolen."
    )
    result.recommendations.append(
        "Ask the other party for a fresh, context-specific photo instead of trusting a reused image."
    )

    for item in matches[:6]:
        detail_parts = []
        if item.get("title"):
            detail_parts.append(str(item["title"]))
        if item.get("source_url"):
            detail_parts.append(str(item["source_url"]))
        result.evidence.append(
            EvidenceItem(
                skill="impersonation_checker",
                title="Reverse-image match found",
                detail=" | ".join(detail_parts) or "A public web match was detected.",
                severity="warning",
                source_path=str(item.get("source_path") or ""),
                extra={
                    "domain": item.get("domain"),
                    "provider": item.get("provider"),
                    "thumbnail_url": item.get("thumbnail_url"),
                    "image_url": item.get("image_url"),
                    "source_url": item.get("source_url"),
                },
            )
        )

    return {"impersonation_result": result.to_dict()}
