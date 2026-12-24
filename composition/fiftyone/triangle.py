"""Exact lower bound using the five inherited directions."""

import json

from .common import old


def run(times, inputs):
    z = json.loads((inputs / "banks.json").read_text())
    ids = old("directions")["core"]
    masks = [z["proof"][i][2] for i in ids]
    price = z["prices"]
    groups = {}
    for i, c in enumerate(price):
        key = tuple(int(m >> i & 1) for m in masks)
        groups.setdefault(key, []).append((c, i))
    table = {(0,) * len(masks): (0, 0, [])}
    for support, items in sorted(groups.items()):
        updated = {}
        for state, (n, b, w) in table.items():
            for r in range(min(3, len(items)) + 1):
                dest = tuple(min(3, a + r * s) for a, s in zip(state, support))
                rows = sorted(items)[:r]
                offer = (n + r, b + sum(c for c, i in rows), w + [i for c, i in rows])
                if dest not in updated or offer < updated[dest]:
                    updated[dest] = offer
        table = updated
    ans = table[(3,) * len(masks)]
    assert ans[0] == 11 and ans[1] <= z["price"]
    # At width eleven the two isolated roles require three each, and
    # the three triangle edge counts are 1,2,2 in some order.
    from itertools import combinations, permutations, product

    parts = [sorted(g) for k, g in sorted(groups.items()) if any(k)]
    cuts = [m for _, _, m in z["proof"]]
    tried = 0
    for ns in sorted(set(permutations((1, 2, 2)))):
        pools = []
        for g, n in zip(parts, (3, 3, *ns), strict=True):
            pools.append(
                sorted(
                    (sum(c for c, i in t), sum(1 << i for c, i in t))
                    for t in combinations(g, n)
                )
            )
        margin = z["price"] - sum(g[0][0] for g in pools)
        if margin <= 0:
            continue
        for t in product(*[[r for r in g if r[0] - g[0][0] < margin] for g in pools]):
            if sum(c for c, m in t) >= z["price"]:
                continue
            tried += 1
            L = sum(m for c, m in t)
            assert any((L & m).bit_count() < 3 for m in cuts)
    return {
        "rejected": tried,
        "ids": ids,
        "groups": sorted((s, sorted(g)) for s, g in groups.items()),
        "lower": ans,
        "upper": z["price"],
    }
