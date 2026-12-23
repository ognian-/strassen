"""Fixed menus for shared hosts, spare placement and action selection."""

from itertools import combinations

from ..forty.fold import BITS, ORDERS, simulate
from ..fortyfour.common import get as control
from .common import get, past


def fold():
    z = past(41, "fold")
    H = z["table"]
    L, R = z["initial"]
    V = z["changed"]
    sig = get("menus")["fold"][1]
    trials = []
    for a, b in combinations(range(len(V)), 2):
        if sum(x != y for x, y in zip(sig[a], sig[b])) != 1:
            continue
        for i, j in [(a, b), (b, a)]:
            tables = [v[:] for v in H]
            initial = [L[:], R[:]]
            for k, x in enumerate(V):
                if k == i:
                    continue
                w = H[0][:]
                for o, v in zip(ORDERS, sig[k]):
                    w[BITS.index(o[0])] = v
                for t in initial:
                    t[x] = len(tables)
                    if k == j:
                        t[V[i]] = len(tables)
                tables.append(w)
            assert initial[0] == initial[1]
            bad, _ = simulate(tables, initial, None)
            trials.append([i, j, len(bad)])
    return trials


def union(times, inputs, price=None):
    from functools import partial

    from ..thirtythree import union as u

    def audit(panel, arrivals, groups, graph, domain, *_):
        out = []
        for j, core, _, _, cases in panel:
            for split, _, best in cases:
                if not best:
                    continue
                bank = best[1]
                jobs = []
                for v, g, _ in bank:
                    masks, index, *_ = domain(v)
                    for packet in g:
                        decoded = tuple((m, (packet >> index[m]) & 4095) for m in masks)
                        # Canonical presentation uses offsets relative to the vertex.
                        jobs.append((v, tuple(sorted((m ^ v, w) for m, w in decoded))))
                if price:
                    out.append(price(j, split, jobs, core, domain))
                    continue
                stock = []
                for key in sorted({k for _, k in jobs}):
                    need = [v for v, k in jobs if k == key]
                    w = min(
                        (
                            len(q),
                            sum(min((v ^ x).bit_count() for x in q) for v in need),
                            q,
                        )
                        for h in range(1, len(core) + 1)
                        for q in combinations(core, h)
                        if all(min((v ^ x).bit_count() for x in q) <= 1 for v in need)
                    )
                    stock.append(w)
                out.append(
                    [
                        j,
                        split,
                        len(jobs),
                        sum(t[0] for t in stock),
                        sum(t[1] for t in stock),
                    ]
                )
        return out

    return [
        t["records"]
        for t in u.run(times, inputs, [partial(audit, g) for g in past(41, "union")])
    ]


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

    # Install a copy of bank zero on a third, independently powered site.
    def spare(t):
        return {**t, **{(-1, m): w + setup for (b, m), w in t.items() if b == banks[0]}}

    rows = []
    for u, v, *_ in control("faces"):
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

        plain = s, t, final
        for setup in (0, 1, 2, 4, 8):
            s, t, final = map(spare, plain)
            early, late = price(True), price(False)
            rows.append([u, v, setup, early[0], late[0]])
        s, t, final = plain
    return [
        banks,
        [
            [
                k,
                sum(a > b for _, _, h, a, b in rows if h == k),
                max(a - b for _, _, h, a, b in rows if h == k),
                min(a - b for _, _, h, a, b in rows if h == k),
            ]
            for k in (0, 1, 2, 4, 8)
        ],
        next((t for t in rows if t[-2] != t[-1]), None),
    ]


def codes():
    out = []
    for q, c, cap, _, cases in control("codes"):
        for (price, fixed, adaptive), n, (words, logs) in cases:
            # One retained cell with q states whenever the second date varies.
            bills = []
            for i, j, d, f, p in logs:
                slots = int(len(set(t[1] for t in p[2])) > 1)
                # The physical first purchase has an address (symbol, half-prefix block).
                # Recover the date directly from that address, with no hidden reply register.
                v = [
                    "".join(x for t, x in enumerate(w) if t not in (i, j))
                    for w in words
                ]
                rule = dict(p[2])
                addresses = {}
                for w in v:
                    j0 = p[1]
                    x = w[j0]
                    idx = sorted({u[:j0] for u in v if u[j0] == x}).index(w[:j0]) // 2
                    addresses[x, idx] = rule[x]
                assert (
                    len(addresses)
                    + sum(
                        (
                            len({w[:t] for w in v if rule[w[p[1]]] == t and w[t] == x})
                            + 1
                        )
                        // 2
                        for t in set(rule.values())
                        for x in set(w[t] for w in v)
                    )
                    == p[0]
                )
                bills.append(
                    [f[0], p[0], min(f[0], p[0] + slots), slots, len(addresses)]
                )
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
    return dict(fold=fold(), codes=codes(), faces=faces(), union=union(times, inputs))
