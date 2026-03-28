import secrets
from typing import Optional

from sqlmodel import select, or_

from database.session import get_session
from models.problem import Problem


class ProblemRepository:
    @staticmethod
    def list_by_practice_set(practice_set_id: int) -> list[Problem]:
        with get_session() as session:
            return list(
                session.exec(
                    select(Problem)
                    .where(Problem.practice_set_id == practice_set_id)
                    .order_by(Problem.sort_order, Problem.id)
                ).all()
            )

    @staticmethod
    def list_for_user_and_track(practice_set_id: int, user_id: int) -> list[Problem]:
        """Global catalog (user_id IS NULL) plus this user's custom problems."""
        with get_session() as session:
            return list(
                session.exec(
                    select(Problem)
                    .where(
                        Problem.practice_set_id == practice_set_id,
                        or_(Problem.user_id.is_(None), Problem.user_id == user_id),
                    )
                    .order_by(Problem.sort_order, Problem.id)
                ).all()
            )

    @staticmethod
    def get(problem_id: int) -> Problem | None:
        with get_session() as session:
            return session.get(Problem, problem_id)

    @staticmethod
    def create_user_problem(
        *,
        practice_set_id: int,
        user_id: int,
        title: str,
        description: str,
        starter_code: str,
        sample_input: Optional[str] = None,
        sample_output: Optional[str] = None,
        difficulty: str = "medium",
    ) -> int:
        slug = f"u{user_id}_{secrets.token_hex(6)}"
        with get_session() as session:
            row = Problem(
                practice_set_id=practice_set_id,
                user_id=user_id,
                slug=slug,
                title=title[:255],
                description=description,
                starter_code=starter_code,
                sample_input=sample_input,
                sample_output=sample_output,
                difficulty=difficulty[:32],
                sort_order=9999,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id
