# CSP-based-game
An interactive AI-based game developed using Python and Constraint Satisfaction Problem (CSP) techniques as part of a B.Tech Computer Science Engineering project.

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

Open http://localhost:8501 in your browser if Streamlit does not open it
automatically. Reveal clues, open the deduction notebook, make an accusation,
or start a new case. Leave the seed blank for a random puzzle, or enter an
integer to replay a specific puzzle.

## How to Play

1. Start a new case. The game chooses a culprit and assigns every suspect a
   location, motive, and bag.
2. Read the clues displayed on the screen. Each clue provides a constraint
   about the suspects, locations, motives, or bags.
3. Use the deduction notebook to review what the revealed clues imply.
   Not every clue reveals a complete answer directly.
4. Reveal additional clues when needed. Revealing clues lowers the available
   score, so aim to solve the case with as few clues as possible.
5. Choose a culprit, location, motive, and bag, then make an accusation.
   A wrong guess does not immediately end the case, but it reduces the score.
6. Solve all parts correctly to complete the case. Use **New Case** to restart
   with a random puzzle or enter a seed to replay a puzzle.

The implementation is split by responsibility:

- `game_data.py` contains suspects and game categories.
- `clues.py` defines clue constraints and random clue generation.
- `csp_solver.py` implements the CSP solver and uniqueness check.
- `puzzle.py` builds hidden stories and uniquely solvable clue sets.
- `notebook.py` derives and displays deductions from revealed clues.
- `game.py` contains the terminal game loop and presentation.
- `csp_detective.py` parses CLI options and remains the supported entry point.
- `streamlit_app.py` provides the interactive browser interface.
