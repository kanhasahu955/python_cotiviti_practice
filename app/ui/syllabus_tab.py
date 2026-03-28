"""Clickable Python syllabus → loads starter into editor."""

from __future__ import annotations

import streamlit as st

from data.python_syllabus import SECTIONS_ORDER, topics_by_section


def render_syllabus_tab() -> None:
    st.markdown("### Python syllabus")
    st.caption(
        "Aligned with the learning path on **[Python Tutorial](https://www.pythontutorial.net/)** "
        "(Getting Started → Fundamentals → Lists/Dicts/Sets → Modules, files, packages, OOP, …). "
        "Each topic can link to the site for deeper reading. Click **Load & go to Practice** to edit code here."
    )

    by_sec = topics_by_section()
    for section in SECTIONS_ORDER:
        topics = by_sec.get(section) or []
        if not topics:
            continue
        with st.expander(f"**{section}** — {len(topics)} topic(s)", expanded=False):
            for t in topics:
                st.markdown(f"**{t.title}**  \n{t.summary}")
                if t.reference_url:
                    st.markdown(f"📖 [Read on pythontutorial.net]({t.reference_url})")
                if st.button(f"Load · {t.title}", key=f"syll_{t.slug}"):
                    st.session_state.workspace_code = t.starter_code
                    st.session_state.form_title = t.title
                    st.session_state.language = "python"
                    st.session_state.editor_rev = st.session_state.get("editor_rev", 0) + 1
                    st.session_state.selected_file_id = None
                    st.session_state._explorer_sel_key = None
                    st.session_state.expected_sample_output = None
                    st.session_state.output_narrative = ""
                    st.session_state.nav_page = "practice"
                    st.rerun()
                st.divider()
