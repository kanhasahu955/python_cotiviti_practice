"""Problem library, run history (screenshot edit), and data settings."""

from __future__ import annotations

import io

import streamlit as st

from repositories.execution_repository import ExecutionRepository
from repositories.practice_set_repository import PracticeSetRepository
from repositories.problem_repository import ProblemRepository
from repositories.workspace_repository import WorkspaceRepository


def render_problem_library_tab(_user_id: int) -> None:
    st.markdown("### Problem library")
    st.caption("Load a curated starter into the editor, then open **Practice** to run and save.")

    sets = PracticeSetRepository.list_all()
    if not sets:
        st.warning("No practice sets.")
        return

    ps_labels = [f"{s.name} ({s.kind})" for s in sets]
    psi = st.selectbox("Filter by track", range(len(sets)), format_func=lambda i: ps_labels[i], key="prob_ps")
    ps = sets[psi]
    problems = ProblemRepository.list_for_user_and_track(ps.id, _user_id)

    if not problems:
        st.info("No problems seeded for this track yet.")
        return

    for p in problems:
        with st.expander(f"**{p.title}** · _{p.difficulty}_"):
            st.markdown(p.description)
            st.code(p.starter_code, language="python")
            if st.button(f"Load “{p.title}” into editor", key=f"load_prob_{p.id}"):
                st.session_state.workspace_code = p.starter_code
                st.session_state.form_title = p.title
                st.session_state.language = "python"
                st.session_state.editor_rev = st.session_state.get("editor_rev", 0) + 1
                st.session_state.selected_file_id = None
                st.session_state._explorer_sel_key = None
                st.session_state.expected_sample_output = (p.sample_output or "").strip() or None
                st.session_state.output_narrative = ""
                st.session_state.nav_page = "practice"
                st.rerun()


def render_history_tab(user_id: int) -> None:
    st.markdown("### Run history")
    st.caption("Edit titles, replace screenshots, or delete rows.")

    rows = ExecutionRepository.list_recent_for_user(user_id, 80)
    if not rows:
        st.info("No runs yet.")
        return

    def _lbl(h) -> str:
        t = h.title if len(h.title) <= 36 else h.title[:36] + "…"
        return f"#{h.id} · {t} · {h.status}"

    labels = [_lbl(h) for h in rows]
    choice = st.selectbox("Select run", range(len(rows)), format_func=lambda i: labels[i])
    h = rows[choice]

    st.subheader(f"Run #{h.id}")
    st.caption(f"Status: {h.status} · {h.execution_time_ms} ms · kind: {h.code_kind or '—'}")

    with st.form("edit_run_title"):
        new_title = st.text_input("Title (saved in DB)", value=h.title, key=f"title_{h.id}")
        if st.form_submit_button("Save title"):
            if ExecutionRepository.update_title(h.id, user_id, new_title):
                st.success("Title updated.")
                st.rerun()

    if h.screenshot_blob:
        st.image(io.BytesIO(h.screenshot_blob), caption="Screenshot")
    else:
        st.caption("No screenshot for this run.")

    up = st.file_uploader("Replace screenshot (PNG)", type=["png"], key=f"ss_up_{h.id}")
    if up and st.button("Apply uploaded image as screenshot", key=f"apply_ss_{h.id}"):
        png = up.read()
        if ExecutionRepository.update_screenshot(h.id, user_id, png, None):
            st.success("Screenshot updated.")
            st.rerun()

    if h.screenshot_blob and st.button("Remove screenshot (keep run)", key=f"rm_ss_{h.id}"):
        ExecutionRepository.update_screenshot(h.id, user_id, None, None)
        st.success("Screenshot cleared.")
        st.rerun()

    if st.button("Delete this run entirely", type="primary", key=f"del_run_{h.id}"):
        ExecutionRepository.delete_execution(h.id, user_id)
        st.success("Deleted.")
        st.rerun()


def render_settings_tab(user_id: int) -> None:
    st.markdown("### Data & settings")
    st.caption("Edit saved files, bulk delete, or sign out.")

    with st.expander("AI mock interview & LiveKit (environment)", expanded=False):
        st.markdown(
            "Configure **`OPENAI_API_KEY`** (and optional **`OPENAI_MODEL`**, **`OPENAI_BASE_URL`**) in `.env` "
            "for the **Mock interview** page. Optional **`LIVEKIT_*`** vars mint WebRTC tokens for external clients."
        )

    st.markdown("#### Edit workspace files")
    files = WorkspaceRepository.list_files_for_user(user_id)
    if not files:
        st.info("No saved files yet — create files from the sidebar under **Practice**.")
    else:
        paths = [f.materialized_path for f in files]
        pick = st.selectbox("Choose file", paths, key="edit_ws_pick")
        node = next(x for x in files if x.materialized_path == pick)
        new_title = st.text_input("Display title", value=node.display_title or "", key="ws_disp_title")
        _langs = ["python", "javascript", "sql"]
        _li = _langs.index(node.language) if node.language in _langs else 0
        new_lang = st.selectbox("Language", _langs, index=_li, key="ws_lang_sel")
        new_body = st.text_area("File content", value=node.content or "", height=220, key="ws_body")
        if st.button("Save file to database", key="ws_save_btn"):
            WorkspaceRepository.update_file(
                node.id,
                user_id,
                content=new_body,
                language=new_lang,
                display_title=new_title or None,
            )
            st.success("File updated.")
            st.rerun()

    st.divider()
    st.markdown("#### Clear data")
    if st.button("Delete all my execution logs", key="clr_runs"):
        n = ExecutionRepository.delete_all_for_user(user_id)
        st.success(f"Removed {n} run(s).")
        st.rerun()

    if st.button("Remove screenshot images from all my runs (keep rows)", key="clr_ss"):
        n = ExecutionRepository.clear_screenshots_for_user(user_id)
        st.success(f"Cleared screenshots for {n} run(s).")
        st.rerun()

    if st.button("Delete all my workspace files & folders", key="clr_ws"):
        n = WorkspaceRepository.delete_all_for_user(user_id)
        st.success(f"Removed {n} workspace item(s).")
        st.session_state.selected_file_id = None
        st.session_state._explorer_sel_key = None
        st.rerun()

    st.divider()
    st.markdown("#### Session")
    if st.button("Log out", type="primary"):
        st.session_state.clear()
        st.rerun()
