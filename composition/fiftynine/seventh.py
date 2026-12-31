"""Return the live six-cell weights to every original address and every extra pair."""

import json
from collections import Counter
from itertools import permutations

from sympy import sqrt, sympify

from ..fiftyseven._magnitudes import cells, signed_panels
from ._addresses6 import convert, coordinates, reopen, transport
from ._realpairs import field
from .pentagon import H, pairs

REQUIRES = ("six", "sixlift")


def rank(M):
    r = []
    for a in M:
        a = list(a)
        for i, b in r:
            if a[i]:
                a = [x - a[i] * y for x, y in zip(a, b, strict=True)]
        if any(a):
            k = next(i for i, x in enumerate(a) if x)
            r.append((k, [v / a[k] for v in a]))
    return len(r)


def enrich(w, X, scale, new):
    C = cells(4, w)[1]
    anchor = next((i, j) for (i, j), e in C.items() if e[3])
    L = [divmod(t, 16) for t in w] + list(new)
    Y = X[:]
    for i, Z in enumerate(new):
        V, F, G = signed_panels(
            range(4) if i else range(4, 8), X, anchor if i else anchor[::-1], w
        )
        x, y = Z
        v = next(([f[x], f[y]] for f in F if f[x] or f[y]), None)
        if not v:
            v = next([a[y], -a[x]] for a in V if a[x] or a[y])
        z = 4 * scale / (v[0] * G[x] + v[1] * G[y])
        Y.append([z * b for b in v])
    I = list(range(4)) + [8]
    J = list(range(4, 8)) + [9]
    basis = []
    for U, W, key in ((I, J, anchor[::-1]), (J, I, anchor)):
        rem = sorted(set(range(16)) - {t for i in U for t in L[i]})
        V, F, G = signed_panels(W, Y, key, [16 * x + y for x, y in L])
        D, E = ([[f[x] for x in rem] for f in panel] for panel in [V, F])
        assert all(
            not sum(a * b for a, b in zip(u, v, strict=True)) for u in D for v in E
        )
        h = [x for x in rem if all(not f[x] for f in F)]
        assert len(h) == 1 and rank(D) == rank(E) == 2
        basis.append((h[0], [t ^ h[0] for t in rem if t != h[0]]))
    U, V = ({x: y for k in s for x, y in zip(L[k], Y[k], strict=True)} for s in (I, J))
    return U, V, basis


def normal(w, X, scale, new):
    U, V, [(x, R), (y, S)] = enrich(w, X, scale, new)
    left = {i ^ x: q * H(i, y) for i, q in U.items()}
    right = {j ^ y: q * H(x, j ^ y) for j, q in V.items()}
    K = field()
    choices = [K.from_sympy((1 + s * sqrt(5)) / 2) for s in (1, -1)]
    compatible = []
    for P in permutations(R):
        if not all(t in left for pair in pairs(P) for t in pair):
            continue
        signs = {tuple(H(i, j) for i in P): j for j in S}
        Q = tuple(
            signs.get(tuple(1 - 2 * int((j - 2 * i) % 5 in (0, 1)) for i in range(5)))
            for j in range(5)
        )
        if None in Q or not all(t in right for pair in pairs(Q) for t in pair):
            continue
        for seq, k, f in ((P, (0, 1, 2, 3, 8), x), (Q, (4, 5, 6, 7, 9), y)):
            if {tuple(sorted(v)) for v in pairs(seq)} != {
                tuple(
                    sorted(q ^ f for q in (divmod(w[i], 16) if i < 8 else new[i - 8]))
                )
                for i in k
            }:
                break
        else:
            a = left[pairs(P)[0][0]]
            b = right[pairs(Q)[0][0]]
            t = left[pairs(P)[0][1]] / a
            if t not in choices:
                continue
            assert -a * b * t == 4 * scale
            assert all((left[i], left[j]) == (a, a * t) for i, j in pairs(P))
            assert all((right[i], right[j]) == (b, -b * t) for i, j in pairs(Q))
            compatible.append([P, Q, choices.index(t)])
    assert compatible
    return [x, y, len(compatible), min(compatible)]


def run(times=None, inputs=None):
    panels, lifts = (
        json.loads((inputs / f"{key}.json").read_text()) for key in ("six", "sixlift")
    )
    out = []
    for A, B in zip(panels, lifts, strict=True):
        n = A["n"]
        assert n == B["n"]
        live = []
        summary = Counter()
        totals = Counter()
        for i, count, status, *L in B["classes"]:
            if status != "live":
                continue
            d, grp = A["classes"][i]
            assert count == len(grp)
            nature, branches = reopen(n, d, grp, L[0])
            for vals, checks in branches:
                for w, z in zip(grp, checks, strict=True):
                    totals[z[0]] += 1
                    if z[0] != "tests":
                        continue
                    X, scale = convert(n, grp[0], d, list(map(sympify, vals)))
                    T = transport(coordinates(n, grp[0]), coordinates(n, w), X)
                    for test in z[1]:
                        summary[test[2]] += 1
                        if test[2] == "accepted":
                            test.append(normal(w, T, scale, test[3]))
            live.append([i, count, nature, branches])
        out.append(
            {"n": n, "outcomes": dict(totals), "extra": dict(summary), "live": live}
        )
    return out
