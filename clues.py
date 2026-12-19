"""Constraint helpers, clue templates, and random clue generation."""

from game_data import BAGS, LOCATIONS, MOTIVES, SUSPECTS


def holder(a, kind, value):
    """Suspect who has `value` for `kind` (e.g. who carries the red bag)."""
    for suspect in SUSPECTS:
        if a.get((kind, suspect)) == value:
            return suspect
    return None


def culprit_attr(a, kind):
    culprit = a.get("culprit")
    return None if culprit is None else a.get((kind, culprit))


def make_alldiff(kind):
    def constraint(assignment):
        values = [
            assignment[(kind, suspect)]
            for suspect in SUSPECTS
            if (kind, suspect) in assignment
        ]
        return len(values) == len(set(values))

    return constraint


ALL_DIFF = [make_alldiff(kind) for kind in ("loc", "mot", "item")]


def c_loc_is(person, location):
    if location == "Secret Room":
        text = (
            f"{person} was in the Secret Room - and only {person} had access to it."
        )
    else:
        text = f"{person} was in the {location}."
    return text, lambda a: a.get(("loc", person)) in (None, location)


def c_loc_not(person, location):
    return (
        f"{person} was not in the {location}.",
        lambda a: a.get(("loc", person)) != location,
    )


def c_culprit_loc_not(location):
    return (
        f"The culprit was not in the {location}.",
        lambda a: culprit_attr(a, "loc") != location,
    )


def c_culprit_loc_in(location1, location2):
    def constraint(assignment):
        location = culprit_attr(assignment, "loc")
        return location is None or location in (location1, location2)

    return f"The culprit was in either the {location1} or the {location2}.", constraint


def c_culprit_not(person):
    return f"The culprit was not {person}.", lambda a: a.get("culprit") != person


def c_culprit_mot_not(motive):
    return (
        f"The culprit's motive was not {motive}.",
        lambda a: culprit_attr(a, "mot") != motive,
    )


def c_culprit_mot_in(motive1, motive2):
    def constraint(assignment):
        motive = culprit_attr(assignment, "mot")
        return motive is None or motive in (motive1, motive2)

    return f"The culprit's motive was either {motive1} or {motive2}.", constraint


def c_culprit_bag_in(bag1, bag2):
    def constraint(assignment):
        bag = culprit_attr(assignment, "item")
        return bag is None or bag in (bag1, bag2)

    return f"The culprit carried either the {bag1} bag or the {bag2} bag.", constraint


def c_bag_holder_not_culprit(bag):
    def constraint(assignment):
        bag_holder, culprit = holder(assignment, "item", bag), assignment.get("culprit")
        return bag_holder is None or culprit is None or bag_holder != culprit

    return f"The person carrying the {bag} bag was not the culprit.", constraint


def c_mot_holder_not_culprit(motive):
    def constraint(assignment):
        motive_holder = holder(assignment, "mot", motive)
        culprit = assignment.get("culprit")
        return motive_holder is None or culprit is None or motive_holder != culprit

    return f"The person motivated by {motive} was not the culprit.", constraint


def c_bag_holder_loc(bag, location):
    def constraint(assignment):
        bag_holder = holder(assignment, "item", bag)
        return (
            bag_holder is None
            or assignment.get(("loc", bag_holder)) in (None, location)
        )

    return f"The person carrying the {bag} bag was in the {location}.", constraint


def c_mot_holder_loc(motive, location):
    def constraint(assignment):
        motive_holder = holder(assignment, "mot", motive)
        return (
            motive_holder is None
            or assignment.get(("loc", motive_holder)) in (None, location)
        )

    return f"The person motivated by {motive} was in the {location}.", constraint


def c_mot_holder_bag(motive, bag):
    def constraint(assignment):
        motive_holder = holder(assignment, "mot", motive)
        return (
            motive_holder is None
            or assignment.get(("item", motive_holder)) in (None, bag)
        )

    return f"The person motivated by {motive} was carrying the {bag} bag.", constraint


def random_clue(rng):
    """Build one random clue (it may or may not be true of the hidden story)."""
    person = rng.choice(SUSPECTS)
    location, location2 = rng.sample(LOCATIONS, 2)
    motive, motive2 = rng.sample(MOTIVES, 2)
    bag, bag2 = rng.sample(BAGS, 2)
    options = [
        lambda: c_loc_is(person, location),
        lambda: c_loc_is(person, location),
        lambda: c_loc_not(person, location),
        lambda: c_culprit_loc_not(location),
        lambda: c_culprit_loc_not(location),
        lambda: c_culprit_loc_in(location, location2),
        lambda: c_culprit_not(person),
        lambda: c_culprit_mot_not(motive),
        lambda: c_culprit_mot_in(motive, motive2),
        lambda: c_culprit_bag_in(bag, bag2),
        lambda: c_bag_holder_not_culprit(bag),
        lambda: c_bag_holder_not_culprit(bag),
        lambda: c_mot_holder_not_culprit(motive),
        lambda: c_bag_holder_loc(bag, location),
        lambda: c_mot_holder_loc(motive, location),
        lambda: c_mot_holder_bag(motive, bag),
    ]
    return rng.choice(options)()
