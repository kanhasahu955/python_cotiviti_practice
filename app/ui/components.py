import html
import re

import streamlit as st
from streamlit_ace import st_ace


def editor_component(
    code: str,
    *,
    language: str = "python",
    editor_key: str = "autoforge_workspace_editor",
    height: int = 580,
) -> str:
    """Ace editor — returns the current source text."""
    ace_lang = language if language in ("python", "javascript", "typescript", "sql", "json") else "python"

    content = st_ace(
        value=code,
        language=ace_lang,
        theme="monokai",
        key=editor_key,
        height=height,
        font_size=14,
        tab_size=4,
        wrap=True,
        show_gutter=True,
        auto_update=True,
        min_lines=24,
        max_lines=None,
        keybinding="vscode",
    )

    if content is None:
        return code
    return content


def _stdout_preview(full_text: str) -> str:
    """Pull STDOUT block from formatted processor output for a quick glance."""
    if not full_text.strip() or "STDOUT:" not in full_text:
        return ""
    m = re.search(r"STDOUT:\s*\n([\s\S]*?)STDERR:", full_text)
    if m:
        block = m.group(1).strip()
        lines = block.splitlines()
        while lines and lines[-1].startswith("═"):
            lines.pop()
        return "\n".join(lines).strip()
    return ""


def _stderr_preview(full_text: str) -> str:
    if not full_text.strip() or "STDERR:" not in full_text:
        return ""
    m = re.search(r"STDERR:\s*\n([\s\S]*?)LOG:", full_text)
    if m:
        block = m.group(1).strip()
        lines = block.splitlines()
        while lines and lines[-1].startswith("═"):
            lines.pop()
        return "\n".join(lines).strip()
    return ""


def console(output: str, narrative_md: str | None = None) -> None:
    """Structured output: optional algorithm-style narrative + captured streams + full log."""
    full = output if output and output.strip() else ""
    preview = _stdout_preview(full)
    err_preview = _stderr_preview(full)

    st.markdown('<p class="panel-head-txt" style="margin-top:0">Output</p>', unsafe_allow_html=True)

    if narrative_md and narrative_md.strip():
        st.markdown(narrative_md)
        st.markdown("**Captured stdout**")
        st.code(preview or "(empty)", language="text")
        st.markdown("**Captured stderr**")
        st.code(err_preview or "(empty)", language="text")
        with st.expander("Full technical log (copy-friendly)", expanded=False):
            st.code(full or "(empty)", language=None)
        return

    if preview:
        st.markdown("**Quick result (stdout)**")
        st.code(preview, language="text")

    body = full if full else "— Run your code to see full logs here. —"
    safe = html.escape(body)
    st.markdown(
        f'<div class="console-scroll"><pre class="console-pre">{safe}</pre></div>',
        unsafe_allow_html=True,
    )


def metrics_strip(history: list) -> None:
    total = len(history)
    success = len([x for x in history if x.status == "success"])
    err = len([x for x in history if x.status in ("error", "system_error", "timeout")])

    st.markdown(
        f"""
        <div class="metric-strip">
          <div class="metric-pill"><span>Total</span><strong>{total}</strong></div>
          <div class="metric-pill"><span>OK</span><strong>{success}</strong></div>
          <div class="metric-pill"><span>Issues</span><strong>{err}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
