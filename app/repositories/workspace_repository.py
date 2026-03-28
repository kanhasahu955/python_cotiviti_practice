from datetime import datetime

from sqlalchemy import and_, or_
from sqlmodel import select

from database.session import get_session
from models.workspace_node import WorkspaceNode


class WorkspaceRepository:
    @staticmethod
    def list_files_for_user(user_id: int) -> list[WorkspaceNode]:
        """All file nodes for a user (any practice set)."""
        with get_session() as session:
            return list(
                session.exec(
                    select(WorkspaceNode)
                    .where(WorkspaceNode.user_id == user_id, WorkspaceNode.is_folder.is_(False))
                    .order_by(WorkspaceNode.materialized_path)
                ).all()
            )

    @staticmethod
    def list_by_practice_set(practice_set_id: int, user_id: int) -> list[WorkspaceNode]:
        with get_session() as session:
            return list(
                session.exec(
                    select(WorkspaceNode)
                    .where(
                        and_(
                            WorkspaceNode.practice_set_id == practice_set_id,
                            WorkspaceNode.user_id == user_id,
                        )
                    )
                    .order_by(WorkspaceNode.materialized_path)
                ).all()
            )

    @staticmethod
    def get_for_user(node_id: int, user_id: int) -> WorkspaceNode | None:
        with get_session() as session:
            row = session.get(WorkspaceNode, node_id)
            if row is None or row.user_id != user_id:
                return None
            return row

    @staticmethod
    def create(
        *,
        user_id: int,
        practice_set_id: int,
        parent_id: int | None,
        name: str,
        is_folder: bool,
        materialized_path: str,
        content: str | None = None,
        language: str = "python",
        display_title: str | None = None,
    ) -> int:
        now = datetime.utcnow()
        with get_session() as session:
            row = WorkspaceNode(
                user_id=user_id,
                practice_set_id=practice_set_id,
                parent_id=parent_id,
                name=name,
                is_folder=is_folder,
                materialized_path=materialized_path,
                content=content,
                language=language,
                display_title=display_title,
                created_at=now,
                updated_at=now,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id

    @staticmethod
    def update_file(
        node_id: int,
        user_id: int,
        *,
        content: str,
        language: str | None = None,
        display_title: str | None = None,
    ) -> None:
        now = datetime.utcnow()
        with get_session() as session:
            row = session.get(WorkspaceNode, node_id)
            if row is None or row.is_folder or row.user_id != user_id:
                return
            row.content = content
            row.updated_at = now
            if language is not None:
                row.language = language
            if display_title is not None:
                row.display_title = display_title
            session.add(row)
            session.commit()

    @staticmethod
    def delete_node(node_id: int, user_id: int) -> bool:
        with get_session() as session:
            row = session.get(WorkspaceNode, node_id)
            if row is None or row.user_id != user_id:
                return False
            ps = row.practice_set_id
            prefix = row.materialized_path
            if row.is_folder:
                stmt = select(WorkspaceNode).where(
                    WorkspaceNode.user_id == user_id,
                    WorkspaceNode.practice_set_id == ps,
                    or_(
                        WorkspaceNode.materialized_path == prefix,
                        WorkspaceNode.materialized_path.like(prefix + "/%"),
                    ),
                )
            else:
                stmt = select(WorkspaceNode).where(
                    WorkspaceNode.id == node_id,
                    WorkspaceNode.user_id == user_id,
                )
            to_delete = list(session.exec(stmt).all())
            for n in sorted(to_delete, key=lambda x: len(x.materialized_path), reverse=True):
                session.delete(n)
            session.commit()
            return True

    @staticmethod
    def delete_all_for_user(user_id: int) -> int:
        """Remove all workspace nodes for a user. Returns row count deleted."""
        with get_session() as session:
            rows = list(session.exec(select(WorkspaceNode).where(WorkspaceNode.user_id == user_id)).all())
            for n in sorted(rows, key=lambda x: len(x.materialized_path), reverse=True):
                session.delete(n)
            session.commit()
            return len(rows)
