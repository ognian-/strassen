"""Control projected intersections and which coordinates can be cancelled."""

from itertools import combinations_with_replacement
from math import comb

from ..sixtyone.traces import echelon, finite_block, scrolls
from ..sixtyone.traces_paired import SLOTS, unit_rank
from ._write import emit


def check():
    shifts = [scrolls(i) for i in range(2)]
    out = []
    for i in range(2):
        for j in range(2):
            for k in range(1, 11):
                if (i, j) != (0, 0) and k not in {
                    2 * (a - b) % 11 for a, _ in SLOTS for b, _ in SLOTS
                }:
                    continue
                block = finite_block(shifts[i][0] + shifts[j][k], 9)
                unit = [
                    unit_rank(block, [int(q == r) for q in range(5)]) for r in range(5)
                ]
                if min(unit) != 9:
                    M = block[1][4]
                    A = M
                    for _ in range(8):
                        A = [
                            [
                                sum(a * b for a, b in zip(row, col)) % 331
                                for col in zip(*M)
                            ]
                            for row in A
                        ]
                    out.append(
                        [i, j, k, unit, len(echelon([dict(enumerate(t)) for t in A]))]
                    )
    return out


def controls():
    return [
        [
            min(any(q.get((i, i)) for q in scrolls(s)[0]) for i in range(5)),
            len([j for j, k in SLOTS if k == s]),
        ]
        for s in range(2)
    ]


def quota():
    n = 0
    for m in combinations_with_replacement(range(5), 12):
        if all(2 * m.count(i) + m.count((i - 1) % 5) >= 2 for i in range(5)):
            n += 1
    assert n == 1110
    # Degree 26 after removing the quota. Cost of one linear mode is one
    # additional coefficient unknown in a comparison of the two slot matrices.
    return {"terms": n, "target": 27 * 40, "degree_nine": comb(13, 4)}


def run():
    return {"nonunits": check(), "controls": controls(), "quotas": quota()}


if __name__ == "__main__":
    emit(run)
