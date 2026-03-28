"""Shows practice set + materialized file path above the editor."""

from __future__ import annotations

import html

import streamlit as st

from repositories.workspace_repository import WorkspaceRepository


def render_workspace_path_banner(*, practice_set_name: str | None, user_id: int) -> None:
    fid = st.session_state.get("selected_file_id")
    if fid:
        node = WorkspaceRepository.get_for_user(int(fid), user_id)
        if node:
            ps = html.escape(practice_set_name or "—")
            path = html.escape(node.materialized_path)
            st.markdown(
                f"""
                <div class="path-banner">
                  <span class="path-badge">Workspace</span>
                  <span class="path-track">{ps}</span>
                  <span class="path-sep">·</span>
                  <code class="path-code">{path}</code>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return
    st.markdown(
        """
        <div class="path-banner path-banner-muted">
          <span class="path-badge">Scratch</span>
          <span>Not linked to a saved file — create or open a file in the sidebar to pin a path.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
