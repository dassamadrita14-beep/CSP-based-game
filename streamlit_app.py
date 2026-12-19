"""Streamlit interface for CSP Detective."""

import random

import streamlit as st

from game_data import BAGS, KINDS, LOCATIONS, MOTIVES, SUSPECTS
from notebook import notebook
from puzzle import make_puzzle


def start_new_game(seed=None):
    rng = random.Random(seed)
    story, clues = make_puzzle(rng)
    st.session_state.story = story
    st.session_state.clues = clues
    st.session_state.revealed = 3
    st.session_state.score = 100
    st.session_state.wrong_guesses = 0
    st.session_state.status = "active"
    st.session_state.notebook_open = False


def render_solution(story):
    culprit = story["culprit"]
    st.markdown(
        f"**{culprit}** was in the **{story[('loc', culprit)]}**, "
        f"motivated by **{story[('mot', culprit)]}**, "
        f"and carrying the **{story[('item', culprit)]}** bag."
    )
    st.table(
        [
            {
                "Suspect": suspect,
                "Location": story[("loc", suspect)],
                "Motive": story[("mot", suspect)],
                "Bag": story[("item", suspect)],
            }
            for suspect in SUSPECTS
        ]
    )


def render_notebook(clue_fns):
    deductions = notebook(clue_fns)
    st.subheader("Detective's notebook")
    st.caption("These possibilities are calculated from the clues revealed so far.")
    st.table(
        [
            {
                "Suspect": suspect,
                "Possible culprit": (
                    "Yes" if deductions[suspect]["culprit"] else "No"
                ),
                "Possible locations": ", ".join(deductions[suspect]["loc"]),
                "Possible motives": ", ".join(deductions[suspect]["mot"]),
                "Possible bags": ", ".join(deductions[suspect]["item"]),
            }
            for suspect in SUSPECTS
        ]
    )


def main():
    st.set_page_config(page_title="CSP Detective", page_icon="🕵️", layout="wide")
    st.title("CSP Detective")
    st.write(
        "Study the evidence, use the CSP-powered notebook, and identify the culprit."
    )

    if "story" not in st.session_state:
        start_new_game()

    with st.sidebar:
        st.header("Case controls")
        seed_text = st.text_input(
            "Puzzle seed (optional)",
            placeholder="Leave blank for a random case",
            help="Enter an integer to create a repeatable puzzle.",
        )
        if st.button("Start a new case", use_container_width=True):
            try:
                seed = int(seed_text) if seed_text.strip() else None
            except ValueError:
                st.error("The puzzle seed must be an integer.")
            else:
                start_new_game(seed)
                st.rerun()

        st.divider()
        st.subheader("Case file")
        st.write("**Suspects:** " + ", ".join(SUSPECTS))
        st.write("**Locations:** " + ", ".join(LOCATIONS))
        st.write("**Motives:** " + ", ".join(MOTIVES))
        st.write("**Bags:** " + ", ".join(BAGS))

    story = st.session_state.story
    clues = st.session_state.clues
    active = st.session_state.status == "active"
    stats = st.columns(3)
    stats[0].metric("Score", f"{max(st.session_state.score, 0)} / 100")
    stats[1].metric("Clues revealed", f"{st.session_state.revealed} / {len(clues)}")
    stats[2].metric("Wrong accusations", f"{st.session_state.wrong_guesses} / 3")
    st.progress(st.session_state.revealed / len(clues))

    st.subheader("Evidence")
    for index, (text, _) in enumerate(clues[: st.session_state.revealed], start=1):
        st.info(f"**Clue {index}.** {text}")

    if active:
        actions = st.columns(3)
        with actions[0]:
            if st.button(
                "Reveal next clue (-10 points)",
                disabled=st.session_state.revealed >= len(clues),
                use_container_width=True,
            ):
                st.session_state.revealed += 1
                st.session_state.score -= 10
                st.rerun()
        with actions[1]:
            if not st.session_state.notebook_open and st.button(
                "Open notebook (-5 points)", use_container_width=True
            ):
                st.session_state.notebook_open = True
                st.session_state.score -= 5
                st.rerun()
        with actions[2]:
            if st.button("Give up", use_container_width=True):
                st.session_state.status = "gave_up"
                st.rerun()

        with st.form("accusation_form"):
            accusation = st.selectbox("Who do you accuse?", SUSPECTS)
            submitted = st.form_submit_button("Submit accusation")
        if submitted:
            if accusation == story["culprit"]:
                st.session_state.status = "won"
            else:
                st.session_state.wrong_guesses += 1
                st.session_state.score -= 20
                if st.session_state.wrong_guesses >= 3:
                    st.session_state.status = "lost"
            st.rerun()

    if st.session_state.notebook_open:
        render_notebook(
            [constraint for _, constraint in clues[: st.session_state.revealed]]
        )

    status = st.session_state.status
    if status == "won":
        st.success(
            f"Correct! You solved the case with a score of "
            f"{max(st.session_state.score, 0)} / 100."
        )
    elif status == "lost":
        st.error("The culprit escaped after three incorrect accusations.")
    elif status == "gave_up":
        st.warning("Case closed. Here is what happened.")
    if status != "active":
        render_solution(story)


if __name__ == "__main__":
    main()
