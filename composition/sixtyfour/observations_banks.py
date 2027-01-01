"""One independent bank with two possible early needs. Disclose one actual reply."""

from itertools import product

from ..fiftyseven.choicesbase import past
from ..sixtythree.observations_dates import calendars, deadline, dual
from ._write import emit


def banks(h, n):
    return [[(2, -1, h), (h, -1, -1)] + [(-1, h, h)] * n, [(h, -1, 3), (-1, h, 3)]]


def run():
    T = []
    for n, h in product((1, 2), range(5, 8)):
        V = banks(h, n)
        calendars_list = calendars(V, h)
        R = deadline(V, h)
        if R:
            assert max(map(len, R)) <= h
        T.append([n, h, len(calendars_list), [], R])
        if calendars_list:
            T[-1][3] = calendars_list[0]
    assert [t[2] for t in T] == [0, 4, 15, 0, 0, 10]
    paid = [
        [n, m, h, dual(n, m, h, True), dual(n, m, h, False)]
        for n, m in ((2, 2), (4, 2))
        for h in (5, 6)
    ]
    assert paid == past(63, "observations_dates")["pooled"]
    return {"unpooled": T, "pooled": paid}


if __name__ == "__main__":
    emit(run)
