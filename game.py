"""Terminal interface and game loop."""

from notebook import show_notebook
from puzzle import make_puzzle
from game_data import BAGS, LOCATIONS, MOTIVES, SUSPECTS

HELP = """
  Commands
    clue            reveal the next clue            (-10 points)
    clues           list the clues revealed so far
    notebook        show what the CSP solver deduced (-5 points, off in --hard)
    accuse NAME     make your final accusation      (wrong guess: -20 points)
    suspects        list suspects, locations, motives and bags
    giveup          reveal the solution
    help / quit
"""


def print_intro():
    print("=" * 74)
    print("  CSP DETECTIVE")
    print("=" * 74)
    print("  A crime has been committed at Blackwood Manor tonight.")
    print("  Each of the five suspects was in a DIFFERENT location, had a DIFFERENT")
    print("  motive, and carried a DIFFERENT coloured bag.")
    print()
    print("  Suspects : " + ", ".join(SUSPECTS))
    print("  Locations: " + ", ".join(LOCATIONS))
    print("  Motives  : " + ", ".join(MOTIVES))
    print("  Bags     : " + ", ".join(BAGS))
    print("  Use the clues to find the culprit. Type 'help' for commands.")
    print()


def reveal(story):
    culprit = story["culprit"]
    print(
        f"\n  It was {culprit}, in the {story[('loc', culprit)]}, "
        f"driven by {story[('mot', culprit)]},"
        f" carrying the {story[('item', culprit)]} bag."
    )
    print("\n  Full story:")
    for suspect in SUSPECTS:
        print(
            f"    {suspect:<6} {story[('loc', suspect)]:<12} "
            f"{story[('mot', suspect)]:<10} {story[('item', suspect)]} bag"
        )
    print()


def play(rng, hard):
    story, clues = make_puzzle(rng)
    revealed = 3
    score, wrong, max_wrong = 100, 0, 3
    print_intro()
    print("  The first clues:")
    for index in range(revealed):
        print(f"    {index + 1}. {clues[index][0]}")
    print(f"  (There are {len(clues)} clues in total.)")
    print(HELP)

    while True:
        try:
            line = input("detective> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not line:
            continue
        command, _, argument = line.partition(" ")
        command, argument = command.lower(), argument.strip()

        if command in ("quit", "exit", "q"):
            return
        if command == "help":
            print(HELP)
        elif command == "suspects":
            print("  Suspects :", ", ".join(SUSPECTS))
            print("  Locations:", ", ".join(LOCATIONS))
            print("  Motives  :", ", ".join(MOTIVES))
            print("  Bags     :", ", ".join(BAGS))
        elif command == "clues":
            for index in range(revealed):
                print(f"    {index + 1}. {clues[index][0]}")
        elif command == "clue":
            if revealed >= len(clues):
                print("  No more clues - the evidence is complete!")
            else:
                revealed += 1
                score -= 10
                print(f"    {revealed}. {clues[revealed - 1][0]}")
        elif command == "notebook":
            if hard:
                print("  The notebook is disabled in --hard mode.")
            else:
                score -= 5
                show_notebook([clue[1] for clue in clues[:revealed]])
        elif command == "accuse":
            name = next(
                (suspect for suspect in SUSPECTS if suspect.lower() == argument.lower()),
                None,
            )
            if not name:
                print(f"  Unknown suspect. Choose from: {', '.join(SUSPECTS)}")
            elif name == story["culprit"]:
                print(f"\n  *** CORRECT! {name} is the culprit! ***")
                reveal(story)
                print(f"  Final score: {max(score, 0)} / 100")
                return
            else:
                wrong += 1
                score -= 20
                if wrong >= max_wrong:
                    print(f"\n  Wrong again. {name} is innocent and the culprit escapes!")
                    reveal(story)
                    print("  GAME OVER")
                    return
                print(f"  Wrong! {name} is innocent. ({max_wrong - wrong} attempts left)")
        elif command == "giveup":
            reveal(story)
            return
        elif command != "help":
            print("  Unknown command. Type 'help'.")
