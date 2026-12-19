"""Session state and player actions for the Streamlit mystery game."""

import streamlit as st

from notebook import notebook

DEFAULTS = {
    "stage": "title",
    "hard": False,
    "hard_ui": False,
    "story": None,
    "clues": None,
    "revealed": 3,
    "wrong": 0,
    "board_uses": 0,
    "board": None,
    "msg": None,
    "result": None,
}


def init_state():
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)


def go(stage):
    st.session_state.stage = stage


def start_game():
    st.session_state.hard = bool(st.session_state.get("hard_ui", False))
    go("intro")


def reset_game():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


def score_now():
    state = st.session_state
    return max(
        0,
        100
        - 10 * (state.revealed - 3)
        - 5 * state.board_uses
        - 20 * state.wrong,
    )


def act_clue():
    state = st.session_state
    if state.revealed < len(state.clues):
        state.revealed += 1


def act_board():
    state = st.session_state
    if not (state.board and state.board["n"] == state.revealed):
        state.board_uses += 1
    clue_functions = [clue[1] for clue in state.clues[: state.revealed]]
    state.board = {
        "n": state.revealed,
        "rows": notebook(clue_functions),
    }


def act_accuse(name):
    state = st.session_state
    if name == state.story["culprit"]:
        state.result = ("win", name)
        go("end")
    else:
        state.wrong += 1
        if state.wrong >= 3:
            state.result = ("lose", name)
            go("end")
        else:
            state.msg = (
                "error",
                f"❌ {name} is innocent! You have "
                f"{3 - state.wrong} attempt(s) left.",
            )


def act_giveup():
    st.session_state.result = ("giveup", None)
    go("end")
