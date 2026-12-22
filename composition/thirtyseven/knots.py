"""Two agreeing decoded classes stop early. A disagreement needs a third."""

from .common import get, past
from itertools import product, combinations_with_replacement


def run(times, inputs):
    rotations = past(34, "knots")["rotations"]
    menu = [r[0] for r in past(35, "knots")["readers"]]
    assert len(get("knots")) == 351
    decode = {}
    for a in menu:
        d = decode[a] = {}
        for t in rotations:
            for i in [0, 1]:
                v = dict(t[i])[a]
                assert d.setdefault(v, i) == i
    rows = []
    for a, b, c in combinations_with_replacement(menu, 3):
        lengths = sorted(map(len, (a, b, c)))
        rows.append([sum(lengths), sum(lengths[:2]), a, b, c])
    worst = []
    for i, bad, sub in product([0, 1], range(-1, 3), [0, 1, None]):
        v = [sub if j == bad else i for j in range(3)]
        n = 2 if v[0] == v[1] else 3
        assert v[:n].count(i) >= 2
        worst.append(n)
    return dict(
        sizes=[len(decode[a]) for a in menu],
        trials=len(rows),
        best=min(rows),
        distinct=min(t for t in rows if len(set(t[2:])) == 3),
        lengths=worst,
    )
