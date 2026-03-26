import streamlit as st
from ui.components import editor_component, console, metrics
from repositories.execution_repository import ExecutionRepository


def layout(code, output):

    history = ExecutionRepository.list_recent(20)

    st.sidebar.title("Execution History")

    metrics(history)

    for h in history[:8]:

        st.sidebar.caption(f"{h.id} • {h.status} • {h.execution_time_ms}ms")

    st.markdown("### Python Editor")

    left,right = st.columns([2,1])

    with left:

        code_value = editor_component(code)

        if code_value is None:

            code_value = code

        stdin = st.text_area("stdin",height=120)

    with right:

        st.markdown("### Console")

        console(output)

    return code_value, stdin