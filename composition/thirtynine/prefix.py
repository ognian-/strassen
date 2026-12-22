"""Choose the second checkpoint using the whole first emitted prefix."""

from .codes import variable
from itertools import product


def run(times, inputs):
    out = []
    for q, common, fixed in product([3, 4], [False, True], [1, 0]):
        cap, n, price, plan, cost, group = variable(q, 9, common, 15, 4, fixed, True)
        assert price <= plan[1][0]
        if fixed:
            assert len({row[1] for row in plan[0]}) == 1
        out.append([q, common, fixed, price, cost, plan[0], group])
    return out
