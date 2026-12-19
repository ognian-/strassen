"""Check each local section class on equal-rank induced subgraphs."""

import json
from itertools import combinations, product
from time import perf_counter

from ..thirteen import transport as b


def run(times, inputs):
    panel = json.loads((b.TEN / "transport.json").read_text())
    points = [b.t.atom_mask(b.t.SHAPE, p) for p in product(range(1, 16), repeat=3)]
    result = {}
    for k, r in panel.items():
        t = perf_counter()
        cols, spaces, h = b.data(r)
        opts = [[x for x in points if b.t.pair(r["reading"], x) and not b.dot(x, c)] for c in cols]
        if not all(opts):
            raise ArithmeticError("empty")
        graphs = []
        seen = 0
        for n in range(3, len(spaces) + 1):
            for ids in combinations(range(len(spaces)), n):
                if len({len(spaces[i]) for i in ids}) > 1:
                    continue
                edges = {
                    (ids.index(i), ids.index(j)): v
                    for (i, j), v in h.items()
                    if i in ids and j in ids
                }
                if len(edges) < n:
                    continue
                reach = {0}
                for _ in range(n):
                    for i, j in edges:
                        if i in reach or j in reach:
                            reach.update([i, j])
                if len(reach) != n:
                    continue
                w = [spaces[i] for i in ids]
                cases = []
                for section in b.sections([opts[i] for i in ids], edges):
                    seed = 150000 + seen
                    seen += 1
                    for trial in range(20):
                        f = b.glue(w, edges, r["reading"], section, seed + 1000000 * trial)
                        if f is not None:
                            break
                    code = -1 if f is None else seed + 1000000 * trial if f else 0
                    cases.append([code, *[opts[i].index(x) for i, x in zip(ids, section)]])
                graphs.append(dict(vertices=ids, edges=len(edges), cases=cases))
        result[k] = dict(graphs=graphs, sections=seen)
        times[k] = perf_counter() - t
    return result
