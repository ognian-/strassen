"""Early suspects, late adaptive suffix, and an unavoidable queue inversion."""

from itertools import combinations

from .. import planar_pilot as planar
from ..twentysix.knots import matrix, observe, suff
from .adaptive import candidates
from .common import get
from .probes import trace


def ask(values, words=("aB", "abAA", "Abbb", "bbAb")):
    """Return fifth suffix and decoder. A sole candidate ignores the last reply."""
    q = candidates(values, tuple(map(matrix, words)), range(4))
    if not q:
        raise ValueError("outside radius")
    for w, t in suff(2):
        decoder = {observe(v, [t])[0]: v for v in q}
        if len(decoder) == len(q):
            return w, decoder
    raise AssertionError("separator missing")


def clash(panel):
    rows = planar.loop_rows(6)
    pairs = planar.edges(6)["rotation_only"]
    b = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
    graph = [[] for _ in rows]
    for x, y in sorted(pairs):
        graph[x].append(y)
        graph[y].append(x)
    s, g = 114, 68
    offers = [
        [(abs(a - c) + d - 1) // d if d else 0 for a, c, d in zip(r, rows[g], b)]
        for r in rows
    ]
    h = list(map(max, offers))
    m = 1 << 68
    hp = [max(v[j] for j in range(len(rows)) if j != 68) for v in offers]
    assert set(panel["keyed"]["minimal"]) - set(panel["pops"]["minimal"]) == {m}
    assert [h[69], h[128], hp[69], hp[128]] == [1, 2, 1, 1]
    assert {69, 128} <= set(graph[s])
    assert any(
        all(offers[69][j] for j in range(len(rows)) if t >> j & 1)
        for t in panel["pops"]["minimal"]
    )
    a, b = [trace(s, g, graph, z, -1)[1] for z in [h, hp]]
    assert a.index(69) < a.index(128) and b.index(69) > b.index(128)
    return [s, g, a, b]


def run(times, inputs):
    z = get("knots")
    data = get("adaptive", inputs)

    def pure(w):
        return matrix(
            "".join(dict(z="ababab", x="aa", X="AA", y="bb", Y="BB")[t] for t in w)
        )

    ks = [a for w, a in suff(6)]
    bad = set()
    for (i, x, y), v, w, values in z["lower"]["collisions"]:
        if i >= 248:
            continue
        assert pure(v) != pure(w)
        assert all(
            list(observe(pure(u), [ks[i], ks[x], ks[y]])) == values for u in (v, w)
        )
        bad.add((i, x, y))
    count = 0
    for i in range(52, 248):
        for t in combinations(range(8), 3):
            assert any((i, x, y) in bad for x, y in combinations(t, 2))
            count += 1
    for readings, poss, w in data["examples"].values():
        s, d = ask(readings)
        assert s == w and sorted(d.values()) == sorted(map(tuple, poss))
    return dict(
        cores=count,
        collisions=len(bad),
        early=[14, 14, 16, 16],
        queues=clash(get("probes", inputs)["joint"]),
    )
