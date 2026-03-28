"""Top navigation bar (Streamlit buttons — sets session nav page)."""

from __future__ import annotations

import streamlit as st


def render_nav_header(app_name: str, user_label: str) -> None:
    """Horizontal nav: brand + page switches + user chip."""
    st.markdown(
        f"""
        <div class="top-nav">
          <div class="top-nav-brand">
            <span class="top-nav-logo">◆</span>
            <span class="top-nav-title">{app_name}</span>
          </div>
          <div class="top-nav-user">{user_label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pages = [
        ("practice", "Practice"),
        ("syllabus", "Syllabus"),
        ("problems", "Problems"),
        ("dsa", "DSA lab"),
        ("history", "History"),
        ("analytics", "Analytics"),
        ("mock_interview", "Mock interview"),
        ("settings", "Settings"),
    ]

    row1 = st.columns(4)
    row2 = st.columns(4)
    for i, (pid, label) in enumerate(pages):
        col = row1[i] if i < 4 else row2[i - 4]
        with col:
            active = st.session_state.nav_page == pid
            btn_kwargs = {"use_container_width": True}
            if active:
                btn_kwargs["type"] = "primary"
            if st.button(label, key=f"nav_{pid}", **btn_kwargs):
                st.session_state.nav_page = pid
                st.rerun()
