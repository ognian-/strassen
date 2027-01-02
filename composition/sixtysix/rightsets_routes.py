"""Pareto prices over all paid directions and the physical common native bank."""

from collections import defaultdict
from itertools import combinations, product

from ..sixtyfive import rightsets_total as old_prices
from ..sixtytwo.rightsets_outage import native, requirements
from ._write import emit


def states(rows, K, p):
    # The physical candidate and cut order agree with LXV. Retain the native
    # count on the live frontier. At fixed native count a cheaper total
    # is also cheaper externally, so lexicographic pruning is safe.
    N = len(rows[0][0])
    old = set.intersection(*(set(native(rows[r][0])) for r in K))
    cuts = set()
    for r in K:
        R, w = rows[r]
        _cols, demands = requirements(R, w, p)
        cuts.update(demands)
    cuts = sorted(cuts, key=lambda d: (len(d), sorted(d)))
    G = [{v for a, b, s in d for v in (a, b)} for d in cuts]
    sensors = defaultdict(list)
    for k in (2, 3):
        for I in combinations(range(N), k):
            for U in product((-1, 1), repeat=k - 1):
                signs = (1, *U)
                E = {
                    (I[i], I[j], signs[i] * signs[j])
                    for i, j in combinations(range(k), 2)
                }
                V = sum(
                    1 << j
                    for j, d in enumerate(cuts)
                    if d & E and len(G[j].intersection(I)) == 2
                )
                if V:
                    fee = int(k == 3 or not E <= old)
                    sensors[V].append((fee, k - 2, I, signs))
    retained = []
    for m in sorted(sensors, key=lambda v: (-v.bit_count(), v)):
        for t in sorted(sensors[m])[:2]:
            if sum(v & m == m and h[:2] <= t[:2] for v, h in retained) < 2:
                retained.append((m, t))

    groups = defaultdict(list)
    for m, t in retained:
        groups[m].append(t)
    full = (1 << len(cuts)) - 1
    future = full
    live = 0
    queue = []
    DP = {(0, 0, 0): (0, 0, 0, ())}
    peak = 1
    while future:

        def score(j, live=live):
            V = 1 << j
            for m in groups:
                if m >> j & 1:
                    V |= m
            return ((live | V).bit_count(), V.bit_count(), j)

        j = min((i for i in range(len(cuts)) if future >> i & 1), key=score)
        for mask in sorted(
            (m for m in groups if m >> j & 1), key=lambda v: (-v.bit_count(), v)
        ):
            live |= mask
            for f, g, I, s in groups.pop(mask):
                update = DP.copy()
                for (A, B, k), (n, e, t, T) in DP.items():
                    state = (A | mask, B | (mask & A), k + 1 - f)
                    z = (n + 1, e + f, t + g)
                    if state not in update or update[state][:3] > z:
                        update[state] = (*z, (*T, (I, s)))
                DP = update
                peak = max(peak, len(DP))
                assert peak < 750000
        i = 1 << j
        future ^= i
        DP = {(A ^ i, B ^ i, k): cost for (A, B, k), cost in DP.items() if B & i}
        assert DP
        live &= future
        queue.append((j, live.bit_count(), len(DP)))
    return sorted(DP.values()), old, peak, cuts, G


def trial(rows, K, p):
    L, N, peak, C, G = states(rows, K, p)
    front = []
    for n, e, h, W in L:
        if front and e >= front[-1][1]:
            continue
        assert n == len(set(W)) and h == sum(len(I) == 3 for I, s in W)
        assert e == h + sum((I[0], I[1], s[1]) not in N for I, s in W if len(I) == 2)
        for H, S in zip(C, G, strict=True):
            used = [
                k
                for k, (I, s) in enumerate(W)
                if len(S.intersection(I)) == 2
                and any(
                    (I[i], I[j], s[i] * s[j]) in H
                    for i, j in combinations(range(len(I)), 2)
                )
            ]
            assert len(used) >= 2
        front.append((n, e, h, W))
    return {"front": front, "native": sorted(N), "peak": peak, "cuts": len(C)}


def run():
    data = []
    for c, V, (p, prev) in zip(
        old_prices.read("rightsets_programs", 61)["exchange"],
        old_prices.read("rightsets_outage", 62)["routes"],
        old_prices.read("rightsets_total", 65),
        strict=True,
    ):
        rows = [
            old_prices.routed(path, Y)
            for path, Y in zip(
                V["routing"],
                [range(len(c["permutation"])), c["permutation"]],
                strict=True,
            )
        ]
        R = [trial(rows, x["routes"], p) for x in prev]
        assert all(
            list(r["front"][0][:3]) == x["price"] for r, x in zip(R, prev, strict=True)
        )
        data.append([p, R])
        print(p, [[t[:3] for t in r["front"]] for r in R], flush=True)
    return data


if __name__ == "__main__":
    emit(run)
