"""A separate renewal fee. Negative dispatch, exterior reconstruction and tight dates."""

from collections import Counter
from itertools import product
from math import comb

import numpy as np

from ..sixtyfive import movement_bridge as bridge
from ..sixtyfive import movement_delivery as prior
from ._write import emit

r = bridge.r


def prices():
    V = r.prices()
    J = [r.joined(law) for law in ("flip", "move")]

    def push(B, t, f):
        return np.minimum(B, B[:, t:].min(1)[:, None] + f)

    def take(L, B):
        x, y = np.nonzero(L)
        T = np.zeros_like(B)
        np.maximum.at(T, x, B[y])
        return T

    out = []
    fees = (0, 1, 7, 11)
    for g in fees:
        ends = {
            d: [take(L, push(V[:, d:].max(1), d, g)) for L in J] for d in range(2, 15)
        }
        for a in range(1, 14):
            before = V[:, :a].max(1)
            law = [
                np.maximum.reduce(
                    [np.maximum(V[:, a:b].max(1), ends[b][j]) for b in range(a + 1, 15)]
                )
                for j in (0, 1)
            ]
            for f in fees:
                H = [push(P, a, f) for P in law]
                mixed = push(np.maximum.reduce(law), a, f)
                told = np.maximum.reduce([before, *[take(L, P) for L, P in zip(J, H)]])
                infer = np.maximum(told, mixed)
                fresh = np.maximum(before, take(J[0] | J[1], mixed))
                assert (fresh >= infer).all()
                counts = [
                    int((Z > 0).sum())
                    for Z in (mixed - np.maximum.reduce(H), infer - told, fresh - infer)
                ]
                best = [bridge.old.message(M) for M in (told, infer, fresh)]
                out.append([f, g, a, counts, best])
    print("renewals", np.sum([r[3] for r in out], axis=0), flush=True)
    return out


def chart():
    out = []
    for n in range(8, 58):
        all_ = set()
        totals = Counter()
        cases = Counter()
        for q in range(2, n - 5):
            A = comb(q, 2)
            Z = A + (q - 1) * (n - q - 1)
            for u in range(3, n - q - 2):
                U = A + comb(u - 1, 2)
                for v in range(3, min(u, n - q - u) + 1):
                    R = A + comb(v - 1, 2)
                    c = n - q - u - v
                    h = {}
                    for value, m in ((A, c), (Z, q), (U, u), (R, v)):
                        if m:
                            h[value] = h.get(value, 0) + m
                    key = tuple(sorted(h.items()))
                    assert key not in all_
                    all_.add(key)
                    totals[sum(x * y for x, y in key)] += 1
                    cases["tie" if U == Z else "line" if U > Z else "heavy"] += 1
        out.append(
            [n, len(all_), sum(comb(t, 2) for t in totals.values()), dict(cases)]
        )
    print(
        "exterior",
        sum(z for n, z, t, s in out),
        sum(t for n, z, t, s in out),
        flush=True,
    )
    return out


def gate():
    m, L = prior.q.smooth.geometry()
    positive = m[40]
    assert positive == L[0] | L[1]
    raw = r.read("stopwork")
    orders = [raw["names"][j] for j in (15, 3)]
    good = [a == b for a, b in zip(*orders)]
    tally = Counter()
    pos = sum(L).bit_count() + positive.bit_count()
    neg = (L[2] | L[3]).bit_count()
    for msg in product((False, True), repeat=17):
        common = all(a or not t for t, a in zip(msg, good))
        for trigger in (50, 52):
            now = pos
            if not common:
                now += neg
            due = int(common and msg[trigger - 50]) * neg
            tally[trigger, now, due] += 1
    return [list(z) + [t] for z, t in sorted(tally.items())]


def run():
    trace = bridge.trace()
    restriction = []
    for record in trace:
        tight = [d for n, d, bill in record[3] if n == 2 and bill == 1]
        assert all(w[-1] == 0 and w[0] == 1 for w in tight)
        restriction.append(tight)
    return {
        "charges": prices(),
        "exterior": chart(),
        "order": gate(),
        "late": restriction,
    }


if __name__ == "__main__":
    emit(run)
