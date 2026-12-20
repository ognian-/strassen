"""Post hoc. Recombine before lifting an exchanged expression."""

from collections import Counter
from .resplit import tensor, completion, variants, encode, get, batch, changes


def run(times, inputs):
    panel = get("resplit", inputs)
    hosts = {
        k: [list(map(int, line.split())) for line in encode(v).splitlines()]
        for k, v in variants()
    }
    tasks = {}
    for k, key, tag, d in panel["shortened"]:
        m, i, u, j, w = key
        t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
        q = completion(t, [(i, u), (j, w)])
        v = next(x for ref, x in changes(q) if tuple(tag) == ref)
        z = sorted(completion(v, []))
        assert tensor(q) == tensor(z) and 11 <= len(z) == d < len(q)
        tasks.setdefault((k, m), {})[tuple(sum(z, []))] = [k, key, tag, d]
    order = {}
    jobs = []
    for (k, m), rows in tasks.items():
        data = []
        for z, info in rows.items():
            order.setdefault(k, []).append(info)
            data.extend([*info[1], info[-1], *z])
        jobs.append((k, data))
    raw = batch("resplit", jobs, times, 2)
    result = []
    hits = []
    sizes = Counter()
    for k, records in order.items():
        for (_, key, tag, d), (m, ra, rb, tested, *v) in zip(
            records, raw[k], strict=True
        ):
            assert m == key[0]
            sizes[d] += 1
            if v:
                t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
                expr = list(zip(*[iter(v)] * 3))
                assert len(expr) <= 14 and tensor(t) == tensor(expr)
                hits.append([k, m, expr])
            result.append([k, m, tag, d, ra, rb, tested])
    return dict(records=result, hits=hits, sizes=sizes)
