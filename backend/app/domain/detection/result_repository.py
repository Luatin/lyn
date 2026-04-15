from __future__ import annotations

import uuid

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.domain.detection.entity import DetectionResult, DetectionSubmission


def get_or_create_result(
    db: Session,
    *,
    submission_id: uuid.UUID,
    status: str = "pending",
) -> DetectionResult:
    stmt = (
        select(DetectionResult)
        .where(DetectionResult.submission_id == submission_id)
        .order_by(desc(DetectionResult.created_at))
        .limit(1)
    )
    result = db.execute(stmt).scalars().first()
    if result is not None:
        return result

    result = DetectionResult(submission_id=submission_id, status=status)
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def save_result(db: Session, result: DetectionResult) -> DetectionResult:
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def get_result_for_submission(
    db: Session,
    *,
    submission_id: uuid.UUID,
    user_id: uuid.UUID,
) -> tuple[DetectionResult, DetectionSubmission] | None:
    stmt = (
        select(DetectionResult, DetectionSubmission)
        .join(DetectionSubmission, DetectionResult.submission_id == DetectionSubmission.id)
        .where(DetectionSubmission.id == submission_id)
        .where(DetectionSubmission.user_id == user_id)
        .order_by(desc(DetectionResult.created_at))
        .limit(1)
    )
    row = db.execute(stmt).first()
    if row is None:
        return None
    return row[0], row[1]


def list_results_for_user(
    db: Session,
    *,
    user_id: uuid.UUID,
    limit: int,
) -> list[tuple[DetectionResult, DetectionSubmission]]:
    stmt = (
        select(DetectionResult, DetectionSubmission)
        .join(DetectionSubmission, DetectionResult.submission_id == DetectionSubmission.id)
        .where(DetectionSubmission.user_id == user_id)
        .order_by(desc(DetectionResult.created_at))
        .limit(limit)
    )
    return [(row[0], row[1]) for row in db.execute(stmt).all()]
