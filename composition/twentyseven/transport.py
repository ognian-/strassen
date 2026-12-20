"""Price a class address for every failed joint transported pair."""

from collections import defaultdict, deque
from ..twentysix.transport import instance, quotient
from .common import get, XXV


def partition(n, rows):
    # Functional signatures on the union of constraints. BFS buys minimum raw weight.
    vec = sorted(
        {x for _, (_, ds, _) in rows for pair in ds for x in pair}
        | {a for _, (a, _, _) in rows}
    )
    bits = {v: 1 << i for i, v in enumerate(vec)}
    table = [(bits[a], [(bits[x], bits[y]) for x, y in ds]) for _, (a, ds, _) in rows]
    columns = {}
    for i in range(n):
        k = sum(bits[v] for v in vec if v >> i & 1)
        if k:
            columns.setdefault(k, 1 << i)
    pool = {0: 0}
    q = deque([0])
    levels = defaultdict(list)
    while q:
        u = q.popleft()
        for v, raw in columns.items():
            r = u ^ v
            if r not in pool:
                pool[r] = pool[u] ^ raw
                q.append(r)
        allowed = sum(
            1 << pos
            for pos, (a, ds) in enumerate(table)
            if not a & u and all((x | y) & u for x, y in ds)
        )
        if allowed:
            levels[pool[u].bit_count()].append((u, allowed))
    # Projection onto pivot positions is injective on the signature space.
    piv = {}
    for v in columns:
        x = v
        while x:
            t = x.bit_length() - 1
            if t not in piv:
                piv[t] = x
                break
            x ^= piv[t]
    assert len(pool) == 1 << len(piv)
    lookup = {sum((x >> t & 1) << j for j, t in enumerate(piv)): x for x in pool}
    assert len(pool) == len(lookup)
    ok = {u: m for v in levels.values() for u, m in v}
    data = [len(pool), len(rows)]
    for i, x in lookup.items():
        data.extend([i, ok.get(x, 0), pool[x].bit_count()])
    from tempfile import TemporaryDirectory
    from subprocess import check_output
    from .common import HERE
    from ..nine.matrix import build

    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "transport", HERE)], input=" ".join(map(str, data)), text=True
        )
    stats, *values = [list(map(int, line.split())) for line in raw.splitlines()]
    winners = {m: [w, pool[lookup[x]], pool[lookup[y]]] for m, w, x, y in values}
    # Minimize number of classes, then sum of their two raw support sizes.
    from functools import cache

    @cache
    def best(mask):
        if not mask:
            return (0, 0, ())
        return min(
            (cnt + 1, fee + w, (m, *s))
            for m, (w, _, _) in winners.items()
            if m & (mask & -mask)
            for cnt, fee, s in [best(mask & ~m)]
        )

    allmask = (1 << len(rows)) - 1
    # First test two classes via the cheapest superset of every complement.
    sup = [(10000, 0)] * (1 + allmask)
    for m, (w, _, _) in winners.items():
        sup[m] = (w, m)
    for j in range(len(rows)):
        bit = 1 << j
        for m in range(1 + allmask):
            if not m & bit and sup[m | bit] < sup[m]:
                sup[m] = sup[m | bit]
    assert sup[allmask][0] == 10000
    fee, a, b = min(
        (w + sup[allmask ^ m][0], m, sup[allmask ^ m][1])
        for m, (w, _, _) in winners.items()
    )
    if b:
        count, choice = 2, (a, b)
    else:
        count, fee, choice = best(allmask)
    covered = 0
    groups = []
    for mask in choice:
        keep = mask & ~covered
        covered |= mask
        w, x, y = winners[mask]
        ids = []
        for i, (label, (_, _, verify)) in enumerate(rows):
            if keep >> i & 1:
                ids.append(label)
                verify([x, y])
        groups.append([ids, w, x, y])
    return dict(
        classes=groups,
        fee=fee,
        address=(count - 1).bit_length(),
        states=len(pool),
        trials=stats,
        masks=len(winners),
        table=best.cache_info().currsize,
    )


def run(times, inputs):
    panel = get("transport", XXV)
    old = get("transport")
    failed = {tuple(key) for key, n, v in old["joint"] if v.get("impossible")}
    cases = {}
    together = defaultdict(list)
    index = iter(old["individual"])
    for k, kind, m, c, ok, row in panel["records"]:
        if k not in cases:
            cases[k] = instance(k)
        n, t, drop = quotient(cases[k], m)(c)
        for d in (6, 13, 14):
            item = drop(d)
            tag, typ, z, u, b, res = next(index)
            assert [tag, typ, z, u, b] == [k, kind, m, c, d]
            item[-1](res["pair"])
            together[k, m, d, n].append((c, item))
    assert not list(index)
    results = []
    for key, n, res in old["joint"]:
        rows = together[tuple(key)]
        assert len(rows) == n
        if tuple(key) in failed:
            sol = partition(key[-1], rows)
            assert sol["states"] == res["visited"]
            results.append([key, sol])
        else:
            for c, (_, _, check) in rows:
                check(res["pair"])
    return dict(
        results=results,
        controls=[len(old["individual"]), len(old["joint"]) - len(results)],
    )
