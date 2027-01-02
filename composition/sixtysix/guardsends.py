"""Secant exclusion on projective cylinders of the actual free word."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product

from ..sixtyfive.blinds import PANEL
from ..sixtyfive.blinds import run as full
from ..sixtyfour.guards import D, triple
from ..sixtythree.guards import LETTERS, gram, legal
from ._write import emit


@cache
def bound(w):
    a, b, c, d = gram(w)
    r = [Fraction(a, c)] + [
        Fraction(a * t + 4 * b, c * t + 4 * d)
        for u in LETTERS
        if legal(w[-1] + u)
        for t in D[u]
    ]
    return min(r), max(r)


@cache
def shells(l, r, d):
    def rays(u):
        return [
            bound(u + "".join(q))
            for q in product(LETTERS, repeat=d - 1)
            if legal(u + "".join(q))
        ]

    out = []
    for X, Y in product(rays(l), rays(r.swapcase())):
        arr = []
        for x, y, k in product(
            X, Y, [Fraction(0), Fraction(1, (21 * 13 ** (d - 1)) ** 2)]
        ):
            a, c, b, e = x.numerator, x.denominator, y.numerator, y.denominator
            arr.append(
                (
                    a * e * k.denominator,
                    -a * b * k.denominator - c * e * k.numerator,
                    c * e * k.denominator,
                    -c * b * k.denominator,
                )
            )
        out.append((X, Y, arr))
    for j in range(1, d):
        for s in product(LETTERS, repeat=j):
            w = "".join(s)
            if w[0] == l and w[-1] == r and legal(w):
                a, b, c, e = gram(w)
                out.append(
                    (
                        (Fraction(a, c),) * 2,
                        (Fraction(-e, c),) * 2,
                        [tuple(t * (1 if c > 0 else -1) for t in (a, b, c, e))],
                    )
                )
    return out


def check(l, r, core):
    a, c, b, e = triple(*(gram(s) for s in core))
    det = a * e - b * c

    def derivative(X):
        return a * X[3] + e * X[0] - c * X[1] - b * X[2]

    for d in range(1, 5):
        boxes = shells(l, r, d)
        data = [([derivative(X) for X in z], z) for _, _, z in boxes]
        signs = [(min(q) > 0) - (max(q) < 0) for q, z in data]
        if all(signs) and len(set(signs)) == 1:
            return d
        if not det:
            return 0
        # The second intersection is W - D * derivative(W)/det(D)
        ok = True
        for s, (v, z) in zip(signs, data):
            rows = [
                [
                    (1 if det > 0 else -1) * (det * x - j * q)
                    for x, j in zip(X, (a, b, c, e))
                ]
                for X, q in zip(z, v)
            ]

            def possible(i, L, R, rows=rows):
                return (
                    max(u[i] * L.denominator - u[2] * L.numerator for u in rows) >= 0
                    and min(u[i] * R.denominator - u[2] * R.numerator for u in rows)
                    <= 0
                )

            if max(u[2] for u in rows) <= 0:
                continue
            for t, ((L, R), (A, B), _) in zip(signs, boxes):
                if s and s == t:
                    continue
                if possible(0, L, R) and possible(3, -B, -A):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return d
    return 0


def run():
    assert (
        min(
            abs(gram(w)[2] * Fraction(x, 4) + gram(w)[3])
            for w in LETTERS
            for v in LETTERS
            if legal(w + v)
            for x in D[v]
        )
        >= 13
    )

    def test(words):
        panes = {}
        for l, r in product(LETTERS, repeat=2):
            V = [w for w in words if legal(r + w + l)]
            if len(V) < 7:
                return
            if len(V) == 7:
                t = []
                for z in combinations(V, 3):
                    q = check(l, r, z)
                    if not q:
                        return
                    t.append(q)
                panes[l + r] = [len(V), t]
            else:
                m = [
                    abs(
                        sum(
                            a * b for a, b in zip(triple(*map(gram, z[:3])), gram(z[3]))
                        )
                    )
                    for z in combinations(V, 4)
                ]
                if not min(m):
                    return
                panes[l + r] = [len(V), min(m)]
        return panes

    for drop in ["ghGG"]:
        W = [w for w in PANEL if w != drop]
        t = test(W)
        if t:
            print("success", drop, flush=True)
            old = full()
            assert all(max(v) <= 2 for v in old["powers"].values())
            return {"words": W, "panes": t, "powers": old["powers"]}
    raise AssertionError


if __name__ == "__main__":
    emit(run)
