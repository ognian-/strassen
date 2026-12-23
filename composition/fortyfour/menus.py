"""Fixed menus for shared hosts, spare placement and action selection."""

from functools import cache
from itertools import combinations

from ..forty.fold import BITS, ORDERS, intersections, simulate
from .common import get, past


def fold():
    z = past(41, "fold")
    H = z["table"]
    L, R = z["initial"]
    V = z["changed"]
    cells = past(24, "dispatch")["cells"]
    sig = [tuple(H[t[x]][BITS.index(o[0])] for t, o in zip([L, R], ORDERS)) for x in V]

    @cache
    def allowed(mask):
        ids = [j for j in range(len(V)) if mask >> j & 1]
        if len(set(sig[j] for j in ids)) > 1:
            return False
        return all(intersections([V[j] for j in ids], cells))

    @cache
    def solve(mask):
        if not mask:
            return (0, [])
        x = mask & -mask
        rest = (
            sum(
                1 << j
                for j in range(len(V))
                if 1 << j & mask and sig[j] == sig[x.bit_length() - 1]
            )
            - x
        )
        m = rest
        best = (100, [])
        while True:
            if allowed(x | m):
                n, r = solve(mask ^ x ^ m)
                best = min(best, (n + 1, [x | m, *r]))
            if not m:
                break
            m = (m - 1) & rest
        return best

    n, parts = solve((1 << len(V)) - 1)
    for m in parts:
        w = H[0][:]
        for j, x in enumerate(V):
            if m >> j & 1:
                for o, k in zip(ORDERS, sig[j]):
                    w[BITS.index(o[0])] = k
                L[x] = R[x] = len(H)
        H.append(w)
    bad, g = simulate(H, [L, R], None)
    assert not bad and L == R
    return [len(H), sig, parts, g[-n:], solve.cache_info().currsize]


def union():
    # One physical item can be loaded at a fixed vertex before the failure.
    # It can serve an identical packet within the distance limit.
    result = []
    for panel in past(41, "union"):
        for j, *_, trials in panel:
            for split, _, best in trials:
                if not best:
                    continue
                bank = best[1]
                jobs = [(v, b) for v, g, _ in bank for b in g]
                rows = []
                for radius in (0, 1, 2, 64):
                    stock = []
                    for b in sorted({p for _, p in jobs}):
                        need = {u for u, p in jobs if p == b}
                        sites = sorted(v for v, _, _ in bank)
                        pick = next(
                            q
                            for k in range(1, len(sites) + 1)
                            for q in combinations(sites, k)
                            if all(
                                min((u ^ v).bit_count() for v in q) <= radius
                                for u in need
                            )
                        )
                        stock.extend([v, b] for v in pick)
                    rows.append([radius, stock])
                result.append([j, split, len(jobs), rows])
    return result


def faces():
    cases = [s for i, j, ref, s in past(36, "faces") if i in (15, 47) and j == 0]

    def tariff(rows, c, r):
        d = {}
        for mask, base, bank, *_ in rows:
            fee = 0 if mask == 15 else c + r if mask.bit_count() in (1, 3) else 2 * c
            d[bank, mask] = min(d.get((bank, mask), 10**8), 2 * base + fee)
        return d

    final = tariff(cases[0], 6, 6)
    banks = sorted({k[0] for k in final})
    rows = []
    for u, v, *_ in get("faces"):
        s, t = [tariff(x, *y) for x, y in zip(cases, [u, v])]

        def price(early):
            bids = []
            for a in s:
                arr = (
                    [b for b in t if b[0] != a[0] and (b[1] ^ a[1]).bit_count() <= 1]
                    if early
                    else [a]
                    if a in t
                    else []
                )
                for b in arr:
                    costs = []
                    for lost in banks:
                        targets = [
                            z
                            for z in final
                            if z[0] != lost
                            and (
                                z == b
                                or (
                                    not early
                                    and z[0] != b[0]
                                    and (z[1] ^ b[1]).bit_count() <= 1
                                )
                            )
                        ]
                        if not targets:
                            break
                        costs.append(min((final[z], z) for z in targets))
                    else:
                        bids.append([s[a] + t[b] + max(costs)[0], a, b, costs])
            return min(bids, default=None)

        rows.append([u, v, price(True), price(False)])
    return [banks, rows]


def codes():
    out = []
    for q, c, cap, _, cases in get("codes"):
        for (price, fixed, adaptive), n, (words, logs) in cases:
            # One retained cell with q states whenever the second date varies.
            bills = []
            for i, j, d, f, p in logs:
                slots = int(len(set(t[1] for t in p[2])) > 1)
                bills.append([f[0], p[0], min(f[0], p[0] + slots), slots])
            out.append(
                [
                    q,
                    c,
                    price,
                    n,
                    [max(t) for t in zip(*bills)],
                    sum(t[3] for t in bills),
                ]
            )
    return out


def run(times, inputs):
    return dict(fold=fold(), codes=codes(), faces=faces(), union=union())
