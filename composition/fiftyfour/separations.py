"""Count shortest signed continuations by incidence, including double detections."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fortyfive.exchange import e
from .silence import SIG, atlas


def axis(a, t):
    x, y = divmod(a, 3)
    if abs(t) == 1:
        return y, ((x - t * y) % 3) * 3 + y
    return x, 3 * x + (y - t // 2 * x) % 3


def opposite(a):
    x, y = divmod(a, 3)
    return 3 * ((-x) % 3) + (-y) % 3


@cache
def step(a, t):
    p, b, z = a
    d, q = axis(p, t)
    if not d:
        return None
    return q, b + int(d == 2), (z + b * int(d == 1)) % 7


def count(indices):
    start = tuple((a, 0, 0) for a in indices)
    R = {start: (1, 0)}
    ranks = []
    for i in range(28):
        S = {}
        for key, (n, w) in R.items():
            for j, t in enumerate(SIG):
                h = tuple(step(k, t) for k in key)
                if None in h or not all(i + 1 - 21 <= b <= 7 for _, b, _ in h):
                    continue
                N, c = S.get(h, (0, 4 * w + j))
                S[h] = N + n, c
        R = S
        ranks.append(len(R))
    H = Counter()
    first = None
    for key, (n, w) in R.items():
        z = tuple(v for _, b, v in key)
        H[z] += n
        if all(z) and first is None:
            word = [SIG[(w >> (2 * j)) & 3] for j in reversed(range(28))]
            r = e.old.reading("late1", tuple(word))
            result = [i for i in range(9) if r[i] != r[i + 9]]
            assert set(indices) <= set(result) and len(result) <= 2
            first = [word, result, list(r)]
    return [
        list(indices),
        sum(n for z, n in H.items() if all(z)),
        first,
        ranks,
        [[list(k), n] for k, n in sorted(H.items())],
    ]


def check_lifts():
    A, _, I, step, way = atlas()
    # Independent check of the signed singleton counts on the original
    # table. Keep only paths with enough time left.
    G = []
    for u in I:
        R = Counter([u])
        for i in range(28):
            R = advance(R, step, way, 27 - i)
        assert all(A[s[0]][0] == -1 for s in R)
        G.append(sum(R.values()))
    return G


def advance(R, step, way, d):
    S = Counter()
    for s, n in R.items():
        for t in SIG:
            v = step(s, t)
            if len(way[v]) == d:
                S[v] += n
    return S


def run(times, inputs):
    # Opposite labels read complementary nonzero digits. Three distinct
    # projective labels leave only one line available as the zero axis.
    for i in range(1, 9):
        for t in SIG:
            h, v = axis(i, t)
            assert axis(opposite(i), t) == ((-h) % 3, opposite(v))
            if not h:
                assert i == v
    groups = [count([i]) for i in range(1, 9)]
    assert [r[1] for r in groups] == check_lifts()
    pair = [count([a, b]) for a, b in combinations(range(1, 9), 2) if b != opposite(a)]
    assert len(pair) == 24
    D = sum(r[1] for r in pair)
    U = sum(r[1] for r in groups) - 2 * D
    assert U > 0 and D == 0
    return {"singles": groups, "pairs": pair, "one": U, "two": D, "none": 4**28 - U - D}
