from datetime import datetime
from pathlib import Path

from config.settings import settings
from middleware.execution_middleware import ExecutionMiddleware
from processor.execution_processor import ExecutionProcessor
from repositories.execution_repository import ExecutionRepository
from runner.python_runner import PythonRunner
from schemas.execution import ExecutionRequest, ExecutionResult
from services.screenshot_service import optional_file_url, render_workspace_screenshot
from utils.ids import generate_request_id


class ExecutionService:
    def __init__(self) -> None:
        self.runner = PythonRunner()

    def execute(self, payload: ExecutionRequest) -> ExecutionResult:
        ExecutionMiddleware.validate(payload)
        payload = ExecutionMiddleware.before_run(payload)

        raw = self.runner.run(payload.source_code, payload.stdin_input or "")

        result = ExecutionResult(
            user_id=payload.user_id,
            request_id=generate_request_id(),
            title=payload.title,
            language=payload.language or "python",
            source_code=payload.source_code,
            stdin_input=payload.stdin_input or "",
            stdout_output=raw.get("stdout_output") or "",
            stderr_output=raw.get("stderr_output") or "",
            final_output=raw.get("final_output") or "",
            status=raw.get("status") or "error",
            return_code=int(raw.get("return_code", -1)),
            execution_time_ms=int(raw.get("execution_time_ms", 0)),
            file_path=raw.get("file_path") or "",
            log_message=raw.get("log_message") or "",
            created_at=datetime.utcnow(),
            practice_set_id=payload.practice_set_id,
            workspace_file_id=payload.workspace_file_id,
            code_kind=payload.code_kind,
        )

        result = ExecutionMiddleware.after_run(result)
        result = ExecutionProcessor.enrich(result)

        if payload.save_screenshot_to_history:
            png = render_workspace_screenshot(
                result.source_code,
                result.final_output,
                language=result.language,
            )
            result.screenshot_blob = png
            workspace = Path(settings.workspace_dir)
            result.screenshot_url = optional_file_url(workspace, result.request_id, png)
        else:
            result.screenshot_blob = None
            result.screenshot_url = None

        ExecutionRepository.save(result)
        return result
