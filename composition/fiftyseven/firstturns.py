"""Root brackets and first integer tariff changes for physical examples."""

from itertools import pairwise

from . import _tracelimit as cl
from .raykeys import antisym, moments, r, series
from .raywalk import quote, tariffs
from .strideturns import samples

POINTS = (
    ("ABBA", 1, 1),
    ("ABBABA", 9, 2),
    ("AAABBABB", 4, 2),
    ("AABBBAAB", 4, 2),
    ("ABAABABBBA", 12, 3),
    ("BBABABBAAA", 16, 2),
)


def study(w, step, m):
    v = series(w, step)
    t = r.trace(v)
    u = series(r.star(w), step)
    a = [-x for x in v[::-1]]
    assert any(a[i:] + a[:i] == u for i in range(len(v)))
    assert r.trace(u) == {-z: c for z, c in t.items()}
    D = antisym(t)
    upper = cl.upper(D, m)
    assert upper[0] == m
    P = moments(D, 6)
    S = samples(D, r.sign(P[1]), r.sign(D[-1][1]))
    assert cl.changes(z for _, _, z in S) == m
    b = 4096
    roots = []
    for (p, q, d), (s, h, f) in pairwise(S):
        assert d and f
        if d == f:
            continue
        lo = p * b // q
        hi = s * b // h if h else 16 * b
        if lo > b:
            assert cl.evaluate(D, lo, b) == d
        assert cl.evaluate(D, hi, b) == f
        while hi - lo > 1:
            j = lo + hi >> 1
            g = cl.evaluate(D, j, b)
            assert g
            if g == d:
                lo = j
            else:
                hi = j
        roots.append([lo, hi, b, d, f])
    assert len(roots) == m
    Q = [tariffs(t, q) for q in range(2, 18)]
    row = {
        name: next((i for i, v in enumerate(Q, 2) if v[h] != v[k]), None)
        for h, k, name in ((4, 5, "actual"), (4, 6, "primitive"), (5, 6, "divide"))
    }
    return [w, step, P, upper, roots, S, Q, row, quote([(w, 0), (r.star(w), 1)])]


def run(times, inputs):
    result = []
    for w, s, m in POINTS:
        result.append(study(w, s, m))
    return result
