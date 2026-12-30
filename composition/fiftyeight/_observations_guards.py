"""Finite strict continuation languages of drifting radial reports."""

from functools import cache
from itertools import product


@cache
def follow(a, n, x, b, K, s):
    t = 2 << n
    lo, hi = (s - K) * t, (s + K) * t
    pieces = []
    for d in range((-4 + (2 * b - 3 * a) % 4), 5, 4):
        for u, v in x:
            m = max(lo, 3 * u + 4 * d * t)
            r = min(hi, 3 * v + 4 * d * t)
            if m < r:
                pieces.append((m, r))
    return tuple(sorted(pieces))


def words(n, f, K=4, shift=0, guard=False):
    @cache
    def suffix(x, h, j):
        if not x:
            return 0
        if not j:
            return 1
        z = 0
        for b in range(4):
            if guard and (h & b & 1):
                continue
            u = follow(h, n + f - j - 1, x, b, K, shift)
            z |= suffix(u, b, j - 1) << (b * 4 ** (j - 1))
        return z

    A = {}
    for w in product(range(4), repeat=n):
        x = ((shift - K, shift + K),)
        for t in range(n - 1):
            x = follow(w[t], t, x, w[t + 1], K, shift)
            if not x:
                break
        if x:
            A[w] = suffix(x, w[-1], f)
    return A


def compare(keys, A, B):
    pairs = {}
    for w in keys:
        v = A[w]
        if v in pairs:
            u = pairs[v]
            if B[w] != B[u]:
                d = B[w] ^ B[u]
                return [u, w, v, B[u], B[w], (d & -d).bit_length() - 1]
        pairs[v] = w
    return []


def run():
    out = []
    for f in (1, 2, 3, 4):
        src = [words(4, f, *u) for u in ((4,), (4, 0, True), (5,), (4, 1), (4, -1))]
        A = src[0]
        for j, B in enumerate(src[1:], 1):
            both = sorted(A.keys() & B.keys())
            assert j != 1 or all(B[w] & ~A[w] == 0 for w in both)
            assert j != 2 or all(A[w] & ~B[w] == 0 for w in both)
            out.append(
                [
                    f,
                    j,
                    len(A),
                    len(B),
                    len(both),
                    len(set(A.values())),
                    len(set(B.values())),
                    len({(A[w], B[w]) for w in both}),
                    len({A[w] for w in both}),
                    len({B[w] for w in both}),
                    compare(both, A, B),
                    compare(both, B, A),
                ]
            )
    return out
