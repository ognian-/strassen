"""Action-labelled cycle tests before the paid third scan."""

from random import Random

from ..persistence_pilot import homology
from .larch import B, load


def decorate(menu):
    # Undirected disjunction over legal orders. Vary only the allowed quote.
    levels = sorted({r["quote"] for r in menu.values()})
    loops = {k: [] for k in menu}
    graph = {k: [] for k in menu}
    for cutoff in levels[:3]:

        def edges(h):
            return {tuple(sorted(k)) for k, v in menu.items() if v["quote"] <= h}

        early, late = edges(cutoff), edges(cutoff + 1)
        full = homology(24, early, late)
        stats = {}
        for (u, v), entry in menu.items():
            edge = tuple(sorted((u, v)))
            if edge not in stats:
                left, right = early - {edge}, late - {edge}
                a, b, r = homology(24, left, right)
                # With the target fixed, does a surviving class require this edge?
                through = homology(24, left, late)[2] if edge in early else full[2]
                stats[edge] = [
                    full[0][1] - a[1],
                    full[1][1] - b[1],
                    full[2] - r,
                    full[2] - through,
                ]
            loops[u, v].extend(stats[edge])
            for E in (early, late):
                U = {a ^ b ^ u for a, b in E if u in (a, b)}
                V = {a ^ b ^ v for a, b in E if v in (a, b)}
                graph[u, v].extend([int(edge in E), len(U), len(V), len(U & V)])
    rng = Random(320)
    shuffled = list(loops.values())
    rng.shuffle(shuffled)
    for k, z in zip(menu, shuffled):
        a, b = graph[k], loops[k]
        a.extend([0] * (24 - len(a)))
        b.extend([0] * (12 - len(b)))
        menu[k].update(degree=a, cycles=b, both=a + b, shuffle=z)
    return sum(any(v) for v in loops.values())


def run(times, inputs):
    load()
    import a15_temporal as t
    import a15_temporal_actions as a

    # The A15 reader checks every legal pair, its price, ties and probe count.
    prior = t.MODES, a.MODES
    try:
        data = a.dataset(B / "founder", "pair")
        count = sum(decorate(v[2]) for v in data.values())
        t.MODES = a.MODES = ["degree", "cycles", "both", "shuffle"]
        rows = list(a.decisions(data, "pair"))
    finally:
        t.MODES, a.MODES = prior
    assert len(rows) == 630 and all(r[13] == 22 for r in rows)
    return dict(rows=rows, nonzero=count, orders=sum(len(v[2]) for v in data.values()))
