import streamlit as st

from config.settings import settings
from database.engine import init_db

from services.execution_service import ExecutionService

from ui.theme import CUSTOM_CSS
from ui.layout import layout


DEFAULT_CODE = """
print("Hello Cotiviti")
"""


def main():

    st.set_page_config(

        page_title=settings.app_name,

        layout="wide"

    )

    st.markdown(CUSTOM_CSS,unsafe_allow_html=True)

    init_db()

    if "code" not in st.session_state:

        st.session_state.code = DEFAULT_CODE

    if "output" not in st.session_state:

        st.session_state.output = "Run code to see output"


    st.markdown(f'<div class="main-title">{settings.app_name}</div>',unsafe_allow_html=True)

    st.markdown('<div class="subtitle">Python coding workspace</div>',unsafe_allow_html=True)


    run = st.button("Run",use_container_width=True,type="primary")


    code, stdin = layout(

        st.session_state.code,

        st.session_state.output

    )


    if code is None:

        code = st.session_state.code


    st.session_state.code = code


    if run:

        service = ExecutionService()

        result = service.execute(

            code=str(code),

            stdin_input=stdin,

            title="workspace"

        )

        st.session_state.output = result["final_output"]

        st.rerun()


if __name__ == "__main__":

    main()