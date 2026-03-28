from sqlmodel import select

from database.session import get_session
from models.practice_set import PracticeSet


class PracticeSetRepository:
    @staticmethod
    def list_all() -> list[PracticeSet]:
        with get_session() as session:
            return list(session.exec(select(PracticeSet).order_by(PracticeSet.sort_order, PracticeSet.id)).all())

    @staticmethod
    def get_by_id(ps_id: int) -> PracticeSet | None:
        with get_session() as session:
            return session.get(PracticeSet, ps_id)

    @staticmethod
    def get_by_slug(slug: str) -> PracticeSet | None:
        with get_session() as session:
            return session.exec(select(PracticeSet).where(PracticeSet.slug == slug)).first()
