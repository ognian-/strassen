"""Early physical readings under a delayed terminal coefficient."""

import json
from collections import Counter
from functools import cache
from itertools import product
from math import gcd
from time import perf_counter

from ..twentyseven import jets as prior
from .common import XXVI, get


@cache
def raw(x, j, p):
    return tuple(prior.prior.raw(*x, j, p, 16)[1])


@cache
def exact(x, j, p):
    from fractions import Fraction

    seq = prior.prior.old.old.inverse(*x, j)
    E = prior.prior.old.old.profile(seq, p)[-1]
    return tuple(Fraction(v * p**E, 6 ** (2 * j + i)) for i, v in enumerate(seq))


def valuation(z, p):
    if not z:
        return None
    h = 0
    while not z % p:
        z //= p
        h += 1
    return h


def updates(x, t):
    y = prior.prior.add(x, t, 6)
    return y, (
        tuple(a + 6 for a in y),
        tuple(a + 36 for a in y),
        tuple(6 * a for a in y),
    )


def first(sets, j, p):
    # For all 1..j, minimum modulus separating the two target choices.
    diff = []
    for y, z in product(*sets):
        a, b = raw(y, j, p), raw(z, j, p)
        diff.append([valuation(h - k, p) for h, k in zip(a, b)])
        assert diff[-1] == [
            valuation((u - v).numerator, p)
            for u, v in zip(exact(y, j, p), exact(z, j, p))
        ]

    def threshold(entries):
        x = [v for v in entries if v is not None]
        return min(x) + 1 if x else 99

    solo = []
    prefix = []
    for k in range(1, j + 1):
        solo.append(max(threshold([v[k]]) for v in diff))
        prefix.append(max(threshold(v[1 : k + 1]) for v in diff))
    return [[z if z < 99 else None for z in v] for v in (solo, prefix)]


@cache
def evaluate(x, j, t, u):
    y, A = updates(x, t)
    z, B = updates(x, u)
    from ..twentyseven import witness

    L, R = witness.prior.old.prior.tangent(*x, j)
    d = gcd(*L, *R)
    assert all(
        (a * (t[0] - u[0]) + b * (t[1] - u[1])) % (6 * d) == 0 for a, b in zip(L, R)
    )
    assert x[0] % 2 == 0 and (x[0] - x[1]) % 4 == 0
    assert (t[0] - u[0]) % 2 and (t[1] - u[1]) % 2
    checks = []
    for p in (2, 3):
        data = first(((y,), (z,)), j, p)
        q, e = first((A, B), j, p)
        # Exact separation with one higher digit includes old sign choices.
        sign = first(
            (
                tuple(tuple(-a for a in Y) for Y in A),
                tuple(tuple(-a for a in Y) for Y in B),
            ),
            j,
            p,
        )
        assert [q, e] == sign
        for v in (y, z, *A, *B):
            nums = prior.prior.old.old.inverse(*v, j)
            level = prior.prior.old.old.profile(nums, p)[-1]
            den = p**level
            for i, k in enumerate(nums):
                assert (raw(v, j, p)[i] * 6 ** (2 * j + i) - k * den) % (
                    p ** (16 + 2 * j + i)
                ) == 0
        if p == 2:
            assert data[0][:2][1] == 1 and data[0][0] != 1
            assert all(
                {raw(row, j, p)[2] % 2 for row in group} == {0, 1} for group in (A, B)
            )
            assert (e[1] is None) == bool(
                {tuple(sorted(w)) for w in A} & {tuple(sorted(w)) for w in B}
            )
        checks.append({"early": data, "late": [q, e]})
    return {
        "x": x,
        "j": j,
        "digits": [t, u],
        "before": [y, z],
        "after": [A, B],
        "check": checks,
    }


def run(times, inputs):
    begin = perf_counter()
    before = get("jets")
    assert json.loads(json.dumps(prior.run({}, inputs))) == before
    times["controls"] = perf_counter() - begin
    start = perf_counter()
    cases = []
    index = {}
    table = []
    reports = []
    hist = Counter()
    for i, r in enumerate(get("marks", XXVI)["history"]):
        a, b, j, *_ = r["jet"]
        t, u = map(tuple, r["digits"])
        key = (a, b, j, t, u)
        if key not in index:
            index[key] = len(table)
            table.append(evaluate((a, b), j, t, u))
        c = index[key]
        cases.append([i, c, len(r["conflicts"])])
    active = {v[0] for v in get("marks")["combined"]}
    assert len(active) == 77
    for use, ids in (
        ("distinct", range(len(table))),
        ("histories", [c for i, c, n in cases]),
        ("strict", [c for i, c, n in cases if i in active]),
    ):
        for p in range(2):
            for phase in ("early", "late"):
                hist = Counter(
                    tuple(map(tuple, table[i]["check"][p][phase])) for i in ids
                )
                reports.append([use, p + 2, phase, sorted(hist.items(), key=str)])
    times["choices"] = perf_counter() - start
    return {
        "choices": table,
        "hist": reports,
        "cases": cases,
        "strict": sorted(active),
        "prior": before["exposed"],
    }
