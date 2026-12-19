"""Detective's notebook: determine what revealed clues still allow."""

from csp_solver import CSP
from game_data import KINDS, KIND_NAME, SUSPECTS


def notebook(clue_fns):
    csp = CSP(clue_fns)
    rows = {}
    for suspect in SUSPECTS:
        row = {"culprit": csp.solve({"culprit": suspect}) is not None}
        for kind, values in KINDS.items():
            row[kind] = [
                value
                for value in values
                if csp.solve({(kind, suspect): value}) is not None
            ]
        rows[suspect] = row
    return rows


def show_notebook(clue_fns):
    rows = notebook(clue_fns)
    print("\n  DETECTIVE'S NOTEBOOK (computed by the CSP solver from revealed clues)")
    print("  " + "-" * 72)
    for suspect in SUSPECTS:
        row = rows[suspect]
        mark = "possible culprit" if row["culprit"] else "CLEARED"
        print(f"  {suspect:<6} [{mark}]")
        for kind in KINDS:
            options = row[kind]
            text = (
                f"{options[0]}  (certain)"
                if len(options) == 1
                else ", ".join(options)
            )
            print(f"      {KIND_NAME[kind]:<9}: {text}")
    suspects_left = [suspect for suspect in SUSPECTS if rows[suspect]["culprit"]]
    print("  " + "-" * 72)
    if len(suspects_left) == 1:
        print(f"  Only {suspects_left[0]} can still be the culprit!")
    else:
        print(f"  Still possible culprits: {', '.join(suspects_left)}")
    print()
