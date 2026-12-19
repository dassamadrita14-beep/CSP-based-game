"""Backtracking CSP solver with forward checking."""

from clues import ALL_DIFF
from game_data import KINDS, SUSPECTS

ALL_VARS = ["culprit"] + [
    (kind, suspect) for kind in KINDS for suspect in SUSPECTS
]


def initial_domains():
    domains = {"culprit": list(SUSPECTS)}
    for kind, values in KINDS.items():
        for suspect in SUSPECTS:
            domains[(kind, suspect)] = list(values)
    return domains


def answer_of(solution):
    culprit = solution["culprit"]
    return culprit, solution[("loc", culprit)], solution[("mot", culprit)]


def not_answer(answer):
    """Constraint: the (culprit, location, motive) answer must differ from answer."""
    culprit0, location0, motive0 = answer

    def constraint(assignment):
        culprit = assignment.get("culprit")
        if culprit != culprit0:
            return True
        location = assignment.get(("loc", culprit))
        motive = assignment.get(("mot", culprit))
        if location is None or motive is None:
            return True
        return not (location == location0 and motive == motive0)

    return constraint


class CSP:
    def __init__(self, clue_fns, extra=()):
        self.cons = ALL_DIFF + list(clue_fns) + list(extra)

    def _ok(self, assignment):
        return all(constraint(assignment) for constraint in self.cons)

    def _forward_check(self, assignment, domains):
        """Drop values that would immediately violate a constraint."""
        new_domains = {}
        for variable, domain in domains.items():
            if variable in assignment:
                continue
            keep = []
            for value in domain:
                assignment[variable] = value
                if self._ok(assignment):
                    keep.append(value)
                del assignment[variable]
            if not keep:
                return None
            new_domains[variable] = keep
        return new_domains

    def _pick(self, assignment, domains):
        if "culprit" not in assignment:
            return "culprit"
        culprit = assignment["culprit"]
        for key in (("loc", culprit), ("mot", culprit)):
            if key not in assignment:
                return key
        return min(domains, key=lambda variable: len(domains[variable]))

    def solve(self, fixed=None):
        """Return one solution (dict) or None if the constraints are unsatisfiable."""
        domains = initial_domains()
        for variable, value in (fixed or {}).items():
            domains[variable] = [value]
        domains = self._forward_check({}, domains)
        if domains is None:
            return None
        return self._search({}, domains)

    def _search(self, assignment, domains):
        if not domains:
            return dict(assignment)
        variable = self._pick(assignment, domains)
        for value in domains[variable]:
            assignment[variable] = value
            if self._ok(assignment):
                remaining = {
                    key: domain
                    for key, domain in domains.items()
                    if key != variable
                }
                remaining = self._forward_check(assignment, remaining)
                if remaining is not None:
                    solution = self._search(assignment, remaining)
                    if solution is not None:
                        return solution
            del assignment[variable]
        return None


def has_unique_answer(clue_fns):
    """True if all solutions agree on culprit, culprit's location, and motive."""
    solution = CSP(clue_fns).solve()
    if solution is None:
        return False
    alternative = CSP(
        clue_fns, extra=[not_answer(answer_of(solution))]
    ).solve()
    return alternative is None
