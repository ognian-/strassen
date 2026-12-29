"""Exact effects of separating and touching balanced patches."""

from collections import Counter
from itertools import pairwise
from math import comb

from ..fiftysix import ellipseloss as old


def forest(edges, omitted):
    v = old.totals(edges)
    a = sorted(set(v) - set(omitted))
    M = [[v[x] if x == y else -edges[x, y] for y in a] for x in a]
    last = 1
    for i, b in enumerate(M):
        t = b[i]
        assert t > 0
        for c in M[i + 1 :]:
            w = c[i]
            for j in range(i + 1, len(M)):
                u, r = divmod(c[j] * t - w * b[j], last)
                assert not r
                c[j] = u
        last = t
    return last


def block(q, k):
    x, y = q
    Z = [q]
    for _ in range(k):
        x += 1
        Z.append((x, y))
        y += 1
        Z.append((x, y))
        Z.append((x - 1, y - 1))
        Z.append((x, y))
    # Each triangle closes in place. Omit the extra inter-triangle step.
    return Counter(
        pairwise_point for i, pairwise_point in enumerate(pairwise(Z)) if i % 4 != 3
    )


def split(p, n):
    A = old.patch(p, n)
    v = old.totals(A)
    q, r = max(v), min(v)
    u, w = v[q], v[r]
    t, m, d, b = old.marked(A, q)
    z, _, e, c = old.marked(A, r)
    assert t == z == forest(A, [q])
    data = []
    for k in (0, 1, 2, 5, 11):
        B = old.translated(A, r, (q[0] + k, q[1] + k))
        if k:
            assert not (v.keys() & old.totals(B).keys()) and old.tree(A + B, q) == 0
        C = A + B + block(q, k)
        i, j, h, f = old.marked(C, q)
        base, free, repeated = old.orbit(C, q)
        assert base == f and i == t * z
        if k:
            assert (len(old.totals(C)), j, h, f, free, repeated) == (
                2 * len(v) + 2 * k - 1,
                m * m * (u + 1) * (w + 1) * 2 ** (k - 1),
                d * e * (w + 1) * 2 ** (k - 1),
                (u + 1) * b * c,
                b * c,
                False,
            )
        else:
            assert (len(old.totals(C)), j, h, f) == (
                2 * len(v) - 1,
                m * m * comb(u + w, u),
                d * e,
                b * c * comb(u + w, u),
            )
        data.append(
            [
                k,
                len(old.totals(C)),
                j // (m * m),
                h // (d * e),
                f // (b * c),
                str(free),
                repeated,
            ]
        )
    return {
        "span": p,
        "n": n,
        "tips": [u, w],
        "tree": str(t),
        "bits": [b.bit_length(), c.bit_length()],
        "contacts": data,
    }


def outside(q, k):
    x, y = q
    H = [q]
    for i, j, n in [(1, 0, k), (0, 1, k + 1), (-1, -1, k), (1, 0, 1), (-1, -1, 1)]:
        for _ in range(n):
            x, y = x + i, y + j
            H.append((x, y))
    assert H[-1] == q and len(set(H)) == len(H) - 1
    return Counter(pairwise(H))


def both(p, n):
    A = old.patch(p, n)
    v = old.totals(A)
    x, y = max(v)
    a, b = (x, y - 1), (x, y)
    assert a in v
    t, m, d, B = old.marked(A, a)
    F = forest(A, [a, b])
    assert 0 < t <= min(v[a], v[b]) * F
    data = []
    for k in (2, 4, 9):
        Y = outside(a, k)
        assert set(old.totals(Y)) & set(v) == {a, b} and not (Y.keys() & A.keys())
        r = A + Y
        T, U, D, W = old.marked(r, a)
        u, w = v[a], v[b]
        assert T == t + F == forest(r, [a])
        assert U == m * (u + 1) * (w + 1) and D * w == d * (w + 1)
        assert W * t == B * w * (u + 1) * (t + F)
        assert old.orbit(r, a) == (W, W // (u + 1), False)
        data.append([k, len(old.totals(r)), str(W), str(W // (u + 1))])
    return {
        "span": p,
        "n": n,
        "pair": [v[a], v[b]],
        "tree": str(t),
        "two_roots": str(F),
        "data": data,
    }


def run(times, inputs):
    return {
        "seams": [split(e, n) for e, n in ((2, 22), (4, 84), (6, 284))],
        "twice": [both(e, n) for e, n in ((2, 22), (4, 84), (6, 284), (8, 596))],
    }
