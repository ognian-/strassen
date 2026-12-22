"""Test all five-read multisets under two substitutions and unknown rotation."""

from ..thirtyseven.common import get, past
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
    for seq in combinations_with_replacement(menu, 5):
        lengths = sorted(map(len, seq))
        rows.append([sum(lengths), sum(lengths[:3]), *seq])
    worst = []
    for i, v in product([0, 1], product([0, 1, None], repeat=5)):
        if v.count(i) < 3:
            continue
        n = next(j for j in range(3, 6) if max(v[:j].count(t) for t in [0, 1]) >= 3)
        assert v[:n].count(i) == 3
        worst.append(n)
    return dict(
        sizes=[len(decode[a]) for a in menu],
        trials=len(rows),
        best=min(rows),
        distinct=min(t for t in rows if len(set(t[2:])) == 5),
        lengths=worst,
    )
