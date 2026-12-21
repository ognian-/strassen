"""Price a class address for every failed joint transported pair."""

from collections import defaultdict, deque

from ..twentysix.transport import instance, quotient
from .common import XXV, get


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
    from functools import cache
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from ..nine.matrix import build
    from .common import HERE

    cols = list(columns)
    data.extend(
        [len(cols), *(sum((v >> t & 1) << j for j, t in enumerate(piv)) for v in cols)]
    )
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "transport", HERE)], input=" ".join(map(str, data)), text=True
        )
    total, *masks = map(int, raw.split())

    def purchase(mask):
        forms = [(0, 0)]
        for i, col in enumerate(cols):
            if mask >> i & 1:
                forms.extend([(s ^ col, a | columns[col]) for s, a in forms])
        choices = {}
        for i, (x, a) in enumerate(forms):
            for y, b in forms[:i]:
                h = ok.get(x, 0) & ok.get(y, 0) & ok.get(x ^ y, 0)
                if h:
                    choices.setdefault(h, [a, b])

        @cache
        def cover(m):
            if not m:
                return ()
            return min(((x, *cover(m & ~x)) for x in choices if x & m & -m), key=len)

        path = cover((1 << len(rows)) - 1)
        return len(path), [[x, *choices[x]] for x in path]

    size, pairs = min(map(purchase, masks))
    for j, (label, (_, _, verify)) in enumerate(rows):
        verify(next([a, b] for h, a, b in pairs if h >> j & 1))
    return dict(
        visited=total,
        purchases=len(masks),
        cost=masks[0].bit_count(),
        classes=size,
        pairs=pairs,
        labels=[v for v, _ in rows],
    )


def run(times, inputs):
    panel = get("transport", XXV)
    from .common import XXVI

    old = get("transport", XXVI)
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
            sol["prior"] = dict(
                (tuple(k), [len(v["classes"]), v["fee"]])
                for k, v in get("transport")["results"]
            )[tuple(key)]
            results.append([key, sol])
        else:
            for c, (_, _, check) in rows:
                check(res["pair"])
    return dict(
        results=results,
        controls=[len(old["individual"]), len(old["joint"]) - len(results)],
    )
