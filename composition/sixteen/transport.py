"""Proper edge subsets on the original lifts."""

import json
from itertools import combinations
from time import perf_counter
from ..thirteen import transport as b


def subgraphs(spaces, h):
    for n in range(3, len(spaces) + 1):
        for ids in combinations(range(len(spaces)), n):
            if len({len(spaces[i]) for i in ids}) > 1:
                continue
            local = [e for e, (i, j) in enumerate(h) if i in ids and j in ids]
            if n > 5 and n != len(spaces):
                continue
            for m in range(n if n <= 5 else max(n, len(local) - 1), len(local)):
                for subset in combinations(local, m):
                    pairs = [list(h)[j] for j in subset]
                    reach = {ids[0]}
                    for _ in ids:
                        for i, j in pairs:
                            if i in reach or j in reach:
                                reach.update([i, j])
                    if len(reach) == n:
                        yield (
                            ids,
                            sum(1 << j for j in subset),
                            {(ids.index(i), ids.index(j)): h[i, j] for i, j in pairs},
                        )


def run(times, inputs):
    panel = json.loads((b.TEN / "transport.json").read_text())
    saved = json.loads((b.ARCHIVE / "transport.json").read_text())
    result = {}
    for k, r in panel.items():
        t = perf_counter()
        _, spaces, h = b.data(r)
        graphs = []
        seen = 0
        for ids, mask, edges in subgraphs(spaces, h):
            opts = [saved[k]["options"][i] for i in ids]
            w = [spaces[i] for i in ids]
            cases = []
            for section in b.sections(opts, edges):
                for trial in range(30):
                    seed = 160000 + seen + trial * 1000000
                    f = b.glue(w, edges, r["reading"], section, seed)
                    if f is not None:
                        break
                seen += 1
                code = -1 if f is None else seed if f else 0
                cases.append([code, *[g.index(x) for g, x in zip(opts, section)]])
            graphs.append([ids, mask, cases])
        result[k] = dict(graphs=graphs, sections=seen)
        times[k] = perf_counter() - t
    return result
