"""One spare probe travelling in the union of the planar sectors."""

from ..twentynine.search import p
from ..twentynine.search import run as explain
from .common import earlier, old


def run(times, inputs):
    panel = earlier("probes")["joint"]["keyed"]
    costs = p.get("probes", p.XXVI)["costs"]
    graph = [set() for _ in costs]
    for edges in p.planar.edges(6).values():
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
    out = []
    for tag in ("unit", "priced"):
        active = panel[tag]["panel"]
        lose = {}
        for i in active:
            held = sum(1 << j for j in active if j != i)
            missed = [x for x in panel["minimal"] if not held & x]
            assert missed
            lose[i] = [j for j in range(len(costs)) if all(x >> j & 1 for x in missed)]
            assert i in lose[i]
        options = []
        for depot in range(len(costs)):
            dist = {depot: 0}
            q = [depot]
            for a in q:
                for b in sorted(graph[a]):
                    if b not in dist:
                        q.append(b)
                        dist[b] = dist[a] + 1
            if not all(any(j in dist for j in v) for v in lose.values()):
                continue
            menu = [
                min(
                    (dist[j] + (1 if tag == "unit" else costs[j]), dist[j], j, i)
                    for j in v
                    if j in dist
                )
                for i, v in lose.items()
            ]
            options.append(
                [max(r[0] for r in menu), sum(r[0] for r in menu), depot, menu]
            )
        out.append([tag, panel[tag]["bill"], min(options)])
    import json

    assert json.loads(json.dumps(explain({}, inputs))) == old("search")
    return out
