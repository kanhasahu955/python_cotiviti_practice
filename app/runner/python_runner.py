import subprocess
import sys
import time
from pathlib import Path

from config.settings import settings


class PythonRunner:

    def __init__(self):

        self.workspace_dir = Path(settings.workspace_dir)

        # ensure workspace exists
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.workspace_dir / "temp.py"

    def run(self, source_code: str, stdin_input: str = ""):

        # write code to file
        self.file_path.write_text(source_code)

        start = time.time()

        try:

            process = subprocess.run(

                [sys.executable, str(self.file_path)],

                input=stdin_input,

                capture_output=True,

                text=True,

                timeout=settings.python_run_timeout_seconds,

            )

            end = time.time()

            result = {

                "title": "python_execution",

                "source_code": source_code,

                "stdin_input": stdin_input,

                "stdout_output": process.stdout,

                "stderr_output": process.stderr,

                "status": "success" if process.returncode == 0 else "error",

                "return_code": process.returncode,

                "execution_time_ms": int((end-start)*1000),

                "log_message": "execution completed",

                "file_path": str(self.file_path),

            }

            result["final_output"] = self.format_output(result)

            return result

        except subprocess.TimeoutExpired as e:

            end = time.time()

            out = ""

            if e.stdout:

                out = e.stdout if isinstance(e.stdout, str) else e.stdout.decode(errors="replace")

            result = {

                "title": "python_execution",

                "source_code": source_code,

                "stdin_input": stdin_input,

                "stdout_output": out,

                "stderr_output": "Execution timed out.",

                "status": "timeout",

                "return_code": -1,

                "execution_time_ms": int((end - start) * 1000),

                "log_message": "timeout",

                "file_path": str(self.file_path),

            }

            result["final_output"] = self.format_output(result)

            return result

        except Exception as e:

            return {

                "title": "python_execution",

                "source_code": source_code,

                "stdin_input": stdin_input,

                "stdout_output": "",

                "stderr_output": str(e),

                "status": "system_error",

                "return_code": -1,

                "execution_time_ms": 0,

                "log_message": "runner error",

                "file_path": str(self.file_path),

                "final_output": str(e),

            }

    def format_output(self, result):

        return f"""
==============================

STATUS : {result["status"]}

TIME : {result["execution_time_ms"]} ms

==============================

STDOUT:

{result["stdout_output"]}

STDERR:

{result["stderr_output"]}

==============================
"""