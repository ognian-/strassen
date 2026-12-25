"""The worst loss of every physical decision conditional on raw public information."""

from collections import Counter, defaultdict

from ..fiftythree._hub import support
from ..fiftytwo.walsh import run as census
from .common import old


def observe(hubs, I, T):
    cells = sorted({x for p, K in T for x in K})
    raw = dict(support())
    P, Q = hubs.index((1, 2)), hubs.index((0, 2))
    profiles = Counter(I.values())
    assert len(I) == 576 and len(T) == 1344
    cases = defaultdict(Counter)
    losses = Counter()
    for (p, K), F in T.items():
        w = sum((x >> 1) << (j) for j, x in enumerate(p)) + 16 * sum(
            1 << cells.index(x) for x in K
        )
        b = raw[w]
        B = [F[h] - min(F.values()) for h in hubs]
        k = Q if b else P
        z = P if b else Q
        for A, count in profiles.items():
            assert B[k] == 0
            values = tuple((a - A[k], v - B[k]) for a, v in zip(A, B, strict=True))
            assert all(y >= 0 and x + y >= 0 for x, y in values)
            cases[w][values] += count
            losses[b, *values[z]] += count
    assert set(raw) == cases.keys()
    assert [[list(s), n] for s, n in sorted(losses.items())] == old("hubs")["losses"]
    vectors = sorted(set.union(*(set(C) for C in cases.values())))
    return {
        "hubs": hubs,
        "observed": cells,
        "profiles": sorted(profiles.items()),
        "vectors": vectors,
        "losses": sorted(losses.items()),
        "rows": [
            [w, raw[w], sorted([vectors.index(v), n] for v, n in C.items())]
            for w, C in sorted(cases.items())
        ],
    }


def run(times, inputs):
    return census(times, inputs, observe)
