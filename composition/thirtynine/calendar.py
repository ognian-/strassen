"""Isolate the value of moving just one of the two checkpoints."""

from .codes import variable
from itertools import product


def run(times, inputs):
    out = []
    for q, common, fixed in product([3, 4], [False, True], [2, 1]):
        cap, n, price, plan, cost, group = variable(q, 9, common, 15, 4, fixed)
        assert price <= plan[1][0] and len({row[fixed] for row in plan[0]}) == 1
        out.append([q, common, fixed, price, cost, plan[0], group])
    return out
