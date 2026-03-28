from schemas.execution import ExecutionResult


class ExecutionProcessor:
    @staticmethod
    def format_output(result: ExecutionResult) -> str:
        divider = "═" * 72

        ps = result.practice_set_id if result.practice_set_id is not None else "—"
        wf = result.workspace_file_id if result.workspace_file_id is not None else "—"
        ck = result.code_kind if result.code_kind else "—"

        return f"""{divider}
USER ID       : {result.user_id}
STATUS        : {result.status}
RETURN CODE   : {result.return_code}
TIME          : {result.execution_time_ms} ms
REQUEST ID    : {result.request_id}
PRACTICE SET  : {ps}
WORKSPACE FILE: {wf}
CODE KIND     : {ck}
RUNNER FILE   : {result.file_path}
CREATED UTC   : {result.created_at.isoformat()}Z
{divider}

SOURCE CODE:
{result.source_code}

{divider}

STDIN:
{result.stdin_input.strip() if result.stdin_input.strip() else "(empty)"}

{divider}

STDOUT:
{result.stdout_output if result.stdout_output else "(empty)"}

{divider}

STDERR:
{result.stderr_output if result.stderr_output else "(empty)"}

{divider}

LOG:
{result.log_message}
{divider}"""

    @staticmethod
    def enrich(result: ExecutionResult) -> ExecutionResult:
        result.final_output = ExecutionProcessor.format_output(result)
        return result