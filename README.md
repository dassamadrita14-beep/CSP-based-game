# CSP-based-game

An interactive mystery game developed in Python using Constraint Satisfaction
Problem (CSP) techniques.

## Run

### Terminal game

Run the game from the project directory:

```text
python csp_detective.py
python csp_detective.py --hard
python csp_detective.py --seed 42
```

The default command starts a random puzzle. Use `--hard` for a harder puzzle,
or `--seed <number>` to replay the same puzzle.

### Interactive web app

From the project directory, install the dependencies and start Streamlit:

```text
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The browser app opens at http://localhost:8501. It presents the story, suspects,
clues, an optional CSP solver board, and an accusation screen.

## How to Play

1. Select **Start the game**, meet the suspects, and read the case story.
2. Reveal clues and use them to work out who stole the notebook.
3. Optionally ask the CSP solver to show which suspects and attributes remain
   possible. Each solver-board request costs points. Hard mode disables it.
4. Make an accusation. A wrong accusation costs points; three wrong attempts
   end the case.
5. Reveal the solution at the end, then choose **Play again** for another case.

The implementation is split by responsibility:

- `game_data.py`, `clues.py`, `csp_solver.py`, and `puzzle.py` define the
  suspects, constraints, solver, and unique puzzle generator.
- `game_art.py` creates the character portraits, item icons, and location art.
  Custom images can be placed in an `images/` folder beside the Python files.
- `game_theme.py` contains the Streamlit styling.
- `game_state.py` manages the web game's session and player actions.
- `game_screens.py` renders each screen in the web game.
- `streamlit_app.py` is the Streamlit entry point.
- `game.py` and `csp_detective.py` provide the terminal game.
