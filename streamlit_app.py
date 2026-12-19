"""Streamlit entry point for Find the Culprit."""

import streamlit as st

from game_screens import render_screen
from game_state import init_state
from game_theme import CSS


def main():
    st.set_page_config(
        page_title="Find the Culprit",
        page_icon="🕵️",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()
    stage = st.session_state.stage
    if stage != "end":
        st.session_state.celebrated = False
    render_screen(stage)


if __name__ == "__main__":
    main()
