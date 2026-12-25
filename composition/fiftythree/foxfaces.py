"""Independent fixed-price verification and every attaining stratum."""

import json
from fractions import Fraction as Q
from math import comb

import numpy as np

from ..fortysix._cover import certify
from ._fox import bank, dot, filter_pool, pool, regions, rules, tops, unpack


def bits(U):
    return sum(1 << int(i) for i in U)


T = {15, 23, 26}
H = {12, 18, 19, 24, 25, 28, 29}


def formula(B):
    F = T - B
    if len(F) == 3:
        j, s = next((i, k) for i, k in [(100, 4), (99, 12), (98, 18)] if k not in B)
        F.add(s)
    elif len(F) == 2:
        F.update((12 if 4 in B else 4, 31 if 35 in B else 35))
        j = 91 if 4 in B else 90 if 35 in B else 92
    else:
        F.update((4, 12, 31, 35))
        j = 90
    h = H - F - B if 23 not in B and B & T else set()
    k, n = 7 - len(F), 36 - len(B) - len(F)
    total = comb(n, k) - (comb(n - len(h), k) if h else 0)
    return j, F, h, total


def verify(inputs, records=None):
    f = json.loads((inputs / "fox.json").read_text())
    X, A, B = bank()
    assert all(i < 0 for i, *_ in tops())
    P = pool()
    output = []
    checked = {}
    for j in sorted({i for a, i, *_ in f["bans"]}):
        p = Q(f["levels"][j][0])
        c, R = regions(p) if records is None else records[j]
        W = rules(R)
        yes, _log = filter_pool(P, W)
        assert len(yes) == f["levels"][j][2]
        # All full-dimensional interiors certify >= price. Any strict
        # failure at an endpoint must use a signature absent among them.
        rare = [
            (b, m, V)
            for (a, i, b, m), V in R.items()
            if a and (False, i, b, m) not in R
        ]
        assert len(rare) == 1
        b, m, ((d, u, t, _z),) = rare[0]
        assert b == 4 and d == 0
        at = [abs(dot(g, u)) for g in X + A]
        top = max(at)
        tied = [
            i - len(X)
            for i, x in enumerate(at)
            if x * p.denominator == top * p.numerator
        ]
        good = [i for i, S in enumerate(B) if not m & S]
        assert good and t < 0
        assert np.min(np.bitwise_count(yes & m)) >= 2
        updated = []
        for ban, i, n, core, union, w in f["bans"]:
            if i != j:
                continue
            k, F, h, N = formula(set(ban))
            assert (
                k == i
                and n == N
                and sorted(F) == core
                and sorted(set(range(36)) - set(ban)) == union
            )
            cohort = yes[(yes & bits(ban)) == 0]
            assert len(cohort) == n and int(np.bitwise_and.reduce(cohort)) == bits(F)
            assert not h or (cohort & bits(h)).all()
            assert (np.bitwise_count(cohort & m) == 2).all() and (
                bits(F) & m
            ).bit_count() == 2
            # Losing exactly these two is forced for the binding constraint.
            survivor = set(F) - set(unpack(m))
            updated.append([ban, sorted(h), sorted(survivor)])
        selected = next(w for a, i, n, core, union, w in f["bans"] if i == j)
        proof = certify(selected, p)
        assert proof[3] is None
        out = {
            "level": j,
            "geometry": sorted(c.items()),
            "constraints": len(W),
            "atLeast": len(yes),
            "point": list(map(str, u)),
            "higher": unpack(m),
            "tied": tied,
            "activeBanks": good,
            "control": proof,
        }
        output.append(out)
        checked[j] = updated
    return {"active": output, "cases": checked}


def run(times, inputs):
    return verify(inputs)
