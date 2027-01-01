"""LXIV. Dual witnesses across every future horizon and a state-aware budget code."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import ceil

from ..sixtythree.calibrationsphase import books
from ._write import emit
from .calibrationsmotion import bits, budgets, old, prev, project


@cache
def anycode(n, a, m, g):
    P = [(m ^ (1 << j)) & a for j in bits(m)]
    F = (1 << (1 << n)) - 1
    while True:

        def choose(I, G=g):
            W = 0
            for p in range(3):
                x = F
                for i in I:
                    y = 0
                    for l, q in enumerate(P):
                        if l != p:
                            y |= prev(n, a, q, n, G[i])
                    x &= y
                W |= x
            return W

        h = tuple(g[i] & choose([j for j in range(4) if j != i]) for i in range(4))
        if h == g:
            return choose(range(4))
        g = h


def local():
    data = old(64, "calibrationsmotion")["jets"]
    medals = []
    for (_, inputs, *_), (_, n, G) in zip(data, budgets()[1][:2], strict=True):
        res = []
        for pre, m in inputs:
            out = (1 << (1 << n)) - 1
            for a, g in project(pre, G):
                out &= anycode(n, a, m, g)
            res.append(out)
        medals.append(res)
    return medals


# The anchors are conjectures from the 61 and 62 endpoints, to be verified
# without assuming that two finite lengths imply all higher ones.
CASES = (
    (349, 21, 1, 0, 1435, 238, 398),
    (726, 0, 0, 2, 1435, 238, 398),
    (79, 21, 1, 0, 1227, 166, 269),
    (924, 0, 0, 2, 1820, 201, 389),
)


@cache
def rates(T, k):
    # Breakpoints on one peak axis, using single-axis minimization.
    d = {}
    for t in T:
        d[t[k]] = min(d.get(t[k], t[2]), t[2])
    return frozenset(
        {0, 5000}
        | {Q(d[i] - d[j], j - i) for i in d for j in d if j > i and d[i] > d[j]}
    )


@cache
def m(Z, u, v):
    return min(c + (x - 20) * u + (y - 20) * v for x, y, c in Z)


@cache
def proof(F, V, base, K):
    for j in (0, 1):
        if all(r[j] >= 20 for r in F + V):
            return [1, j]
    A, B = [rates(V, k) | rates(F, k) for k in (0, 1)]

    def results(cand):
        good = []
        for u, v in cand:
            if u < 0 or v < 0:
                continue
            w = m(V, u, v)
            if w < base:
                continue
            z = m(F, u, v)
            missing = base + K - z - u - v
            if missing <= 0:
                h = 1
            elif w == base:
                continue
            else:
                h = 1 + ceil(Q(missing, w - base))
            good.append((h, u, v, z, w))
        if good:
            h, u, v, z, w = min(good)
            return [h, *map(str, (u, v, z, w))]

    out = results(product(A, B))
    if out and out[0] <= 8:
        return out
    # Extra points where a slope constraint becomes an equality
    Z = {(u, Q(base - c - u * (x - 20), y - 20)) for u in A for x, y, c in V if y != 20}
    Z.update(
        (Q(base - c - v * (y - 20), x - 20), v) for v in B for x, y, c in V if x != 20
    )
    extra = results(Z)
    return min((x for x in (out, extra) if x), key=lambda x: x[0], default=None)


def win(F, D, E, b, K, early):
    if (20, 20, b) not in D:
        return None
    inform = E if early else ((0, 0, 0),)
    for count in range(4):
        for A, V, *R in product(F, inform, *[D] * count):
            x, y, c = map(sum, zip(A, V, *R, strict=True))
            n = 1 + int(early) + count
            if max(x, y) < 20 * n and c == b * n + K:
                return [A, V, R]


def run():
    work = old(55, "latebank")["fronts"]
    cases = old(53, "overlaps")["cases"]
    out = []
    for i, book, first, last, slope, low, high in CASES:
        w = work[i]
        rows = sorted(
            {
                t
                for j in (0, 1, 2)
                if (w[1] ^ w[2]) & 1 << j
                for t in books(cases[w[0]], w, j)
            }
        )
        assert len(rows) == 117
        R = []
        upper = []
        fail = []
        for b, k, F, E, D in rows:
            K = low if (b, k) == (book, first) else high
            P = proof(F, E, slope, K)
            Q = proof(F, D, slope, high)
            if not (P and Q):
                fail.append([b, k, bool(P), bool(Q)])
            R.append([b, k, F, E, D, P, Q])
            if b == book and k in (first, last):
                upper.append([k, win(F, D, E, slope, K, k == first)])
        h = max((v[0] for t in R for v in t[-2:] if v), default=1)
        print(i, upper, fail, h, flush=True)
        out.append([i, upper, fail, h, R])
    return {"ceilings": out, "adaptive": local()}


if __name__ == "__main__":
    emit(run)
