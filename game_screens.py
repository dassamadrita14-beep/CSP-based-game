"""Streamlit screen rendering for Find the Culprit."""

import random

import streamlit as st

from game_art import (
    CHAR,
    LOC_EMOJI,
    MOT_EMOJI,
    bag_img,
    char_img,
    legend_html,
    loc_tile,
)
from game_data import LOCATIONS, SUSPECTS
from game_state import (
    act_accuse,
    act_board,
    act_clue,
    act_giveup,
    go,
    reset_game,
    score_now,
    start_game,
)
from puzzle import make_puzzle


def screen_title():
    st.markdown(
        '<div class="hero"><div class="eyebrow">BLACKWOOD MANOR · CASE FILE 001</div>'
        '<div class="magnifier">🔍</div>'
        '<div class="game-title">FIND THE CULPRIT</div>'
        '<div class="tagline">A mystery puzzle solved with logic &mdash; '
        "powered by a Constraint Satisfaction solver</div></div>",
        unsafe_allow_html=True,
    )
    teaser = "".join(
        f'<span style="margin:0 8px">{char_img(name, 96)}</span>'
        for name in SUSPECTS
    )
    st.markdown(
        f'<div style="text-align:center;margin:6px 0 22px 0">{teaser}</div>',
        unsafe_allow_html=True,
    )
    _, middle, _ = st.columns([1, 1.6, 1])
    with middle:
        st.checkbox("Hard mode (no solver board)", key="hard_ui")
        st.caption("Solve the case using clues, logic, and the evidence board.")
        st.button(
            "▶  Start the game",
            key="start",
            type="primary",
            on_click=start_game,
        )


def screen_intro():
    st.markdown('<div class="h2">Meet the suspects</div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align:center">Five guests were at Blackwood Manor tonight. '
        "One of them is a thief.</p>",
        unsafe_allow_html=True,
    )
    columns = st.columns(5)
    for column, name in zip(columns, SUSPECTS):
        character = CHAR[name]
        with column:
            st.markdown(
                f'<div class="card">{char_img(name, 150)}'
                f'<div class="nm">{name}</div>'
                f'<div class="rl">{character["role"]}</div>'
                f'<div class="bio">{character["bio"]}</div></div>',
                unsafe_allow_html=True,
            )
    st.write("")
    _, middle, _ = st.columns([1, 1, 1])
    with middle:
        st.button(
            "Continue ▶",
            key="to_story",
            type="primary",
            on_click=go,
            args=("story",),
        )


def screen_story():
    st.markdown('<div class="h2">The Lost Notebook</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 2])
    with left:
        st.markdown(
            f'<div style="text-align:center">{loc_tile("Library", 260, 190)}</div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            '<div class="story">It is a stormy night at <b>Blackwood Manor</b>. '
            'At 9 p.m. the lights flicker and go out. When they return, Lord '
            "Blackwood's <b>private notebook</b> &mdash; full of secrets that many "
            'would pay dearly for &mdash; has <b>vanished from the Library</b> 📖.'
            "<br><br>Five suspects were in the house. Each was last seen in a "
            "<b>different location</b>, had a <b>different motive</b>, and carried "
            "a <b>different coloured bag</b>."
            "<br><br>You are the detective. Use the clues and your logic to "
            "<b>find the culprit</b>.</div>",
            unsafe_allow_html=True,
        )
    st.write("")
    st.markdown(
        '<div class="h2" style="font-size:26px">Case file</div>',
        unsafe_allow_html=True,
    )
    columns = st.columns(5)
    for column, location in zip(columns, LOCATIONS):
        with column:
            st.markdown(loc_tile(location, 150, 100), unsafe_allow_html=True)
    st.markdown(legend_html(), unsafe_allow_html=True)
    st.write("")
    _, middle, _ = st.columns([1, 1.2, 1])
    with middle:
        st.button(
            "🔎  Begin the investigation",
            key="begin",
            type="primary",
            on_click=go,
            args=("loading",),
        )


def screen_loading():
    st.markdown(
        '<div class="h2">Collecting evidence…</div>',
        unsafe_allow_html=True,
    )
    with st.spinner("The CSP solver is building a case with exactly one solution…"):
        story, clues = make_puzzle(random.Random())
    state = st.session_state
    state.story, state.clues = story, clues
    state.revealed, state.wrong = 3, 0
    state.board_uses, state.board, state.msg = 0, None, None
    state.result = None
    go("play")
    st.rerun()


def _chips(values, render):
    sure = " sure" if len(values) == 1 else ""
    return "".join(
        f'<span class="chip{sure}">{render(value)}</span>' for value in values
    )


def screen_play():
    state = st.session_state
    clue_count = len(state.clues)
    with st.sidebar:
        st.markdown("### 🗺️ Case legend")
        st.markdown(legend_html(), unsafe_allow_html=True)

    st.markdown(
        '<div class="h2" style="font-size:34px">🕵️ Find the Culprit</div>',
        unsafe_allow_html=True,
    )
    score_column, clues_column, attempts_column = st.columns(3)
    score_column.metric("Score", score_now())
    clues_column.metric("Clues revealed", f"{state.revealed} / {clue_count}")
    attempts_column.metric(
        "Attempts left",
        "❤️" * (3 - state.wrong) + "🖤" * state.wrong,
    )
    st.progress(state.revealed / clue_count)
    st.caption(f"Evidence collected: {state.revealed} of {clue_count} clues")

    if state.msg:
        message_type, message = state.msg
        getattr(st, message_type)(message)
        state.msg = None

    st.markdown("#### 📜 Clues")
    clue_html = ""
    for index in range(state.revealed):
        is_new = " new" if index == state.revealed - 1 and state.revealed > 3 else ""
        clue_html += (
            f'<div class="clue{is_new}"><span class="num">{index + 1}</span>'
            f"{state.clues[index][0]}</div>"
        )
    st.markdown(clue_html, unsafe_allow_html=True)

    clue_button, board_button, giveup_button = st.columns(3)
    clue_button.button(
        "＋ Reveal clue · −10",
        key="btn_clue",
        on_click=act_clue,
        disabled=state.revealed >= clue_count,
    )
    if not state.hard:
        board_button.button(
            "🧠 Solver board · −5",
            key="btn_board",
            on_click=act_board,
        )
    giveup_button.button(
        "🏳️ Give up",
        key="btn_giveup",
        on_click=act_giveup,
    )

    if state.board:
        st.markdown("#### 🧠 Solver board")
        if state.board["n"] != state.revealed:
            st.warning(
                "A new clue was revealed since the last solver run. "
                "Ask the solver again to update."
            )
        for start in range(0, len(SUSPECTS), 3):
            columns = st.columns(3)
            for column, name in zip(columns, SUSPECTS[start : start + 3]):
                row = state.board["rows"][name]
                cleared = not row["culprit"]
                status = (
                    '<span class="status-clear">✅ Cleared</span>'
                    if cleared
                    else '<span class="status-ok">❓ Suspect</span>'
                )
                body = (
                    f'{char_img(name, 110, gray=cleared)}<div class="nm">{name}</div>'
                    f"{status}<div class=\"row-label\">📍 possible locations</div>"
                    f'{_chips(row["loc"], lambda value: LOC_EMOJI[value])}'
                    '<div class="row-label">🎭 possible motives</div>'
                    f'{_chips(row["mot"], lambda value: MOT_EMOJI[value])}'
                    '<div class="row-label">👜 possible bags</div>'
                    f'{_chips(row["item"], lambda value: bag_img(value, 18))}'
                )
                with column:
                    st.markdown(
                        f'<div class="card">{body}</div>',
                        unsafe_allow_html=True,
                    )
        st.caption(
            "Green = the solver proved this is the only possibility. "
            "Hover over icons to see their names."
        )

    st.markdown("#### 👉 Who stole the notebook? Make your accusation")
    for start in range(0, len(SUSPECTS), 3):
        columns = st.columns(3)
        for column, name in zip(columns, SUSPECTS[start : start + 3]):
            with column:
                st.markdown(
                    f'<div class="card">{char_img(name, 120)}'
                    f'<div class="nm">{name}</div></div>',
                    unsafe_allow_html=True,
                )
                st.button(
                    f"Accuse {name}",
                    key=f"acc_{name}",
                    on_click=act_accuse,
                    args=(name,),
                    use_container_width=True,
                )


def screen_end():
    state = st.session_state
    story = state.story
    culprit = story["culprit"]
    result_type, _ = state.result
    if result_type == "win":
        st.markdown(
            '<div class="verdict win">🎉 CASE SOLVED! 🎉</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<p style="text-align:center;font-size:20px">Brilliant deduction! '
            f"<b>{culprit}</b> stole the notebook. Final score: "
            f"<b>{score_now()} / 100</b></p>",
            unsafe_allow_html=True,
        )
        if not state.get("celebrated"):
            st.balloons()
            state.celebrated = True
    elif result_type == "lose":
        st.markdown(
            '<div class="verdict lose">THE CULPRIT ESCAPED</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<p style="text-align:center;font-size:20px">Three wrong accusations. '
            f"It was <b>{culprit}</b> all along.</p>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="verdict lose">CASE CLOSED</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<p style="text-align:center;font-size:20px">You gave up. '
            f"The culprit was <b>{culprit}</b>.</p>",
            unsafe_allow_html=True,
        )

    location = story[("loc", culprit)]
    motive = story[("mot", culprit)]
    bag = story[("item", culprit)]
    st.markdown(
        '<div class="story" style="text-align:center">The notebook was taken by '
        f"<b>{culprit}</b>, last seen in the <b>{LOC_EMOJI[location]} {location}</b>, "
        f"driven by <b>{MOT_EMOJI[motive]} {motive}</b>, carrying the "
        f'{bag_img(bag, 22)} <b>{bag} bag</b>.</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.markdown("#### The full story")
    for start in range(0, len(SUSPECTS), 3):
        columns = st.columns(3)
        for column, name in zip(columns, SUSPECTS[start : start + 3]):
            location, motive, bag = (
                story[("loc", name)],
                story[("mot", name)],
                story[("item", name)],
            )
            border = "#ff5252" if name == culprit else None
            tag = '<div class="status-ok">🚨 CULPRIT</div>' if name == culprit else ""
            with column:
                st.markdown(
                    f'<div class="card">{char_img(name, 110, border=border)}'
                    f'<div class="nm">{name}</div>{tag}'
                    f"<div>{LOC_EMOJI[location]} {location}</div>"
                    f"<div>{MOT_EMOJI[motive]} {motive}</div>"
                    f'<div>{bag_img(bag, 20)} {bag} bag</div></div>',
                    unsafe_allow_html=True,
                )
    st.write("")
    with st.expander("Show all clues"):
        for index, (text, _) in enumerate(state.clues, 1):
            st.write(f"{index}. {text}")
    _, middle, _ = st.columns([1, 1, 1])
    with middle:
        st.button(
            "🔄 Play again",
            key="again",
            type="primary",
            on_click=reset_game,
        )


SCREENS = {
    "title": screen_title,
    "intro": screen_intro,
    "story": screen_story,
    "loading": screen_loading,
    "play": screen_play,
    "end": screen_end,
}


def render_screen(stage):
    SCREENS[stage]()
