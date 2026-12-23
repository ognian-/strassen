"""Additional purchase surviving two losses. Inspect active rows and certify the square."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations

from ..fortysix._cover import certify
from ..fortysix.fox import ins, vertex
from .common import get


def run(times, inputs):
    log = get("fox")
    ratio = F(log[-1]["upper"])
    core = {15, 23, 29, 35}
    H, _, banks = ins.covers()
    base = log[-1]["ties"][0]
    pool = [sorted([*base, j]) for j in range(len(H)) if j not in base]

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
                z = sorted(G[i] + sum((A[j] for j in t if H[j] not in S), []))
                if out is None or z[-5] * out[1] < out[0] * z[-1]:
                    out = (z[-5], z[-1], i)
            a, b, i = out
            return a / b, i, t

        def worst(t):
            return min(price(L) for L in combinations(t, len(t) - 2))

        return worst, price

    f, p = sweep(log[-1]["point"])
    tight = []
    for T in log[-1]["ties"]:
        for t in combinations(T, 4):
            q, i, _ = p(t)
            assert q >= ratio
            if q == ratio:
                tight.append([t, i, sorted(core - set(t))])
    data = [f(t) for t in pool]
    for cut in log[-3:-1]:
        f, _ = sweep(cut["point"])
        data = [min(v, f(t)) for v, t in zip(data, pool)]
    best = max(q[0] for q in data)
    choice = pool[next(i for i, v in enumerate(data) if v[0] == best)]
    proof = certify(choice, ratio)
    checks = []
    if not proof[3] and best > ratio:
        for _ in range(5):
            cert = certify(choice, best)
            checks.append([str(best), cert])
            if not cert[3]:
                break
            price, x, y, *_ = vertex(cert[1], cert[2])
            worst, _ = sweep([x, y])
            v = worst(choice)[0]
            if v >= best:
                break
            checks[-1].append([str(x), str(y), str(v)])
            best = v
    return dict(
        tight=tight,
        scores=[[t, str(q), i, u] for t, (q, i, u) in zip(pool, data)],
        choice=choice,
        old=proof,
        checks=checks,
    )
