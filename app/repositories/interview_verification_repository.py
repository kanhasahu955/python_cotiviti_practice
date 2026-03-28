from __future__ import annotations

from sqlmodel import select

from database.session import get_session
from models.interview_verification import InterviewVerification


class InterviewVerificationRepository:
    @staticmethod
    def create(row: InterviewVerification) -> InterviewVerification:
        with get_session() as s:
            s.add(row)
            s.commit()
            s.refresh(row)
            return row

    @staticmethod
    def list_for_user(user_id: int, *, limit: int = 50) -> list[InterviewVerification]:
        with get_session() as s:
            stmt = (
                select(InterviewVerification)
                .where(InterviewVerification.user_id == user_id)
                .order_by(InterviewVerification.created_at.desc())
                .limit(limit)
            )
            return list(s.exec(stmt).all())
