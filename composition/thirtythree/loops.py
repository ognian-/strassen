"""Based, cyclic and closed tests on the same integral matrices."""

from itertools import product, combinations
from ..twentysix.knots import IDENTITY, mul, inv, closure, suff


def word(w):
    g = IDENTITY
    for v in w:
        g = mul(g, (34, 21, 21, 13) if v == "g" else (97, -231, 21, -50))
    assert mul(g, inv(g)) == IDENTITY
    return g


def run(times, inputs):
    panel = [("", IDENTITY), *suff(4)]
    words = ["".join(w) for w in product("gh", repeat=5)]
    rows = {}
    for w in words:
        m = word(w)
        orbit = []
        for i in range(len(w)):
            h = word(w[:i])
            u = w[i:] + w[:i]
            assert word(u) == mul(inv(h), mul(m, h))
            orbit.append(u)
        rows[w] = [min(orbit), m, m[0] + m[3], [closure(mul(m, v)) for _, v in panel]]
    tests = []
    for i, (tag, _) in enumerate(panel):
        values = {}
        for w, (r, m, t, v) in rows.items():
            if v[i] % 2:
                values.setdefault(r, set()).add(v[i])
        pair = [values.get(w, set()) for w in ("ggghh", "gghgh")]
        tests.append(
            [
                tag,
                len(values),
                sum(len(s) == 1 for s in values.values()),
                [sorted(s) for s in pair],
                bool(all(pair) and pair[0].isdisjoint(pair[1])),
            ]
        )
    assert [abs(rows[w][2]) for w in ("ggghh", "gghgh")] == [183060817, 146001035]
    return dict(
        words=rows,
        tests=tests,
        collisions=[
            [a, b]
            for a, b in combinations(words, 2)
            if rows[a][0] != rows[b][0] and abs(rows[a][2]) == abs(rows[b][2])
        ],
    )
