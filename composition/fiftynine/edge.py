"""Reversal of binary cyclic chains, including common links with odd defects."""

from collections import Counter
from itertools import product
from math import gcd

from ._edge import (
    I,
    alphabet,
    defects,
    determinant,
    letters,
    links,
    pos_witness,
    root,
    smith,
    times,
    tr,
    valuation,
    word,
)


def short(p, d):
    """Shortest positive words at a split prime in a triangular frame."""
    i = root(p, 1)
    # L^-1=((d,1),(0,d^-1)), J=diag(i,-i). The size of the
    # nonzero off-diagonal is immaterial under diagonal conjugation.
    L = (d, 1, 0, pow(d, -1, p))
    H = [times(L, (1 - s * i, 0, 0, 1 + s * i)) for s in (-1, 1)]

    def mul(X, Y):
        return tuple(v % p for v in times(X, Y))

    seen = {(I, I)}
    active = {(I, I): ""}
    for _ in range((p - 1) ** 2 * p * p):
        layer = {}
        for (X, Y), letters0 in active.items():
            for s, U in zip("-+", H, strict=True):
                x, y = mul(X, U), mul(U, Y)
                assert x[0] == y[0] and x[3] == y[3]
                if (x == I) != (y == I):
                    return letters0 + s, len(seen)
                if (x, y) not in seen:
                    seen.add((x, y))
                    layer[x, y] = letters0 + s
        active = layer
        if not active:
            break
    return None, len(seen)


def lengths():
    records = []
    for p in (5, 13, 17):
        for d in range(1, p):
            w, n = short(p, d)
            assert (w is None) == ((d**4 + 1) % p == 0)
            records.append([p, d, w, n])
    return records


def survey(H, N):
    pool = [(w, w[::-1]) for n in range(1, N + 1) for w in letters(n, True)]
    rows = []
    for L in links(H):
        R = alphabet(L)
        tr0 = [tr(X) for X in R.values()]
        D = list(defects(L))
        count = Counter()
        for w, z in pool:
            X = word(R[s] for s in w)
            Y = word(R[s] for s in z)
            assert tr(X) == tr(Y)
            g, k = smith(X)
            h, j = smith(Y)
            assert g * k == h * j
            if g == h:
                continue
            assert 0 not in tr0
            c = gcd(g, h)
            rest = (g // c) * (h // c)
            for p, e, f in D:
                a, b = valuation(g, p), valuation(h, p)
                if a != b:
                    assert abs(a - b) <= f
                    assert min(a, b) >= e + max(valuation(t, p) for t in tr0)
                    assert (2 ** len(w) - 1) % p == 0
                    rest //= p ** abs(a - b)
            assert rest == 1
            count[len(w)] += 1
        rows.append((L, count))
    return {
        "bound": H,
        "n": N,
        "words": len(pool),
        "links": len(rows),
        "detected": sum(bool(c) for _, c in rows),
        "comparisons": [
            [n, sum(c[n] for L, c in rows), sum(c[n] > 0 for L, c in rows)]
            for n in range(6, N + 1)
        ],
    }


def run(times=None, inputs=None):
    levels = lengths()
    ex = {}
    full = Counter()
    for a, b, c in product(range(-16, 17), repeat=3):
        if not a or (b * c + 1) % a:
            continue
        L = a, b, c, (b * c + 1) // a
        assert determinant(L) == 1
        for p, e, f in defects(L):
            V = pos_witness(L, p, e, f)
            h = V["h"] if V else -1
            full[p, e, f, h] += 1
            cost = max(map(abs, L)), sum(map(abs, L)), sum(u < 0 for u in L), L
            key = (p, e, f, h)
            if p <= 17 and (key not in ex or cost < ex[key][0]):
                ex[key] = (cost, V)
    check = (1, 1, 1, 2)
    s = alphabet(check)
    w = (1, 1, -1, 1, -1, 1, -1, -1)
    pair = [word(s[x] for x in z) for z in (w, w[::-1])]
    assert [smith(v) for v in pair] == [(5, 700), (1, 3500)]
    return {
        "survey": survey(6, 12),
        "example": [check, w, pair],
        "lengths": levels,
        "witnesses": sum(full.values()),
        "classes": len(full),
        "blind": sum(v for k, v in full.items() if k[3] < 0),
        "examples": [[k, ex[k][0][-1], ex[k][1]] for k in sorted(ex)],
    }
