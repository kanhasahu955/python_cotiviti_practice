import streamlit as st

from ui.components import console, editor_component


def render_editor_panels(
    code: str,
    output: str,
    *,
    language: str = "python",
    editor_key: str = "ace_main",
    output_narrative: str | None = None,
) -> tuple[str, str]:
    """
    Editor + output side by side (equal visual weight), stdin below full width.
    Maximize editor hides the output column for that view (session toggle).
    """
    if "editor_maximized" not in st.session_state:
        st.session_state.editor_maximized = False

    st.session_state.editor_maximized = st.checkbox(
        "Maximize editor (full width code; output below)",
        value=st.session_state.editor_maximized,
        help="Taller layout for longer scripts.",
    )
    editor_h = 900 if st.session_state.editor_maximized else 640

    st.markdown(
        '<p class="panel-head-txt" style="margin-bottom:0.5rem">Editor</p>',
        unsafe_allow_html=True,
    )

    if st.session_state.editor_maximized:
        code_value = editor_component(
            code,
            language=language,
            editor_key=editor_key,
            height=editor_h,
        )
        console(output, narrative_md=output_narrative)
    else:
        left, right = st.columns([1.05, 1], gap="medium")
        with left:
            code_value = editor_component(
                code,
                language=language,
                editor_key=editor_key,
                height=editor_h,
            )
        with right:
            console(output, narrative_md=output_narrative)

    st.markdown('<p class="field-hint">Standard input (stdin)</p>', unsafe_allow_html=True)
    stdin = st.text_area(
        "stdin",
        label_visibility="collapsed",
        height=88,
        placeholder="Optional stdin for your program…",
        key="stdin_area",
    )

    return code_value, stdin
