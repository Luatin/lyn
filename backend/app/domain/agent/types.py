from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class EvidenceItem:
    skill: str
    title: str
    detail: str
    severity: str = "info"
    source_path: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SkillResult:
    name: str
    status: str = "completed"
    triggered: bool = False
    risk_score: float = 0.0
    summary: str = ""
    labels: list[str] = field(default_factory=list)
    evidence: list[EvidenceItem] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["evidence"] = [item.to_dict() for item in self.evidence]
        return payload
