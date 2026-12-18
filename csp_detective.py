#!/usr/bin/env python3
"""
CSP Detective - a murder-mystery deduction game powered by a Constraint
Satisfaction Problem (CSP) solver.

No game engine or third-party library is needed: pure Python 3.8+ standard
library, played in the terminal.

CSP model
---------
Variables : culprit
            loc[s]   - where suspect s was       (one variable per suspect)
            mot[s]   - suspect s's motive        (one variable per suspect)
            item[s]  - the bag suspect s carried (one variable per suspect)
Domains   : culprit -> 5 suspects; loc -> 5 locations;
            mot -> 5 motives;      item -> 5 bags
Constraints:
            * all-different on locations, motives and bags
            * every clue the game reveals is one more constraint

The solver (backtracking search + forward checking) is used for two things:
  1. Generating a puzzle whose clues have exactly ONE possible answer.
  2. The in-game "notebook", which shows what the clues logically rule out.

Run:  python csp_detective.py            (normal game)
      python csp_detective.py --hard     (notebook disabled)
      python csp_detective.py --seed 42  (reproducible puzzle)
"""

import argparse
import random
import sys

SUSPECTS = ["Alice", "Bob", "Carol", "David", "Eve"]
LOCATIONS = ["Library", "Garden", "Kitchen", "Ballroom", "Secret Room"]
MOTIVES = ["Revenge", "Greed", "Jealousy", "Blackmail", "Power"]
BAGS = ["red", "blue", "green", "black", "yellow"]

KINDS = {"loc": LOCATIONS, "mot": MOTIVES, "item": BAGS}
KIND_NAME = {"loc": "location", "mot": "motive", "item": "bag"}


# ---------------------------------------------------------------------------
# Helpers for evaluating constraints on PARTIAL assignments.
# A constraint is a function(assignment) -> bool. It returns False only when
# the assignment (so far) already violates it; if it can't tell yet, True.
# ---------------------------------------------------------------------------
def holder(a, kind, value):
    """Suspect who has `value` for `kind` (e.g. who carries the red bag)."""
    for s in SUSPECTS:
        if a.get((kind, s)) == value:
            return s
    return None


def culprit_attr(a, kind):
    c = a.get("culprit")
    return None if c is None else a.get((kind, c))


def make_alldiff(kind):
    def f(a):
        vals = [a[(kind, s)] for s in SUSPECTS if (kind, s) in a]
        return len(vals) == len(set(vals))
    return f


ALL_DIFF = [make_alldiff(k) for k in KINDS]


# ---------------------------------------------------------------------------
# Clue templates. Each returns (text, constraint_function).
# ---------------------------------------------------------------------------
def c_loc_is(p, l):
    if l == "Secret Room":
        text = f"{p} was in the Secret Room - and only {p} had access to it."
    else:
        text = f"{p} was in the {l}."
    return text, lambda a: a.get(("loc", p)) in (None, l)


def c_loc_not(p, l):
    return f"{p} was not in the {l}.", lambda a: a.get(("loc", p)) != l


def c_culprit_loc_not(l):
    return (f"The culprit was not in the {l}.",
            lambda a: culprit_attr(a, "loc") != l)


def c_culprit_loc_in(l1, l2):
    def f(a):
        l = culprit_attr(a, "loc")
        return l is None or l in (l1, l2)
    return f"The culprit was in either the {l1} or the {l2}.", f


def c_culprit_not(p):
    return f"The culprit was not {p}.", lambda a: a.get("culprit") != p


def c_culprit_mot_not(m):
    return (f"The culprit's motive was not {m}.",
            lambda a: culprit_attr(a, "mot") != m)


def c_culprit_mot_in(m1, m2):
    def f(a):
        m = culprit_attr(a, "mot")
        return m is None or m in (m1, m2)
    return f"The culprit's motive was either {m1} or {m2}.", f


def c_culprit_bag_in(b1, b2):
    def f(a):
        b = culprit_attr(a, "item")
        return b is None or b in (b1, b2)
    return f"The culprit carried either the {b1} bag or the {b2} bag.", f


def c_bag_holder_not_culprit(b):
    def f(a):
        h, c = holder(a, "item", b), a.get("culprit")
        return h is None or c is None or h != c
    return f"The person carrying the {b} bag was not the culprit.", f


def c_mot_holder_not_culprit(m):
    def f(a):
        h, c = holder(a, "mot", m), a.get("culprit")
        return h is None or c is None or h != c
    return f"The person motivated by {m} was not the culprit.", f


def c_bag_holder_loc(b, l):
    def f(a):
        h = holder(a, "item", b)
        return h is None or a.get(("loc", h)) in (None, l)
    return f"The person carrying the {b} bag was in the {l}.", f


def c_mot_holder_loc(m, l):
    def f(a):
        h = holder(a, "mot", m)
        return h is None or a.get(("loc", h)) in (None, l)
    return f"The person motivated by {m} was in the {l}.", f


def c_mot_holder_bag(m, b):
    def f(a):
        h = holder(a, "mot", m)
        return h is None or a.get(("item", h)) in (None, b)
    return f"The person motivated by {m} was carrying the {b} bag.", f


def random_clue(rng):
    """Build one random clue (it may or may not be true of the hidden story)."""
    p = rng.choice(SUSPECTS)
    l, l2 = rng.sample(LOCATIONS, 2)
    m, m2 = rng.sample(MOTIVES, 2)
    b, b2 = rng.sample(BAGS, 2)
    options = [
        lambda: c_loc_is(p, l), lambda: c_loc_is(p, l),
        lambda: c_loc_not(p, l),
        lambda: c_culprit_loc_not(l), lambda: c_culprit_loc_not(l),
        lambda: c_culprit_loc_in(l, l2),
        lambda: c_culprit_not(p),
        lambda: c_culprit_mot_not(m),
        lambda: c_culprit_mot_in(m, m2),
        lambda: c_culprit_bag_in(b, b2),
        lambda: c_bag_holder_not_culprit(b), lambda: c_bag_holder_not_culprit(b),
        lambda: c_mot_holder_not_culprit(m),
        lambda: c_bag_holder_loc(b, l),
        lambda: c_mot_holder_loc(m, l),
        lambda: c_mot_holder_bag(m, b),
    ]
    return rng.choice(options)()


# ---------------------------------------------------------------------------
# The CSP solver: backtracking search + forward checking
# ---------------------------------------------------------------------------
ALL_VARS = ["culprit"] + [(k, s) for k in KINDS for s in SUSPECTS]


def initial_domains():
    d = {"culprit": list(SUSPECTS)}
    for k, values in KINDS.items():
        for s in SUSPECTS:
            d[(k, s)] = list(values)
    return d


def answer_of(sol):
    c = sol["culprit"]
    return c, sol[("loc", c)], sol[("mot", c)]


def not_answer(ans):
    """Constraint: the (culprit, location, motive) answer must differ from ans."""
    c0, l0, m0 = ans

    def f(a):
        c = a.get("culprit")
        if c != c0:
            return True
        l, m = a.get(("loc", c)), a.get(("mot", c))
        if l is None or m is None:
            return True
        return not (l == l0 and m == m0)
    return f


class CSP:
    def __init__(self, clue_fns, extra=()):
        self.cons = ALL_DIFF + list(clue_fns) + list(extra)

    def _ok(self, a):
        return all(c(a) for c in self.cons)

    def _forward_check(self, a, domains):
        """Drop values that would immediately violate a constraint."""
        new = {}
        for v, dom in domains.items():
            if v in a:
                continue
            keep = []
            for x in dom:
                a[v] = x
                if self._ok(a):
                    keep.append(x)
                del a[v]
            if not keep:
                return None
            new[v] = keep
        return new

    def _pick(self, a, domains):
        if "culprit" not in a:
            return "culprit"
        c = a["culprit"]
        for key in (("loc", c), ("mot", c)):
            if key not in a:
                return key
        return min(domains, key=lambda v: len(domains[v]))

    def solve(self, fixed=None):
        """Return one solution (dict) or None if the constraints are unsatisfiable."""
        domains = initial_domains()
        for v, x in (fixed or {}).items():
            domains[v] = [x]
        domains = self._forward_check({}, domains)
        if domains is None:
            return None
        return self._search({}, domains)

    def _search(self, a, domains):
        if not domains:
            return dict(a)
        v = self._pick(a, domains)
        for x in domains[v]:
            a[v] = x
            if self._ok(a):
                rest = {k: d for k, d in domains.items() if k != v}
                rest = self._forward_check(a, rest)
                if rest is not None:
                    sol = self._search(a, rest)
                    if sol is not None:
                        return sol
            del a[v]
        return None


def has_unique_answer(clue_fns):
    """True if all solutions agree on (culprit, culprit's location, culprit's motive)."""
    sol = CSP(clue_fns).solve()
    if sol is None:
        return False
    other = CSP(clue_fns, extra=[not_answer(answer_of(sol))]).solve()
    return other is None


# ---------------------------------------------------------------------------
# Puzzle generation
# ---------------------------------------------------------------------------
def random_story(rng):
    story = {"culprit": rng.choice(SUSPECTS)}
    for kind, values in KINDS.items():
        shuffled = values[:]
        rng.shuffle(shuffled)
        for s, v in zip(SUSPECTS, shuffled):
            story[(kind, s)] = v
    return story


def generate_puzzle(rng):
    story = random_story(rng)

    # 1) Pool of clues that are TRUE in the hidden story.
    pool, seen = [], set()
    for _ in range(4000):
        text, fn = random_clue(rng)
        if text not in seen and fn(story):
            seen.add(text)
            pool.append((text, fn))
        if len(pool) >= 70:
            break

    # 2) Add clues until the answer is unique.
    chosen = []
    for clue in pool:
        chosen.append(clue)
        if len(chosen) >= 4 and has_unique_answer([c[1] for c in chosen]):
            break
    else:
        return None  # unlucky pool, caller retries

    # 3) Remove redundant clues so every clue matters.
    for clue in chosen[:]:
        trial = [c for c in chosen if c is not clue]
        if len(trial) >= 4 and has_unique_answer([c[1] for c in trial]):
            chosen = trial

    rng.shuffle(chosen)
    return story, chosen


def make_puzzle(rng):
    while True:
        result = generate_puzzle(rng)
        if result:
            return result


# ---------------------------------------------------------------------------
# Detective's notebook: what do the revealed clues still allow?
# ---------------------------------------------------------------------------
def notebook(clue_fns):
    csp = CSP(clue_fns)
    rows = {}
    for s in SUSPECTS:
        row = {"culprit": csp.solve({"culprit": s}) is not None}
        for kind, values in KINDS.items():
            row[kind] = [v for v in values if csp.solve({(kind, s): v}) is not None]
        rows[s] = row
    return rows


def show_notebook(clue_fns):
    rows = notebook(clue_fns)
    print("\n  DETECTIVE'S NOTEBOOK (computed by the CSP solver from revealed clues)")
    print("  " + "-" * 72)
    for s in SUSPECTS:
        r = rows[s]
        mark = "possible culprit" if r["culprit"] else "CLEARED"
        print(f"  {s:<6} [{mark}]")
        for kind in KINDS:
            opts = r[kind]
            txt = f"{opts[0]}  (certain)" if len(opts) == 1 else ", ".join(opts)
            print(f"      {KIND_NAME[kind]:<9}: {txt}")
    suspects_left = [s for s in SUSPECTS if rows[s]["culprit"]]
    print("  " + "-" * 72)
    if len(suspects_left) == 1:
        print(f"  Only {suspects_left[0]} can still be the culprit!")
    else:
        print(f"  Still possible culprits: {', '.join(suspects_left)}")
    print()


# ---------------------------------------------------------------------------
# Game loop
# ---------------------------------------------------------------------------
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
    c = story["culprit"]
    print(f"\n  It was {c}, in the {story[('loc', c)]}, driven by {story[('mot', c)]},"
          f" carrying the {story[('item', c)]} bag.")
    print("\n  Full story:")
    for s in SUSPECTS:
        print(f"    {s:<6} {story[('loc', s)]:<12} {story[('mot', s)]:<10} "
              f"{story[('item', s)]} bag")
    print()


def play(rng, hard):
    story, clues = make_puzzle(rng)
    revealed = 3
    score, wrong, max_wrong = 100, 0, 3
    print_intro()
    print("  The first clues:")
    for i in range(revealed):
        print(f"    {i + 1}. {clues[i][0]}")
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
        cmd, _, arg = line.partition(" ")
        cmd, arg = cmd.lower(), arg.strip()

        if cmd in ("quit", "exit", "q"):
            return
        elif cmd == "help":
            print(HELP)
        elif cmd == "suspects":
            print("  Suspects :", ", ".join(SUSPECTS))
            print("  Locations:", ", ".join(LOCATIONS))
            print("  Motives  :", ", ".join(MOTIVES))
            print("  Bags     :", ", ".join(BAGS))
        elif cmd == "clues":
            for i in range(revealed):
                print(f"    {i + 1}. {clues[i][0]}")
        elif cmd == "clue":
            if revealed >= len(clues):
                print("  No more clues - the evidence is complete!")
            else:
                revealed += 1
                score -= 10
                print(f"    {revealed}. {clues[revealed - 1][0]}")
        elif cmd == "notebook":
            if hard:
                print("  The notebook is disabled in --hard mode.")
            else:
                score -= 5
                show_notebook([c[1] for c in clues[:revealed]])
        elif cmd == "accuse":
            name = next((s for s in SUSPECTS if s.lower() == arg.lower()), None)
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
        elif cmd == "giveup":
            reveal(story)
            return
        else:
            print("  Unknown command. Type 'help'.")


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
