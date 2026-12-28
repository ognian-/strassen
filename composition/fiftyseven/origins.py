"""Recover the order of every possible change of origin on optimal tours."""

from collections import Counter
from math import gcd, lcm

from sympy import Matrix

from ..fiftysix import itinerary as it
from ..fiftysix.highroute import next_step
from ..fiftysix.rebase import invariants
from ..fortyseven.common import get
from ._traces import analyse, classes, ideals, prerequisites
from .closing import witness

REQUIRES = ("closing",)


def missing(a):
    (x,) = Matrix(a).nullspace()
    den = lcm(*(int(y.q) for y in x))
    v = [int(y * den) for y in x]
    g = gcd(*v)
    return tuple(y // g for y in v)


def first_steps(m, roots):
    done = set()
    for word in classes(m, roots):
        for i, deps in enumerate(prerequisites(m, word)):
            if not deps:
                w = (word[i], *word[:i], *word[i + 1 :])
                if w not in done:
                    done.add(w)
                    yield w


def detour(m, roots, rows):
    d = len(next(iter(rows.values())))
    tested = Counter()
    best = None
    for w in first_steps(m, roots):
        alt = w[1:] + w[:1]
        a = list(it.walk(m, rows, alt))
        b = list(it.walk(m, rows, w))
        base = [v for _, v, _, _ in a]
        r, _, _ = invariants(base)
        tested[r] += 1
        if r != d - 1:
            continue
        p = b[0][-1]
        c = missing(base)
        for mask, q in ideals(m, w):
            if mask is None or not mask & 1:
                continue
            left = tuple(x for j, x in enumerate(w) if mask >> j & 1)
            right = tuple(x for j, x in enumerate(w) if not mask >> j & 1)
            reordering = left + right
            k = len(left)
            paired = reordering[1:] + reordering[:1]
            trial = list(it.walk(m, rows, reordering))
            opposite = list(it.walk(m, rows, paired))
            peak = max(h for h, *_ in trial + opposite)
            h = trial[k - 1][0]
            t = opposite[k - 2][0] if k >= 2 else 0
            next_q = tuple(p[i] for i in q)
            assert q == trial[k - 1][-1] and next_q == opposite[k - 2][-1]
            for i in range(2 * m - 1):
                _, f = next_step(q, i, h)
                new, g = next_step(next_q, i, t)
                fee = max(peak, f, g)
                if best and fee >= best[0]:
                    continue
                v = rows[sum(1 << j for j in (new + new)[i + 1 : i + 1 + m])]
                u = sum(x * y for x, y in zip(c, v, strict=True))
                if abs(u) != 1 or invariants([*base, v])[2] != 1:
                    continue
                best = (fee, reordering, k, i, c, u, v)
    assert best
    fee, w, k, i, c, u, v = best
    return {
        "fee": fee,
        "word": list(w),
        "at": k,
        "swap": i,
        "primitive": c,
        "value": u,
        "new": v,
        "first_step_ranks": sorted(tested.items()),
    }


def verify(m, data):
    w, k, i = data["word"], data["at"], data["swap"]
    x = w[:k] + [i, i] + w[k:]
    records = [witness(m, y, data["fee"]) for y in (x, x[1:] + x[:1])]
    assert all(r["index"] == 1 for r in records)
    data["proofs"] = records
    return data


def run(times, inputs):
    result = {}
    runs = get("closing", inputs)["runs"]
    for row in runs:
        if row["mode"] == 16:
            roots = row["roots"]
            m = row["m"]
            rows = it.setup(m)[3]
            data = analyse(m, roots, rows)
            if not data["full"]:
                data["detour"] = verify(m, detour(m, roots, rows))
            result[str(m)] = data
    return result
