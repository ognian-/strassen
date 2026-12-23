"""Kraft coding by active pre-arrival trajectory mass."""

from ..thirtythree.delay import cohorts, held
from .common import get, past


def run(times, inputs):
    (a, _, X, u), (b, _, Y, v) = get("minor")
    assert set(Y) < set(X)
    old = dict(min(past(40, "delay")["rows"], key=lambda z: z["rate"])["weights"])
    changes = [[i, old.get(i, 0), u[i], v[i]] for i in sorted(set(X) - set(Y))]
    mod = [(3**k, sorted({i % 3**k for i, *_ in changes})) for k in range(1, 5)]
    bank = cohorts(8, 12, budget=4)
    out = []
    for d, n, size, L, (cap, depth, base), *_ in get("cohorts"):
        frames = held(list(bank[d, n]), n)
        w = [sum(x != 1 for x in t) for t in frames]
        assert len(w) == len(L)

        def optimize(ceiling):
            dp = {0: (0, [])}
            for q, k in zip(w, L):
                nxt = {}
                for m, (cost, seq) in dp.items():
                    for j in range(1, min(8, ceiling - k) + 1):
                        z = m + (1 << (8 - j))
                        if z <= 256 and (z not in nxt or nxt[z][0] > cost + q * j):
                            nxt[z] = (cost + q * j, seq + [j])
                dp = nxt
            return min(dp.values())

        bill = lambda v: sum(a * (b + c) for a, b, c in zip(w, L, v))
        rows = []
        for k in [cap, cap + 1, cap + 2]:
            _, seq = optimize(k)
            rows.append([max(a + b for a, b in zip(L, seq)), bill(seq), seq])
        assert rows[0][1] <= bill(base)
        out.append([d, n, sum(w), bill(base), rows])
    return dict(changes=changes, residues=mod, weights=out)
