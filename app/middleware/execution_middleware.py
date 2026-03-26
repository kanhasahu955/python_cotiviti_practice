from schemas.execution import ExecutionRequest, ExecutionResult


class ExecutionMiddleware:
    @staticmethod
    def validate(payload: ExecutionRequest) -> None:
        if not payload.source_code.strip():
            raise ValueError("Source code cannot be empty.")

        if len(payload.source_code) > 100_000:
            raise ValueError("Source code is too large.")

        blocked_patterns = [
            "os.remove(",
            "shutil.rmtree(",
            "subprocess.Popen(",
        ]

        for pattern in blocked_patterns:
            if pattern in payload.source_code:
                raise ValueError(f"Blocked pattern detected: {pattern}")

    @staticmethod
    def before_run(payload: ExecutionRequest) -> ExecutionRequest:
        payload.title = (payload.title or "Untitled Script").strip()
        return payload

    @staticmethod
    def after_run(result: ExecutionResult) -> ExecutionResult:
        return result