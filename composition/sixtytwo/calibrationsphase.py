"""Peak-limited calendar disclosure, preserving all book ties."""

from collections import Counter
from functools import lru_cache

from ..sixtyone.calibrationsphase import INF, bm, profiles
from ._write import emit


def axes(V):
    X = bm.front((x, c) for x, y, c in V)
    Y = bm.front((y, c) for x, y, c in V)
    z = min(c for x, y, c in V)
    assert sorted((x, y, c + d - z) for x, c in X for y, d in Y) == sorted(V)
    return z, tuple((x, c - z) for x, c in X), tuple((y, c - z) for y, c in Y)


@lru_cache(1 << 15)
def chain(X, h):
    if not h:
        return ((0, 0),)
    return bm.front((x + a, c + b) for x, c in chain(X, h - 1) for a, b in X)


@lru_cache(1024)
def axis(E, D, h):
    return [
        bm.front((x + y, c + d) for x, c in chain(D, t) for y, d in chain(E, h - t))
        for t in range(1, h + 1)
    ]


def combine(A, B):
    i = j = 0
    while i < len(A) or j < len(B):
        p = min(A[i][0] if i < len(A) else INF, B[j][0] if j < len(B) else INF)
        if i < len(A) and A[i][0] == p:
            i += 1
        if j < len(B) and B[j][0] == p:
            j += 1
        if i and j:
            yield p, A[i - 1][1] + B[j - 1][1]


def test(books, h):
    steps = {}
    for b, (_, _, E, D, R) in enumerate(books):
        assert len(R) == 1
        z, X, Y = axes(E)
        w, U, V = axes(D)
        for t, (A, B) in enumerate(zip(axis(X, U, h), axis(Y, V, h), strict=True)):
            normal = (h - t - 1) * z + (t + 1) * w
            for p, v in combine(A, B):
                steps.setdefault(p, []).append((t, b, v + normal))
    mins = [INF] * h
    masks = [0] * h
    result = {}
    for p, S in sorted(steps.items()):
        for t, b, v in S:
            if v < mins[t]:
                mins[t] = v
                masks[t] = 1 << b
            elif v == mins[t]:
                masks[t] |= 1 << b
        w = mins.index(INF) if INF in mins else h
        if w < h:
            result.setdefault("waiting", p)
        if w < 2:
            continue
        if mins[0] != mins[w - 1]:
            result.setdefault("moving", p)
        cut = [k for k in range(w) if not k or masks[k] != masks[k - 1]]
        meet = masks[0]
        for j in cut:
            meet &= masks[j]
        if meet:
            continue

        def receipt(a, b, p=p, cut=cut):
            return [
                p,
                a + 1,
                b + 1,
                [[t + 1, mins[t], masks[t]] for t in cut if a <= t <= b],
            ]

        if "split" not in result:
            result["split"] = receipt(0, w - 1)
        if masks[0] & masks[w - 1] and "global" not in result:
            result["global"] = receipt(0, w - 1)
        for a in cut:
            C = masks[a]
            for b in cut:
                if b <= a:
                    continue
                C &= masks[b]
                if not C and masks[a] & masks[b] and "interval" not in result:
                    result["interval"] = receipt(a, b)
    return result


def run():
    data = []
    for h in (61, 62):
        counts = Counter()
        first = {}
        for i, books in profiles():
            W = test(books, h)
            counts.update(list(W))
            for key, proof in W.items():
                first.setdefault(key, [i, proof])
                if i in (79, 351):
                    first[f"{i}-{key}"] = proof
        data.append([h, counts, first])
    return data


if __name__ == "__main__":
    emit(run)
