"""Finite common-word menus. A separate panel checks closure, including all continuations."""

from ._menus import Planner, record
from .splitmixtures import CASES

KINDS = {
    "origin": (False, "origin", False),
    "origin_first": (False, "origin", True),
    "physical": (False, "physical", False),
    "physical_first": (False, "physical", True),
    "physical_subset": (True, "physical", False),
    "subset": (True, "free", False),
    "subset_first": (True, "free", True),
}


def row(name):
    c = tuple(map(int, name))
    P = [Planner(c, i) for i in (0, 1)]
    return {k: record(P[int(s)].solve(g, f)) for k, (s, g, f) in KINDS.items()}


def load(c, key, data):
    skip, _goal, first = KINDS[key]
    p = Planner(c, skip)
    return p, [
        [p.replay(x, steps, z, first) for steps, z in L]
        for x, L in enumerate(data[key])
    ]


def run(times, inputs):
    return {C: row(C) for C in CASES}
