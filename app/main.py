import io

import streamlit as st

from config.logging_config import setup_logging
from config.settings import settings

setup_logging("streamlit", settings.log_level, settings.log_format)
from database.engine import init_db
from repositories.practice_set_repository import PracticeSetRepository
from repositories.user_repository import UserRepository
from repositories.workspace_repository import WorkspaceRepository
from schemas.execution import ExecutionRequest
from services.execution_service import ExecutionService
from ui.auth_page import inject_login_css, render_login
from ui.dsa_tab import render_dsa_tab
from ui.interview_rail import render_interview_rail
from ui.layout import render_editor_panels
from ui.nav_header import render_nav_header
from ui.analytics_tab import render_analytics_tab
from ui.mock_interview_tab import render_mock_interview_tab
from ui.practice_tabs import render_history_tab, render_problem_library_tab, render_settings_tab
from ui.sidebar_explorer import render_sidebar_explorer
from ui.syllabus_tab import render_syllabus_tab
from ui.theme import CUSTOM_CSS
from ui.workspace_banner import render_workspace_path_banner
from utils.execution_narrative import build_narrative_markdown


DEFAULT_CODE = '''"""
Your practice workspace — use Problem library for starters, or write your own.
"""

print("Ready when you are.")
'''


def _init_state() -> None:
    if "workspace_code" not in st.session_state:
        st.session_state.workspace_code = DEFAULT_CODE
    if "output" not in st.session_state:
        st.session_state.output = "Output appears here after you run."
    if "output_narrative" not in st.session_state:
        st.session_state.output_narrative = ""
    if "expected_sample_output" not in st.session_state:
        st.session_state.expected_sample_output = None
    if "language" not in st.session_state:
        st.session_state.language = "python"
    if "form_title" not in st.session_state:
        st.session_state.form_title = "My exercise"
    if "editor_rev" not in st.session_state:
        st.session_state.editor_rev = 0
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = "practice"


def main() -> None:
    st.set_page_config(
        page_title=settings.app_name,
        layout="wide",
        page_icon="◆",
        initial_sidebar_state="expanded",
    )

    init_db()

    if st.session_state.get("user_id") is None:
        st.markdown(CUSTOM_CSS + inject_login_css(), unsafe_allow_html=True)
        render_login()
        return

    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    _init_state()

    user_id = int(st.session_state.user_id)
    user = UserRepository.get_by_id(user_id)
    if user is None:
        st.session_state.clear()
        st.rerun()

    # Must run before sidebar: practice_set_idx_* is bound to the practice-set selectbox.
    if st.session_state.pop("_pending_dsa_practice_set", False):
        for i, s in enumerate(PracticeSetRepository.list_all()):
            if s.slug == "dsa":
                st.session_state[f"practice_set_idx_{user_id}"] = i
                break

    with st.sidebar:
        st.markdown(
            f'<p style="color:#94a3b8;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.12em;">Signed in</p>'
            f'<p style="font-weight:700;color:#e2e8f0;margin:0 0 0.5rem 0;">{user.display_name}</p>',
            unsafe_allow_html=True,
        )
        practice_set_id = render_sidebar_explorer(user_id)
        st.divider()
        if st.button("Log out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    ps = PracticeSetRepository.get_by_id(practice_set_id) if practice_set_id is not None else None

    render_nav_header(settings.app_name, user.display_name)
    page = st.session_state.nav_page

    if page == "practice":
        render_workspace_path_banner(practice_set_name=ps.name if ps else None, user_id=user_id)

        st.markdown(
            f"""
            <div class="hero-wrap">
              <h1 class="hero-title">{settings.app_name}</h1>
              <p class="hero-sub">
                Python concepts & DSA — workspace files, runs, and snapshots are tied to <strong>your account</strong>.
                Use <strong>Syllabus</strong>, <strong>Problems</strong>, or <strong>DSA lab</strong>, then run here.
              </p>
              <div class="badge-row">
                <span class="badge">Authenticated</span>
                <span class="badge">Workspace</span>
                <span class="badge">Runs + optional screenshots</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        iv_collapsed = st.session_state.get("iv_rail_collapsed", False)
        if iv_collapsed:
            o1, o2 = st.columns([3.2, 1])
            with o2:
                if st.button(
                    "Interview & jobs ▸",
                    key="iv_rail_expand_practice",
                    use_container_width=True,
                    help="Show Interview targets and Latest jobs",
                ):
                    st.session_state.iv_rail_collapsed = False
                    st.rerun()
            main_col = st.container()
        else:
            main_col, rail_col = st.columns([2.15, 0.92])
            with rail_col:
                render_interview_rail(user_id, practice_set_id)

        with main_col:
            st.markdown('<div class="form-strip">', unsafe_allow_html=True)
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                st.text_input(
                    "Exercise title",
                    key="form_title",
                    placeholder="e.g. Two Sum — hash map",
                )
            with c2:
                lang = st.selectbox(
                    "Editor language",
                    ["python", "javascript", "sql"],
                    index=["python", "javascript", "sql"].index(st.session_state.language)
                    if st.session_state.language in ("python", "javascript", "sql")
                    else 0,
                    help="Syntax highlighting. Execution is Python only.",
                )
                st.session_state.language = lang
            with c3:
                kind_label = ps.kind.upper() if ps else "—"
                st.markdown(
                    f'<p class="field-hint">Practice track</p><p style="margin:0;font-weight:600;color:#7dd3fc;">{kind_label}</p>',
                    unsafe_allow_html=True,
                )
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="toolbar-row">', unsafe_allow_html=True)
            t1, t2 = st.columns([1, 1.15])
            with t1:
                run = st.button("▶ Run", type="primary", use_container_width=True)
            with t2:
                st.checkbox(
                    "Save screenshot with this run (database)",
                    value=False,
                    key="save_run_screenshot",
                    help="Unchecked: run is logged without a PNG (faster). Checked: capture code+output image and store it in run history.",
                )
                st.caption("Every run is saved to history; screenshots only when the box is checked.")
            st.markdown("</div>", unsafe_allow_html=True)

            fid = st.session_state.get("selected_file_id")
            rev = st.session_state.get("editor_rev", 0)
            editor_key = f"ace_{user_id}_{fid or 'scratch'}_{rev}"

            code, stdin = render_editor_panels(
                st.session_state.workspace_code,
                st.session_state.output,
                language=st.session_state.language,
                editor_key=editor_key,
                output_narrative=st.session_state.output_narrative or None,
            )
            st.session_state.workspace_code = code

            if st.session_state.pop("do_save", False):
                sfid = st.session_state.get("selected_file_id")
                if sfid:
                    WorkspaceRepository.update_file(
                        sfid,
                        user_id,
                        content=code,
                        language=st.session_state.language,
                        display_title=(st.session_state.get("form_title") or None),
                    )
                    st.success("Saved to database.")
                else:
                    st.warning("Create or open a file from the sidebar to save.")

            if run:
                if st.session_state.language != "python":
                    st.info("Set **Editor language** to **python** to execute code.")
                else:
                    try:
                        service = ExecutionService()
                        result = service.execute(
                            ExecutionRequest(
                                user_id=user_id,
                                title=(st.session_state.get("form_title") or "Untitled"),
                                source_code=code,
                                stdin_input=stdin or "",
                                language="python",
                                practice_set_id=practice_set_id,
                                workspace_file_id=st.session_state.get("selected_file_id"),
                                code_kind=ps.kind if ps else None,
                                save_screenshot_to_history=bool(
                                    st.session_state.get("save_run_screenshot")
                                ),
                            )
                        )
                        st.session_state.output = result.final_output
                        st.session_state.output_narrative = build_narrative_markdown(
                            result,
                            expected_sample_output=st.session_state.get("expected_sample_output"),
                        )
                        if result.screenshot_blob:
                            st.session_state.last_thumb = result.screenshot_blob
                        else:
                            st.session_state.pop("last_thumb", None)
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                    except Exception as e:
                        st.exception(e)

            if st.session_state.get("last_thumb"):
                with st.expander("Latest run snapshot", expanded=False):
                    st.image(io.BytesIO(st.session_state.last_thumb))

    elif page == "syllabus":
        render_syllabus_tab()

    elif page == "problems":
        render_problem_library_tab(user_id)

    elif page == "dsa":
        render_dsa_tab(user_id)

    elif page == "history":
        render_history_tab(user_id)

    elif page == "analytics":
        render_analytics_tab(user_id, user.display_name)

    elif page == "mock_interview":
        render_mock_interview_tab(user_id, user.display_name)

    elif page == "settings":
        render_settings_tab(user_id)


if __name__ == "__main__":
    main()
