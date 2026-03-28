"""Practice set + file tree controls (Streamlit sidebar)."""

from __future__ import annotations

import io

import streamlit as st

from repositories.execution_repository import ExecutionRepository
from repositories.practice_set_repository import PracticeSetRepository
from repositories.workspace_repository import WorkspaceRepository
from services.workspace_service import create_file, create_folder, list_folder_choices
from ui.components import metrics_strip


def _sync_file_selection(practice_set_id: int, user_id: int) -> None:
    if st.session_state.get("_last_ps_explorer") != practice_set_id:
        st.session_state._last_ps_explorer = practice_set_id
        st.session_state._explorer_sel_key = None

    files = [n for n in WorkspaceRepository.list_by_practice_set(practice_set_id, user_id) if not n.is_folder]
    choices = ["— Scratch buffer (not linked to a file) —"] + [n.materialized_path for n in files]
    sel = st.selectbox(
        "Open file",
        choices,
        key=f"file_pick_{practice_set_id}_{user_id}",
    )

    path_to_id = {n.materialized_path: n.id for n in files}
    fid = None if sel.startswith("—") else path_to_id.get(sel)
    cur_key = f"{practice_set_id}:{sel}"
    prev = st.session_state.get("_explorer_sel_key")

    if prev is None:
        st.session_state._explorer_sel_key = cur_key
        st.session_state.selected_file_id = fid
        if fid is not None:
            node = WorkspaceRepository.get_for_user(fid, user_id)
            if node:
                st.session_state.workspace_code = node.content or ""
                st.session_state.form_title = node.display_title or ""
                st.session_state.language = node.language or "python"
                st.session_state.editor_rev = st.session_state.get("editor_rev", 0) + 1
    elif prev != cur_key:
        st.session_state._explorer_sel_key = cur_key
        st.session_state.selected_file_id = fid
        if fid is not None:
            node = WorkspaceRepository.get_for_user(fid, user_id)
            if node:
                st.session_state.workspace_code = node.content or ""
                st.session_state.form_title = node.display_title or ""
                st.session_state.language = node.language or "python"
                st.session_state.editor_rev = st.session_state.get("editor_rev", 0) + 1
        st.rerun()


def render_sidebar_explorer(user_id: int) -> int | None:
    sets = PracticeSetRepository.list_all()
    if not sets:
        st.warning("No practice sets in the database.")
        return None

    labels = [f"{s.name}  ·  {s.kind}" for s in sets]
    idx = st.selectbox(
        "Practice set",
        range(len(sets)),
        format_func=lambda i: labels[i],
        key=f"practice_set_idx_{user_id}",
    )
    ps = sets[idx]
    practice_set_id = ps.id

    st.caption(ps.description or "")

    _sync_file_selection(practice_set_id, user_id)

    st.divider()
    st.markdown("**Workspace**")

    with st.expander("➕ New folder", expanded=False):
        if st.session_state.get("folder_name_prefill"):
            st.session_state.new_folder_name = st.session_state.pop("folder_name_prefill")
        with st.form("form_new_folder"):
            ch = list_folder_choices(practice_set_id, user_id)
            parent_labels = [c[1] for c in ch]
            parent_ids = [c[0] for c in ch]
            pi = st.selectbox("Parent", range(len(parent_labels)), format_func=lambda i: parent_labels[i])
            ph = st.session_state.get("interview_folder_suggestion") or "Company_2026_03_interview"
            fname = st.text_input("Folder name", key="new_folder_name", placeholder=ph)
            if st.form_submit_button("Create folder"):
                try:
                    nid = create_folder(
                        user_id=user_id,
                        practice_set_id=practice_set_id,
                        parent_id=parent_ids[pi],
                        name=fname,
                    )
                    node = WorkspaceRepository.get_for_user(nid, user_id)
                    path = node.materialized_path if node else fname
                    st.success(f"Folder created at `{path}`")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    with st.expander("➕ New file", expanded=False):
        with st.form("form_new_file"):
            ch = list_folder_choices(practice_set_id, user_id)
            parent_labels = [c[1] for c in ch]
            parent_ids = [c[0] for c in ch]
            pi2 = st.selectbox(
                "Parent folder",
                range(len(parent_labels)),
                format_func=lambda i: parent_labels[i],
                key="nf_parent",
            )
            fn = st.text_input("File name", placeholder="two_sum.py")
            ftitle = st.text_input("Title (optional)", placeholder="Two Sum")
            flang = st.selectbox("Editor language", ["python", "javascript", "sql"], index=0)
            if st.form_submit_button("Create file"):
                try:
                    nid = create_file(
                        user_id=user_id,
                        practice_set_id=practice_set_id,
                        parent_id=parent_ids[pi2],
                        name=fn,
                        content='# New file\nprint("hello")\n',
                        language=flang,
                        display_title=ftitle or None,
                    )
                    st.session_state.selected_file_id = nid
                    st.session_state._explorer_sel_key = None
                    node = WorkspaceRepository.get_for_user(nid, user_id)
                    path = node.materialized_path if node else fn
                    st.success(f"File created at `{path}` — open **Open file** or it loads in the editor.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    all_nodes = WorkspaceRepository.list_by_practice_set(practice_set_id, user_id)
    if all_nodes:
        sorted_nodes = sorted(all_nodes, key=lambda x: x.materialized_path)
        del_labels = [f"{'📁' if n.is_folder else '📄'} {n.materialized_path}" for n in sorted_nodes]
        del_map = {del_labels[i]: sorted_nodes[i].id for i in range(len(sorted_nodes))}
        pick = st.selectbox("Delete item", list(del_map.keys()), key=f"delete_pick_{user_id}")
        if st.button("🗑️ Delete selected", use_container_width=True):
            WorkspaceRepository.delete_node(del_map[pick], user_id)
            st.session_state._explorer_sel_key = None
            st.session_state.selected_file_id = None
            st.success("Removed.")
            st.rerun()

    if st.button("💾 Save editor → file", use_container_width=True, type="primary"):
        st.session_state.do_save = True

    st.divider()
    st.markdown("**Runs & snapshots**")
    try:
        history = ExecutionRepository.list_recent_for_user(user_id, 20)
    except Exception as e:
        st.error(str(e))
        history = []
    metrics_strip(history)
    if history:
        for h in history[:5]:
            st.caption(f"#{h.id} · {h.status} · {h.code_kind or '—'} · {h.execution_time_ms} ms")
            if h.screenshot_blob:
                st.image(io.BytesIO(h.screenshot_blob), use_container_width=True)
            st.divider()
    else:
        st.caption("Run code to log executions.")

    return practice_set_id
