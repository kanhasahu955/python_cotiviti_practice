import streamlit as st
from streamlit_elements import elements, editor


def editor_component(default_code):

    with elements("editor"):

        value = editor.Monaco(

            defaultValue=default_code,

            height=540,

            language="python",

            theme="vs-dark",

            options={
                "fontSize":15,
                "minimap":{"enabled":False},
                "scrollBeyondLastLine":False,
                "automaticLayout":True,
                "padding":{"top":14}
            }

        )

    return value


def console(output):

    st.markdown('<div class="console">',unsafe_allow_html=True)

    st.code(output)

    st.markdown('</div>',unsafe_allow_html=True)


def metrics(history):

    total=len(history)

    success=len([x for x in history if x.status=="success"])

    error=len([x for x in history if x.status=="error"])

    c1,c2,c3=st.columns(3)

    c1.markdown(f'<div class="metric">Total Runs<br><h2>{total}</h2></div>',unsafe_allow_html=True)

    c2.markdown(f'<div class="metric">Success<br><h2>{success}</h2></div>',unsafe_allow_html=True)

    c3.markdown(f'<div class="metric">Errors<br><h2>{error}</h2></div>',unsafe_allow_html=True)