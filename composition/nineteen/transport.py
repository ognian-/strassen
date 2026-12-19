"""Connected cyclic eight-vertex subgraphs and four-edge deletions on full lifts."""

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from time import perf_counter

from ..thirteen import transport as b


def subgraphs(spaces, h, first=0, last=3, full=4):
    for n in range(3, len(spaces) + 1):
        for ids in combinations(range(len(spaces)), n):
            if len({len(spaces[i]) for i in ids}) > 1:
                continue
            local = [e for e, (i, j) in enumerate(h) if i in ids and j in ids]
            if n != 8 and n != len(spaces):
                continue
            for m in (
                range(max(n, len(local) - last), len(local) - first + 1)
                if n == 8
                else range(max(n, len(local) - full), len(local) - full + 1)
            ):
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


def replay(job):
    ids, mask, edges, w, reading, sections, offset = job
    cases = []
    for seen, (section, indices) in enumerate(sections, offset):
        for trial in range(30):
            seed = 190000 + seen + trial * 1000000
            f = b.glue(w, edges, reading, section, seed)
            if f is not None:
                break
        code = -1 if f is None else seed if f else 0
        cases.append([code, *indices])
    return [ids, mask, cases]


def run(times, inputs, deletions=(0, 3, 4)):
    panel = json.loads((b.TEN / "transport.json").read_text())
    saved = json.loads((b.ARCHIVE / "transport.json").read_text())
    result = {}
    for k, r in panel.items():
        t = perf_counter()
        _, spaces, h = b.data(r)
        graphs = []
        seen = 0
        for ids, mask, edges in subgraphs(spaces, h, *deletions):
            opts = [saved[k]["options"][i] for i in ids]
            w = [spaces[i] for i in ids]
            choices = [(s, [g.index(x) for g, x in zip(opts, s)]) for s in b.sections(opts, edges)]
            graphs.append((ids, mask, edges, w, r["reading"], choices, seen))
            seen += len(choices)
        if graphs:
            with ProcessPoolExecutor(6) as pool:
                graphs = list(pool.map(replay, graphs, chunksize=8))
        result[k] = dict(graphs=graphs, sections=seen)
        times[k] = perf_counter() - t
    return result
