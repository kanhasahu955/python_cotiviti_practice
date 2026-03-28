"""Human-friendly run explanation (algorithm-style) for the output panel."""

from __future__ import annotations

import re

from schemas.execution import ExecutionResult


def _extract_stdout_block(final_output: str) -> str:
    if "STDOUT:" not in final_output:
        return ""
    m = re.search(r"STDOUT:\s*\n([\s\S]*?)STDERR:", final_output)
    if not m:
        return ""
    block = m.group(1).strip()
    lines = block.splitlines()
    while lines and lines[-1].startswith("═"):
        lines.pop()
    return "\n".join(lines).strip()


def _extract_stderr_block(final_output: str) -> str:
    if "STDERR:" not in final_output:
        return ""
    m = re.search(r"STDERR:\s*\n([\s\S]*?)LOG:", final_output)
    if not m:
        return ""
    block = m.group(1).strip()
    lines = block.splitlines()
    while lines and lines[-1].startswith("═"):
        lines.pop()
    return "\n".join(lines).strip()


def _algo_hints(source_code: str, stdout: str) -> list[str]:
    hints: list[str] = []
    s = source_code.lower()
    if "for " in s or "while " in s:
        hints.append("Your code uses iteration — count nested loops when estimating **time complexity**.")
    if "def " in s:
        hints.append("Functions help you separate **input → transform → output**; trace one call on paper.")
    if "dict" in s or ("{" in source_code and ":" in source_code):
        hints.append("Mapping / dict patterns often give **O(1)** average lookups versus scanning lists.")
    if "stack" in s or ("append" in s and "pop" in s):
        hints.append("If you used a list as a stack, confirm **LIFO** matches the problem.")
    if "heapq" in s or "heap" in s:
        hints.append("Heaps help with **k-th** order statistics and **streaming** min/max.")
    if "bisect" in s:
        hints.append("Binary search needs a **monotonic** predicate or sorted data.")
    if not hints:
        hints.append("Write the algorithm in 3–5 bullet steps, then map each step to your code.")
    out_lines = len(stdout.splitlines()) if stdout else 0
    if out_lines > 8:
        hints.append(f"Stdout has **{out_lines}** lines — if that surprises you, add targeted debug prints.")
    return hints[:5]


def build_narrative_markdown(
    result: ExecutionResult,
    *,
    expected_sample_output: str | None = None,
) -> str:
    """
    Markdown-only narrative (stdout/stderr shown separately in the console component).
    """
    tech = result.final_output or ""
    stdout_block = _extract_stdout_block(tech) or (result.stdout_output or "").strip()
    stderr_block = _extract_stderr_block(tech) or (result.stderr_output or "").strip()

    status_emoji = "✅" if result.status == "success" else "⚠️"
    rc_note = (
        "Process exited with code **0** — your Python process finished normally."
        if result.return_code == 0
        else f"Exit code **{result.return_code}** — inspect stderr and exceptions below."
    )

    compare_md = ""
    if expected_sample_output and expected_sample_output.strip():
        exp = expected_sample_output.strip()
        got = stdout_block.strip()
        match = got == exp
        compare_md = (
            "\n#### Sample testcase (LeetCode-style)\n\n"
            f"- **Expected stdout:** `{exp[:500]}`\n"
            f"- **Your stdout:** `{got[:500]}`\n"
            f"- **Match:** {'✅ yes' if match else '❌ no — check prints / whitespace / logic'}\n\n"
        )

    hints = _algo_hints(result.source_code or "", stdout_block)
    hints_md = "\n".join(f"- {h}" for h in hints)

    stdin_preview = (result.stdin_input or "").strip() or "(empty)"

    return f"""## {status_emoji} Execution overview

| | |
|-|-|
| **Status** | `{result.status}` |
| **Wall time** | **{result.execution_time_ms} ms** |
| **Return code** | `{result.return_code}` |
| **Runner file** | `{result.file_path or "—"}` |

{rc_note}

{compare_md}

---

### How to read this like an algorithm

1. **Inputs** — stdin (below) and literals in your source.
2. **Mechanism** — the code path you wrote (loops, recursion, data structures).
3. **Outputs** — stdout / stderr panels on the right (captured below the fold in the Output section).

**stdin used**

```
{stdin_preview}
```

---

### Complexity & tracing

{hints_md}

- Estimate **time** from dominant loops / recursion depth; **space** from extra structures and call stack.
- For interviews, narrate your approach in the same order as the code: *input → invariant → output*.

---

### Raw streams (see blocks under this panel)

Stdout length: **{len(stdout_block)}** chars · Stderr length: **{len(stderr_block)}** chars.
"""
