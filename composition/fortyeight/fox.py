"""Additional purchase surviving two losses. Inspect active rows and certify the square."""

import operator
from fractions import Fraction as F
from functools import cache, reduce
from itertools import combinations

from ..fortysix._cover import certify
from ..fortysix.fox import ins, vertex


def run(times, inputs):
    from .common import old, past

    log = past(46, "fox")
    prev = old("fox")
    ratio = F(prev["checks"][-1][0])
    H, _, banks = ins.covers()
    pool = sorted(
        {
            tuple(sorted([*base, j]))
            for base in log[-1]["ties"]
            for j in range(len(H))
            if j not in base
        }
    )

    def sweep(pt):
        w = ins.direction(*map(F, pt))

        def top(B):
            return sorted(abs(ins.old.f.x.x.dot(row, w)) for row in B)[-5:]

        A = [top(ins.old.extra([j])) for j in H]
        G = [top(ins.old.f.bank() + ins.old.extra(sorted(S))) for S in banks]

        @cache
        def price(t):
            out = None
            for i, S in enumerate(banks):
                z = sorted(
                    G[i] + reduce(operator.iadd, (A[j] for j in t if H[j] not in S), [])
                )
                if out is None or z[-5] * out[1] < out[0] * z[-1]:
                    out = (z[-5], z[-1], i)
            a, b, i = out
            return a / b, i, t

        def worst(t):
            return min(price(L) for L in combinations(t, len(t) - 2))

        return worst, price

    steps = []
    bounds = {t: F(1) for t in pool}

    def add(pt):
        worst, _ = sweep(pt)
        for t in pool:
            if bounds[t] >= ratio:
                bounds[t] = min(bounds[t], worst(t)[0])
        best = max(bounds.values())
        steps.append(
            [
                list(map(str, pt)),
                str(best),
                [t for t in pool if bounds[t] == best],
                sum(q > ratio for q in bounds.values()),
            ]
        )
        return best

    for pt in [prev["checks"][-2][2][:2], *(row["point"] for row in reversed(log))]:
        if add(pt) == ratio:
            break
    certs = []
    while max(bounds.values()) > ratio:
        choice = max(pool, key=bounds.get)
        best = bounds[choice]
        proof = certify(choice, best)
        certs.append([choice, proof])
        if not proof[3]:
            ratio = best
            break
        _, x, y, *_ = vertex(proof[1], proof[2])
        add([x, y])
        assert bounds[choice] < best
    return {"pool": len(pool), "steps": steps, "certs": certs, "price": str(ratio)}
