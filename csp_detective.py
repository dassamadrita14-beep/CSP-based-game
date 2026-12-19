#!/usr/bin/env python3
"""Command-line entry point for CSP Detective.

Run:  python csp_detective.py
      python csp_detective.py --hard
      python csp_detective.py --seed 42
"""

import argparse
import random
import sys

# Re-export the former single-file API for scripts importing csp_detective.
from clues import (
    ALL_DIFF,
    c_bag_holder_loc,
    c_bag_holder_not_culprit,
    c_culprit_bag_in,
    c_culprit_loc_in,
    c_culprit_loc_not,
    c_culprit_mot_in,
    c_culprit_mot_not,
    c_culprit_not,
    c_loc_is,
    c_loc_not,
    c_mot_holder_bag,
    c_mot_holder_loc,
    c_mot_holder_not_culprit,
    culprit_attr,
    holder,
    make_alldiff,
    random_clue,
)
from csp_solver import ALL_VARS, CSP, answer_of, has_unique_answer, initial_domains, not_answer
from game import HELP, play, print_intro, reveal
from game_data import BAGS, KINDS, KIND_NAME, LOCATIONS, MOTIVES, SUSPECTS
from notebook import notebook, show_notebook
from puzzle import generate_puzzle, make_puzzle, random_story


def main():
    parser = argparse.ArgumentParser(description="CSP Detective")
    parser.add_argument("--seed", type=int, help="seed for a reproducible puzzle")
    parser.add_argument("--hard", action="store_true", help="disable the notebook")
    args = parser.parse_args()
    rng = random.Random(args.seed)
    while True:
        play(rng, args.hard)
        try:
            again = input("Play again? (y/n) ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if again != "y":
            break
    print("Thanks for playing!")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
