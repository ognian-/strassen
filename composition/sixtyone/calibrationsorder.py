"""LXI. Paid prefix observations against the frozen Pascal witnesses."""

from bisect import bisect_right
from itertools import accumulate, combinations, pairwise

from ..fiftynine.rotpair import address, decode, kernel, look, sample
from .calibrations import old, save

T = (1, 2, 4, 8, 16, 32, 64, 256, 1024, 4065, 4096)


def trials(H, j, q, D, W):
    n = len(H)
    N = sum(H)
    k = kernel(H, q)

    def cost(i, r, c):
        if i == r:
            return 0
        A, B = trees[c]
        t = A if r < i else B
        return 32 * look(i, r, t) + 2 * look(i, r, t, True)

    trees = [(decode(w[2]), decode(w[3])) for w in W]
    f = range(5)
    C = [[[cost(i, r, c) for c in f] for r in range(n)] for i in range(n)]
    assert [
        sum(k[i][r] * C[i][r][c] for r in range(n) for i in range(n)) for c in f
    ] == [w[0] for w in W]
    prior = sorted(f, key=lambda c: (W[c][6], c))

    # One independently drawn transition followed by the old stationary forecast.
    def quote(h):
        head = [(h - 1) * w[0] + 32 * D * w[5] for w in W]
        pairs = list(combinations(f, 2))
        allcost = 0
        scores = [0] * len(pairs)
        for i in range(n):
            for r in range(n):
                fee = [head[c] + D * C[i][r][c] for c in f]
                allcost += k[i][r] * min(fee)
                for z, (u, v) in enumerate(pairs):
                    scores[z] += k[i][r] * min(fee[u], fee[v])
        full = min(v[0] * h + 32 * D * v[5] for v in W) * D
        return [full - min(scores), full - allcost, pairs[scores.index(min(scores))]]

    bound = [quote(h) for h in (4065, 4096)]
    assert all(0 <= a <= b for a, b, *_ in bound)
    out = []
    bounds = list(accumulate(H))
    for seed in (59311, 56311):
        x, row = sample(seed, j, N, q)
        ix = [bisect_right(bounds, t) for t in [x, *row]]
        assert len(row) == 4096
        s = [0] * 5
        choices = []
        for t, (i, r) in enumerate(pairwise(ix), 1):
            if i != r:
                for c, z in enumerate(C[i][r]):
                    s[c] += z
            if t not in T:
                continue
            F = [(4096 - t) * w[0] + D * (s[c] + 32 * w[5]) for c, w in enumerate(W)]
            full = min(f, key=lambda c: (F[c], prior.index(c)))
            two = min(prior[:2], key=lambda c: F[c])
            choices.append([full, two])
        if seed == 59311:
            assert s == [32 * w[7] + 2 * w[8] for w in W]
            assert len({w[9] - s[c] - 32 * w[5] for c, w in enumerate(W)}) == 1
        out.append(choices)
    return [bound, out]


def run():
    data = []
    sets = [H for j in range(len(old(56, "missbranch"))) for H in address(j)]
    for i, q, (n, D, j, v, t, W) in old(60, "calibrationsrotate"):
        assert n == len(sets[i])
        bound, plans = trials(sets[i], j, q, D, W)
        base = min(range(5), key=lambda c: W[c][6])
        data.append([i, q, n, D, base, [W[base][9] - w[9] for w in W], bound, plans])
    sample.cache_clear()
    report = []
    for seed in range(2):
        for c, charge in enumerate([3, 1]):
            results = []
            for h, t in enumerate(T):
                vals = [
                    (i, q, p, s[plan[seed][h][c]], (n - 1).bit_length() * (1 + t))
                    for i, q, n, d, p, s, b, plan in data
                ]
                results.append(
                    [
                        t,
                        sum(z > 0 for i, q, p, z, r in vals),
                        sum(z - 32 * charge > 0 for i, q, p, z, r in vals),
                        sum(z - 32 * charge for i, q, p, z, r in vals),
                        sum(z > 32 * r for i, q, p, z, r in vals),
                        sum(z > 32 * charge and p == 3 for i, q, p, z, r in vals),
                        max([z - 32 * charge, i, q] for i, q, p, z, r in vals),
                    ]
                )
            report.append([seed, c, results])
    return {"size": T, "summary": report, "items": data}


if __name__ == "__main__":
    save(run())
