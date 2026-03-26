from middleware.execution_middleware import ExecutionMiddleware
from processor.execution_processor import ExecutionProcessor
from repositories.execution_repository import ExecutionRepository
from runner.python_runner import PythonRunner
from schemas.execution import ExecutionRequest, ExecutionResult


class ExecutionService:
    def __init__(self) -> None:
        self.runner = PythonRunner()

    def execute(self, payload: ExecutionRequest) -> ExecutionResult:
        ExecutionMiddleware.validate(payload)
        payload = ExecutionMiddleware.before_run(payload)

        result = self.runner.run(payload)
        result = ExecutionMiddleware.after_run(result)
        result = ExecutionProcessor.enrich(result)

        ExecutionRepository.save(result)
        return result