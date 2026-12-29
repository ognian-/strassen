"""A small independent compulsory-pair certificate lifted to the actual rays."""

from . import sevenbank as b
from ._seeds7 import BASED, COMMON
from ._threeprices import SECTORS, geometry


def transport():
    labels = [1 + 49 * (i // 36) + i % 36 for i in range(216)]
    codes = {p: i for i, p in enumerate(labels)}
    out = [[codes[row[i - 1]] for i in labels] for row in b.symfaces.site_table(7)]
    group = {tuple(SECTORS.index(r[36 * i] // 36) for i in SECTORS) for r in out}
    assert group == {
        tuple((k + s * i) % 6 for i in range(6)) for s in (-1, 1) for k in range(6)
    }
    for row in out:
        for i, j in enumerate(row):
            assert (i % 36 < 25) == (j % 36 < 25) and i // 36 == row.index(
                36 * (j // 36)
            ) // 36
    return codes, out


def marks(code, read, codes):
    paths = b.circuits(b.lift(7, code, 0))
    targets = [b.necklace(t) for t in paths]
    raw = [read(e) for e in paths]
    assert not b.collision(raw, paths)
    assert not b.collision(map(b.conjugacy, raw), targets)
    out = {}
    for k in sorted({abs(x) for r in raw for x in r}):
        reduced = [b.reduce_word(x for x in r if abs(x) != k) for r in raw]
        pair = b.collision(reduced, paths)
        cycle = b.collision(map(b.conjugacy, reduced), targets)
        if pair or cycle:
            out[codes[k]] = (pair, cycle)
    return len(paths), out


def collect():
    codes, images = transport()
    read = b.ray_reader(7, [x[0] for x in b.cells(7)])
    records = {s: marks(s, read, codes) for s in sorted(set(BASED) | set(COMMON))}
    out = []
    for seeds, both in [(BASED, False), (COMMON, True)]:
        graph = [0] * 216
        cards = []
        for s in seeds:
            h, sites = records[s]
            take = [i for i, (p, q) in sites.items() if p and (q or not both)]
            assert len(take) >= 2
            cards.append([s, h, take])
            for perm in images:
                demand = [perm[i] for i in take]
                mask = sum(1 << j for j in demand)
                for i in demand:
                    graph[i] |= mask
        assert min(graph) > 0
        edges = (sum(v.bit_count() for v in graph) - 216) // 2
        out.append({"details": cards, "edges": edges, "graph": graph})
    return out


def run(times, inputs):
    results = collect()
    geometry(results[0]["graph"])
    return results
