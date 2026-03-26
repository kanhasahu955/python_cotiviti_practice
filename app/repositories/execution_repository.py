from sqlmodel import select
from database.session import get_session
from models.execution_log import ExecutionLog
from schemas.execution import ExecutionResult


class ExecutionRepository:
    @staticmethod
    def save(result: ExecutionResult) -> int:
        with get_session() as session:
            row = ExecutionLog(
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
                created_at=result.created_at,
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id

    @staticmethod
    def list_recent(limit: int = 30) -> list[ExecutionLog]:
        with get_session() as session:
            statement = select(ExecutionLog).order_by(ExecutionLog.id.desc()).limit(limit)
            return list(session.exec(statement).all())

    @staticmethod
    def get_by_id(execution_id: int):
        with get_session() as session:
            statement = select(ExecutionLog).where(ExecutionLog.id == execution_id)
            return session.exec(statement).first()