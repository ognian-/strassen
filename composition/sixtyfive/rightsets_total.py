"""Price distinct physical directions jointly, without priority to pairs."""

from collections import defaultdict
from itertools import combinations, product

from ..sixtytwo.rightsets_outage import native, read, requirements, routed
from ._write import emit


def trial(rows, K, p):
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
    DP = {(0, 0): (0, 0, 0, ())}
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
                for (A, B), (n, e, t, T) in DP.items():
                    state = (A | mask, B | (mask & A))
                    z = (n + 1, e + f, t + g)
                    if state not in update or update[state][:3] > z:
                        update[state] = (*z, (*T, (I, s)))
                DP = update
                peak = max(peak, len(DP))
                assert peak < 150000
        i = 1 << j
        future ^= i
        DP = {(A ^ i, B ^ i): cost for (A, B), cost in DP.items() if B & i}
        assert DP
        live &= future
        queue.append((j, live.bit_count(), len(DP)))
    n, e, t, T = DP[0, 0]
    assert n == len(T) == len(set(T))
    return {
        "routes": K,
        "counts": [
            len(cuts),
            len(sensors),
            sum(map(len, sensors.values())),
            len(retained),
            peak,
        ],
        "queue": queue,
        "price": [n, e, t],
        "sensors": T,
    }


def run():
    old = read("rightsets_outage", 62)["routes"]
    result = []
    for c, V in zip(read("rightsets_programs", 61)["exchange"], old, strict=True):
        rows = [
            routed(path, t)
            for path, t in zip(
                V["routing"],
                [range(len(c["permutation"])), c["permutation"]],
                strict=True,
            )
        ]
        data = [trial(rows, K, c["p"]) for K in ((0,), (1,), (0, 1))]
        result.append([c["p"], data])
        print(c["p"], [(t["price"], t["counts"]) for t in data], flush=True)
    return result


if __name__ == "__main__":
    emit(run)
