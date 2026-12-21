"""Adaptive fifth knot after an optimal puncture-resistant panel."""

import itertools as it
from collections import Counter
from fractions import Fraction as F
from functools import cache
from math import gcd, lcm

from ..twentysix.knots import decode, det, histories, observe, probes, proof, suff
from .common import XXVI, get


def gauss(t, r):
    r = list(r)
    for i, a in enumerate(t):
        if a and r[i]:
            h = r[i]
            r = [x - h * y for x, y in zip(r, a)]
    k = next((i for i in range(4) if r[i]), None)
    if k is None:
        return t if not any(r) else None
    new = [F(x, r[k]) for x in r]
    ans = list(t)
    for i, a in enumerate(t):
        if a and a[k]:
            ans[i] = tuple(x - a[k] * y for x, y in zip(a, new))
    ans[k] = tuple(new)
    return tuple(ans)


def determinant(r):
    return sum(
        u * (-1) ** i * det(*(v[:i] + v[i + 1 :] for v in r[1:]))
        for i, u in enumerate(r[0])
    )


def classify(g, rows, ids, s):
    z = [rows[i] for i in g]
    E = next(u for u in rows[:8] if determinant(z[:3] + [u]))
    z[-1] = E
    D = determinant(z)

    def weight(q):
        return [F(determinant(z[:i] + [q] + z[i + 1 :]), D) for i in range(4)]

    v = weight(rows[g[-1]])
    assert v == [-1, 1, 1, 0] and D == -32
    a = v[:-1] + [-1]

    # signed corrected y_j^i = y_j + delta_ij*x_i.
    # sum a_j y_j^i=2s_i sum a_j, unknown L=sum a_j y_j.
    # store x_i=(-L+2s_i sum a)/a_i, and t_i=normalized response at E (free).
    def eq(q, i, j):
        b = weight(q)
        c = [b[t] / a[t] for t in range(3)] + [F(0)]
        p = 2 * (1 - sum(b))
        ans = [F(0)] * 5
        ans[0] = c[j] - c[i]
        ans[4] = p * (s[i] - s[j]) + 2 * sum(a) * (s[i] * c[i] - s[j] * c[j])
        for k, r in zip((i, j), (1, -1)):
            if k != ids[0]:
                ans[ids.index(k)] = b[3] * r
        return ans

    cases = [[eq(u, i, j) for i, j in it.combinations(ids, 2)] for u in rows[:8]]
    sol = {(None,) * 4}
    for case in cases:
        sol = {
            b
            for w in sol
            for r in case
            if (b := gauss(w, r)) is not None
            and (
                not b[0]
                or any(b[0][1:4])
                or -b[0][4] not in [2 * s[j] * sum(a) for j in ids]
            )
        }
        if not sol:
            break

    def shifts(t):
        ds = []
        for j, i in enumerate(ids):
            b = [
                2 * (s[i] - 1)
                + (F(t[0], a[h]) if h == i else 0)
                - (F(t[0], a[h]) if h == ids[0] else 0)
                for h in range(3)
            ] + [2 * (s[i] - 1) - (t[j] if j else 0)]
            d = [
                F(
                    determinant(
                        [row[:j] + (val,) + row[j + 1 :] for row, val in zip(z, b)]
                    ),
                    D,
                )
                for j in range(4)
            ]
            ds.append(d)
        return ds

    def reject(m):
        free = [i for i in range(len(ids)) if m[i] is None]
        assert len(free) <= 1

        def values(u):
            return [
                F(u) if not r else -r[4] - (r[free[0]] * u if free else 0) for r in m
            ][: len(ids)]

        if free and not any(values(0)):
            # Every difference has a fixed direction, at a nonzero scale.
            ds = shifts(values(1))
            for v, w in it.combinations(ds, 2):
                vec = [x - y for x, y in zip(v, w)]
                den = lcm(*(x.denominator for x in vec))
                b = [int(x * den) for x in vec]
                g0 = gcd(*b)
                if not g0 or (b[0] + b[-1]) // g0 % 2:
                    return "homogeneous"
            raise AssertionError((ids, s, m))
        # For a line, reducing the free variable modulo 32 times the
        # denominator of its slope retains every determinant condition.
        slopes = values(1)
        if free:
            A, B = map(shifts, (slopes, values(0)))
            den = lcm(
                *((x - y).denominator for x, y in zip(slopes, values(0))),
                *((x - y).denominator for v, w in zip(A, B) for x, y in zip(v, w)),
            )
        for u in range(0, 32 * den, 4) if free else [0]:
            t = values(u)
            if any(x % 4 for x in t):
                continue
            ds = shifts(t)
            if any(x % 2 for v in ds for x in v):
                continue
            ds = tuple(tuple(int(v) % 32 for v in w) for w in ds)
            assert not modular(ds), (s, m, t, ds)
        return "line" if free else "point"

    return Counter(reject(m) for m in sol)


@cache
def modular(ds):
    for a in range(1, 32, 2):
        for b, c in it.product(range(0, 32, 2), repeat=2):
            d = (1 + b * c) * pow(a, -1, 32) % 32
            if all(
                ((a + x) * (d + w) - (b + y) * (c + z)) % 32 == 1 for x, y, z, w in ds
            ):
                return True
    return False


def candidates(values, actions, suspects):
    out = set()
    for j in suspects:
        ids = [i for i in range(4) if i != j]
        t = tuple(values[i] for i in ids)
        if not all(v > 0 and v % 2 for v in t):
            continue
        x = decode(t, tuple(actions[i] for i in ids), allow_invalid=True)
        if x is not None:
            out.add(x)
    return sorted(out)


def run(times, inputs):
    panel = get("knots", XXVI)["panel"]
    g = panel["optimal"][1]
    words, ks = zip(*suff(4))
    rows = probes(ks)
    cases = []
    for h in range(2, 5):
        for ids in it.combinations(range(4), h):
            for t in it.product([-1, 1], repeat=h - 1):
                s = [1] * 4
                for i, sgn in zip(ids[1:], t):
                    s[i] = sgn
                cases.append([ids, s, classify(g, rows, ids, s)])
    prefix = [ks[i] for i in g]
    triples = [proof(t) for t in it.combinations(prefix, 3)]
    assert all(triples)
    examples = {}
    costs = Counter()
    for w, x in histories(4):
        r = list(observe(x, prefix))
        for i, v in enumerate(r):
            for value in (v, -3, 0, v + 2, 1, 3, 7, 13):
                data = r[:i] + [value] + r[i + 1 :]
                c = candidates(data, prefix, range(4))
                assert x in c
                if len(c) > 1:
                    j = next(
                        j
                        for j in range(8)
                        if len({observe(y, [ks[j]]) for y in c}) == len(c)
                    )
                    examples.setdefault(len(c), [data, c, words[j]])
                costs[len(c)] += 1
    return dict(
        words=[words[i] for i in g],
        triples=triples,
        cases=cases,
        costs=costs,
        examples=examples,
    )
