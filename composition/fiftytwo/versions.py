"""Exchange complete acquisitions. At four lifetime writes no eviction is needed."""

from itertools import combinations

from ..fortyfive.versions import one
from ..fortynine.versions import old


def run(times, inputs):
    from .common import old as previous

    log = []
    for i, q in enumerate(old("comparisons")["runs"]):
        script = q["script"]
        indexes = [0, 1, 2, 3, 4, 7, 5, 6]
        changes = [script[k] for k in indexes]
        ref = q["rows"][8:16]
        seen = {}
        control = []
        for k in indexes:
            row = ref[k][:]
            label = k if row[3] < 0 else row[3]
            row[3] = seen.get(label, -1)
            seen.setdefault(label, len(control))
            control.append(row)
        keys = [j if t[3] < 0 else t[3] for j, t in enumerate(control)]
        _a, _b, _c, R = one((i, 1, 3, changes, control, 3))
        from functools import cache

        classes = sorted(set(keys))
        rates = {k: {tuple(sorted(t)): v for t, v in R[k][2][-1][0]} for k in classes}
        pool = {k: sorted(set(R[k][2][1] + list(R[k][2][2]))) for k in classes}
        base = sum(r[1][0][1] for r in R)

        @cache
        def price(k, steps, rates=rates, pool=pool):
            dp = {(): 0}
            for w in steps:
                nxt = {}
                for have, cost in dp.items():
                    for buy in combinations([x for x in pool[k] if x not in have], w):
                        save = tuple(sorted(have + buy))
                        y = (
                            cost
                            - rates[k][have]
                            + sum(16 + (t.bit_count() + 1) // 2 for t in buy)
                        )
                        nxt[save] = min(nxt.get(save, 10**18), y)
                dp = nxt
            return min(dp.values(), default=10**18)

        def evaluate(K, base=base, price=price, classes=classes):
            dates = [{}, {}]
            for j in range(7):
                if not all(K[x] in K[x + 1 :] for x in (j, j + 1)):
                    continue
                for a in (1, 2):
                    for extra in [None] + [
                        x
                        for x, k in enumerate(K)
                        if x not in (j, j + 1) and k in K[x + 1 :]
                    ]:
                        work = [0] * 8
                        work[j : j + 2] = a, 3 - a
                        if extra is not None:
                            work[extra] = 1
                        z = base + sum(
                            price(k, tuple(w for h, w in zip(K, work) if k == h))
                            for k in classes
                        )
                        for d in dates[int(extra is not None) :]:
                            d[j + 1] = min(d.get(j + 1, 10**18), z)
            return [
                [min(d.values()), [j for j in d if d[j] == min(d.values())]]
                if d
                else None
                for d in dates
            ]

        control = evaluate(keys)
        assert [x for x in control for _ in range(4)] == next(
            r[-1] for r in previous("versions") if r[0] == i
        )
        swaps = []
        for x, y in combinations(range(8), 2):
            if keys[x] == keys[y]:
                continue
            K = keys[:]
            K[x], K[y] = K[y], K[x]
            changes = sum(
                (keys[u] == keys[v]) != (K[u] == K[v])
                for u, v in combinations(range(8), 2)
            )
            swaps.append([x, y, changes, evaluate(K)])
        log.append([keys, control, swaps])
    return log
