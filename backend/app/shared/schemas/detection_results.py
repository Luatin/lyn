from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EvidenceItemResponse(BaseModel):
    skill: str
    title: str
    detail: str
    severity: str = "info"
    source_path: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)


class SkillHitResponse(BaseModel):
    name: str
    status: str
    triggered: bool
    risk_score: float = 0.0
    summary: str = ""
    labels: list[str] = Field(default_factory=list)


class DetectionResultResponse(BaseModel):
    id: uuid.UUID
    submission_id: uuid.UUID
    status: str
    risk_level: str | None = None
    fraud_type: str | None = None
    summary: str | None = None
    risk_score: float | None = None
    risk_labels: list[str] = Field(default_factory=list)
    skills_triggered: list[SkillHitResponse] = Field(default_factory=list)
    evidence: list[EvidenceItemResponse] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    result_detail: dict[str, Any] | list[Any] | None = None
    created_at: datetime


class DetectionHistoryItemResponse(BaseModel):
    id: uuid.UUID
    submission_id: uuid.UUID
    created_at: datetime
    status: str
    risk_level: str | None = None
    fraud_type: str | None = None
    summary: str | None = None
