"""The two polarizing hands of the installed recursive 49."""

from itertools import product

from ..fiftyeight.exterior import sub
from ..fiftynine.polar import (
    Basis,
    Quotient,
    base,
    interior,
    multiply,
    old,
    outer,
    requested,
    target,
    tau_set,
)

L = [
    {(2 * i + k) * 4 + 2 * k + r: 1 for k in range(2)}
    for i, r in product(range(2), repeat=2)
]
R = [
    {(2 * k + i) * 4 + r * 2 + k: 1 for k in range(2)}
    for i, r in product(range(2), repeat=2)
]
U = [{i: 1} for i in range(16)]
P = [multiply(x, y) for x, y in product(L, U)]
Q = [multiply(x, y) for x, y in product(U, R)]
joint = Basis()
assert joint.include(P + Q) == 112
M = [outer(x, y, 16) for x, y in product(base, base + requested(True))]


def kernel(space):
    # Quotient by P+Q, keeping the original vector after the quotient.
    B = Basis()
    for x in space:
        r = Quotient.drop(x, joint)
        r.update({k + 256: v for k, v in x.items()})
        B.add(r)
    return [
        {i - 256: z for i, z in row.items()} for k, row in B.rows.items() if k >= 256
    ]


def grid(v):
    mat = [{} for _ in range(16)]
    for i, x in v.items():
        a, b = divmod(i, 16)
        l, r = divmod(a, 4)
        h, k = divmod(b, 4)
        mat[4 * l + h][4 * r + k] = x
    return mat


def vectors():
    return kernel(M)


def combo(V, w):
    r = {}
    for v, z in zip(V, w, strict=True):
        if z:
            sub(r, v, -z)
    return r


import argparse
import json
from collections import Counter
from pathlib import Path

from ..fiftynine.polar import stems, term
from ..fortyseven.common import past


def linear(V):
    b = Basis()
    b.include(V)
    return b


def addresses(v):
    out = [0] * 16
    for i, x in v.items():
        out[i] = int(x)
        assert out[i] == x
    return out


def split(v):
    # Take L on the entire left component first. The remaining rows belong to R.
    g = grid(v)
    b, d = linear(L), linear(R)
    actual = []
    for i in sorted(b.rows):
        x = b.rows[i]
        y = g[i].copy()
        if y:
            actual.append([addresses(x), addresses(y)])
            for j, h in x.items():
                sub(g[j], y, h)
    for i in sorted(d.rows):
        y = d.rows[i]
        x = {j: h[i] for j, h in enumerate(g) if h.get(i)}
        if x:
            actual.append([addresses(x), addresses(y)])
            for j, h in x.items():
                sub(g[j], y, h)
    assert not any(g)
    for k in (0, 1):
        merged = {}
        for pair in actual:
            sign = 1 if next(x for x in pair[k] if x) > 0 else -1
            row = tuple(sign * x for x in pair[k])
            target = merged.setdefault(row, [0] * 16)
            for j, x in enumerate(pair[1 - k]):
                target[j] += sign * x
        actual = [
            [list(row), v] if k == 0 else [v, list(row)] for row, v in merged.items()
        ]
    return actual


def dual(V):
    a = linear(L)
    b = linear(R)
    for v in V:
        F = grid(v)
        yield [
            [
                addresses(
                    Quotient.drop({i: r[j] for i, r in enumerate(F) if j in r}, a)
                )
                for j in [0, 2, 4, 6]
            ],
            [addresses(Quotient.drop(F[i], b)) for i in [0, 1, 8, 9]],
        ]


def rank(left, right):
    return Basis().include([multiply(x, y) for x, y in product(left, right)])


def covered(v, B):
    return not Quotient.drop(v, B)


def run():
    V = vectors()
    assert len(V) == 6 and Basis().include(V) == 6
    assert len(linear(M).rows) == 77
    all_outer = [outer(a, b, 16) for a, b in product(base, U)]
    assert linear(M).include(target + old) == 77
    tests = []
    for Z in [old, M, all_outer]:
        z = len(Z)
        w = [z + len(linear(B).rows) - Basis().include(Z + B) for B in (P, Q, P + Q)]
        tests.append([z, w])
    assert tests == [[49, [0, 0, 3]], [77, [0, 0, 6]], [112, [0, 0, 12]]]
    B = linear(old)
    assert [covered(v, B) for v in V] == [True, False] * 3
    assert B.include(V) == 52
    lifts = [split(v) for v in V]
    for v, k in zip(V, lifts, strict=True):
        assert len(k) == 4
        a = {}
        for x, y in k:
            sub(a, multiply(dict(enumerate(x)), dict(enumerate(y))), -1)
        assert a == v
    projections = list(dual(V))
    same = linear(P)
    all_dyads = []
    for t, tag in product(tau_set, ("full", "row", "column", "skew")):
        dyads = [
            term(t, p, q, u, v)[0]
            for p, q in stems(tag)
            for u, v in [(1, 0), (0, 1), (1, 1)]
        ]
        assert all(covered(w, same) for w in dyads)
        all_dyads.extend(dyads)
    control = past(59, "polar")
    assert len(control) == 20
    assert all(c["orders"][0][-1][-1] == 12 for c in control)
    prices = []
    for h in range(8):
        scores = Counter()
        for m in range(128):
            if m.bit_count() == h:
                x = [row for i, row in enumerate(base) if m >> i & 1]
                scores[h + 4 - Basis().include(requested(False) + x)] += 1
        prices.append(sorted(scores.items()))
    result = []
    for t in (None, *tau_set):
        slots = (
            [] if t is None else [outer(a, x, 16) for x, z in interior(t) for a in base]
        )
        A = linear(old + slots)
        B = linear(old + slots + target)
        n = len(A.rows)
        m = len(B.rows)
        zero = [int(covered(v, A)) for v in V[1::2]]
        answer = [int(covered(v, B)) for v in V[1::2]]
        e = A.include(V) - n
        f = B.include(V) - m
        assert e == 3 - sum(zero)
        assert f == 3 - sum(answer)
        result.append([t, n, m, zero, answer, e - f])
    return {
        "ranks": tests,
        "polarized": Basis().include(all_dyads),
        "projections": projections,
        "lifts": lifts,
        "marks": result,
        "separated": prices,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
