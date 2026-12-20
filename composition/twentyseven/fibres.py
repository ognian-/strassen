"""What a current can tell us about the three shortest Jones histories."""

from itertools import combinations
from math import factorial
from .common import get
from .representations import LETTERS, tables
from .chiral import records, prior


def run(times, inputs):
    examples = get("equality", inputs)["trials"]
    reference = next(t for t in get("chiral", inputs)["orders"] if t["size"] == 431)
    prefixes = []
    _, info, _ = tables()
    assert info[0][10] == (1 << 257) - 1
    for w, valid, result in examples:
        assert valid
        for e in (0, 1):
            for parity in (0, 1):
                keys = []
                for law in (2, 3):
                    cost, order, count = result[f"{law}/{e}"][parity]
                    prefix = order[: order.index(10) + 1]
                    assert count == factorial(14 - len(prefix))
                    keys.append(prefix)
                prefixes.append(keys)
    actions = [prefixes.index(s) for s in prefixes]
    rows = []
    for j, (k, r, sign, a, b, p, fee, m, n, v) in enumerate(
        records(prior.parity_probes())
    ):
        obs = []
        for w, _, _ in examples:
            base = sum(v[i % 256] * z for i, z in zip(LETTERS, w, strict=True))
            obs.extend(base + x + e * v[32] for e in (0, 1) for x in (m, n))
        assert reference["records"][j][:8] == [k, r, sign, a, b, p, fee, obs[:4]]
        rows.append([k, r, sign, a, b, p, fee, obs])
    tasks = {
        "decision": actions,
        "identity": list(range(len(actions))),
        "counts": [i // 4 for i in range(len(actions))],
        "stage": [i % 4 for i in range(len(actions))],
    }
    profiles = {}
    for task, labels in tasks.items():
        obligations = [
            (i, j)
            for i, j in combinations(range(len(labels)), 2)
            if labels[i] != labels[j]
        ]
        masks = [
            sum((v[i] != v[j]) << bit for bit, (i, j) in enumerate(obligations))
            for *_, v in rows
        ]
        goal = (1 << len(obligations)) - 1
        counts = {}
        for k, r in [(0, 1), (0, 8), (1, 1), (1, 8)]:
            counts[f"{k}/{r}"] = sum(
                m == goal and t[:2] == [k, r] for t, m in zip(rows, masks)
            )
        # Positive costs and repeated readings without faults. A second
        # identical separation mask cannot improve this objective.
        menu = {}
        for j, m in enumerate(masks):
            c = rows[j][6]
            if m:
                menu[m] = min((c, j), menu.get(m, (c, j)))
        dp = {0: (0, [])}
        for m, (c, j) in menu.items():
            for old, (price, indices) in list(dp.items()):
                v = (price + c, indices + [j])
                key = old | m
                if key not in dp or dp[key] > v:
                    dp[key] = v
        profiles[task] = dict(
            obligations=len(obligations),
            counts=counts,
            minimum=dp.get(goal),
            states=len(dp),
        )
    return dict(prefixes=prefixes, labels=tasks, rows=rows, profiles=profiles)
