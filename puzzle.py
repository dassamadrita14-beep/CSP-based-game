"""Hidden-story and uniquely solvable puzzle generation."""

import random

from clues import random_clue
from csp_solver import has_unique_answer
from game_data import KINDS, SUSPECTS


def random_story(rng):
    story = {"culprit": rng.choice(SUSPECTS)}
    for kind, values in KINDS.items():
        shuffled = values[:]
        rng.shuffle(shuffled)
        for suspect, value in zip(SUSPECTS, shuffled):
            story[(kind, suspect)] = value
    return story


def generate_puzzle(rng):
    story = random_story(rng)

    pool, seen = [], set()
    for _ in range(4000):
        text, constraint = random_clue(rng)
        if text not in seen and constraint(story):
            seen.add(text)
            pool.append((text, constraint))
        if len(pool) >= 70:
            break

    chosen = []
    for clue in pool:
        chosen.append(clue)
        if len(chosen) >= 4 and has_unique_answer([item[1] for item in chosen]):
            break
    else:
        return None

    for clue in chosen[:]:
        trial = [item for item in chosen if item is not clue]
        if len(trial) >= 4 and has_unique_answer([item[1] for item in trial]):
            chosen = trial

    rng.shuffle(chosen)
    return story, chosen


def make_puzzle(rng):
    while True:
        result = generate_puzzle(rng)
        if result:
            return result
