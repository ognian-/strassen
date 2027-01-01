"""LXI. Two simultaneous physical date schedules and one dormant slot."""

from itertools import combinations, product

from ..sixty.renewdates import fit, meter, prices, resources, supported
from .calibrations import old, save


def configurations():
    data = old(59, "sharedlengths")
    grid = data["grid"]
    choices, stats = fit(prices(grid))
    assert old(60, "renewdates")["stats"] == stats
    active = []
    for z, p in sorted((z, p) for t, z, p in choices):
        k, *v = resources(p)
        if max(v[:3]) > 3:
            continue
        row = (k, *v[3:])
        if any(all(a <= b for a, b in zip(u, row, strict=True)) for u, *_ in active):
            continue
        assert z == sum(grid[i][j] for j, i in enumerate(p))
        active.append((row, z, p))
    return active


def run():
    data = old(59, "sharedlengths")
    pairs = list(combinations(data["widths"], 2))
    controls = old(60, "renewdates")["witnesses"]
    replay = old(60, "renewphysical")["body"]
    bodies = {(f, j): b for f, j, a, c, b, *_ in replay}
    assert all(
        all(bodies[f, j] == data["grid"][j][f] for f, j in enumerate(W["plan"]))
        for W in controls
    )
    U = range(3)
    orders = [(str(3 * i + j), [(i, j)]) for i, j in product(U, repeat=2)]
    orders.append(("independent", list(product(U, repeat=2))))
    orders.extend((f"shift{h}", [(i, (i + h) % 3) for i in U]) for h in U)
    models = ("none", "fixed", "late", "two")
    A = configurations()
    refs = {}
    records = []
    for name, pool in orders:
        bins = {m: {} for m in models}
        for ((k, *H), x, p), ((l, *G), y, r) in product(A, repeat=2):
            B = max(H[i] + G[j] for i, j in pool)
            U0 = max(k + l, B - 1)
            right = max(H[i] + max(l, G[j] - 1) for i, j in pool)
            left = max(G[j] + max(k, H[i] - 1) for i, j in pool)
            two = max(max(k, H[i] - 1) + max(l, G[j] - 1) for i, j in pool)
            costs = [B, min(left, right), U0, two]
            assert B >= costs[1] >= U0 >= two
            if name == "independent":
                assert costs[1] == U0
            for m, t in zip(models, costs, strict=True):
                key = k + l, t
                v = x + y, p, r, int(right < left)
                bins[m][key] = min(v, bins[m].get(key, v))
        tables = {}
        for m, D in bins.items():
            kept = []
            for (s, t), (z, p, r, w) in sorted(
                D.items(), key=lambda g: (g[1][0], g[0])
            ):
                if any(i <= s and j <= t for i, j, *_ in kept):
                    continue
                h, l = (refs.setdefault(b, len(refs)) for b in (p, r))
                kept.append([s, t, z, h, l, w])
            load = [
                min(z for s, t, z, *_ in kept if t <= j) if j >= 2 else 4 * 10**6
                for j in range(1, 25)
            ]
            tables[m] = {
                "front": sorted(kept),
                "load": load[1:],
                "fees": [[n + 1, *z] for n, *z in supported(load[1:])],
            }
        records.append([name, tables])
    lookup = []
    for p in refs:
        W = meter(p, pairs)
        z = sum(data["grid"][l][j] for j, l in enumerate(p))
        assert W["plan"] == list(p) or W["plan"] == p
        lookup.append(
            [z, resources(p), W, [j for j, l in enumerate(p) if (j, l) not in bodies]]
        )
    return {"size": len(A), "prices": records, "receipts": lookup}


if __name__ == "__main__":
    save(run())
