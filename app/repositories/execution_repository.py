from datetime import datetime

from sqlmodel import select

from database.session import get_session
from models.execution_log import ExecutionLog
from schemas.execution import ExecutionResult


class ExecutionRepository:
    @staticmethod
    def save(result: ExecutionResult) -> int:
        with get_session() as session:
            row = ExecutionLog(
                user_id=result.user_id,
                practice_set_id=result.practice_set_id,
                workspace_file_id=result.workspace_file_id,
                code_kind=result.code_kind,
                request_id=result.request_id,
                title=result.title,
                language=result.language,
                source_code=result.source_code,
                stdin_input=result.stdin_input,
                stdout_output=result.stdout_output,
                stderr_output=result.stderr_output,
                final_output=result.final_output,
                status=result.status,
                return_code=result.return_code,
                execution_time_ms=result.execution_time_ms,
                file_path=result.file_path,
                log_message=result.log_message,
                screenshot_blob=result.screenshot_blob,
                screenshot_url=result.screenshot_url,
                created_at=result.created_at,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id

    @staticmethod
    def list_for_user_since(user_id: int, since: datetime) -> list[ExecutionLog]:
        """Runs on or after `since` (UTC), oldest first."""
        with get_session() as session:
            statement = (
                select(ExecutionLog)
                .where(ExecutionLog.user_id == user_id, ExecutionLog.created_at >= since)
                .order_by(ExecutionLog.created_at.asc())
            )
            return list(session.exec(statement).all())

    @staticmethod
    def list_recent_for_user(user_id: int, limit: int = 30) -> list[ExecutionLog]:
        with get_session() as session:
            statement = (
                select(ExecutionLog)
                .where(ExecutionLog.user_id == user_id)
                .order_by(ExecutionLog.id.desc())
                .limit(limit)
            )
            return list(session.exec(statement).all())

    @staticmethod
    def get_by_id_for_user(execution_id: int, user_id: int) -> ExecutionLog | None:
        with get_session() as session:
            row = session.get(ExecutionLog, execution_id)
            if row is None or row.user_id != user_id:
                return None
            return row

    @staticmethod
    def update_title(execution_id: int, user_id: int, title: str) -> bool:
        with get_session() as session:
            row = session.get(ExecutionLog, execution_id)
            if row is None or row.user_id != user_id:
                return False
            row.title = title[:255]
            session.add(row)
            session.commit()
            return True

    @staticmethod
    def update_screenshot(execution_id: int, user_id: int, png_bytes: bytes | None, url: str | None = None) -> bool:
        with get_session() as session:
            row = session.get(ExecutionLog, execution_id)
            if row is None or row.user_id != user_id:
                return False
            row.screenshot_blob = png_bytes
            row.screenshot_url = url
            session.add(row)
            session.commit()
            return True

    @staticmethod
    def delete_execution(execution_id: int, user_id: int) -> bool:
        with get_session() as session:
            row = session.get(ExecutionLog, execution_id)
            if row is None or row.user_id != user_id:
                return False
            session.delete(row)
            session.commit()
            return True

    @staticmethod
    def delete_all_for_user(user_id: int) -> int:
        with get_session() as session:
            rows = list(session.exec(select(ExecutionLog).where(ExecutionLog.user_id == user_id)).all())
            for r in rows:
                session.delete(r)
            session.commit()
            return len(rows)

    @staticmethod
    def clear_screenshots_for_user(user_id: int) -> int:
        with get_session() as session:
            rows = list(session.exec(select(ExecutionLog).where(ExecutionLog.user_id == user_id)).all())
            n = 0
            for r in rows:
                if r.screenshot_blob is not None or r.screenshot_url:
                    r.screenshot_blob = None
                    r.screenshot_url = None
                    session.add(r)
                    n += 1
            session.commit()
            return n
