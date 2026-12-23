"""Relocate an exact replacement after a single primary failure."""

from ..thirtynine.common import get
from ..thirtythree import union
from ..thirty.union import maximal
from functools import cache, partial


def check(
    panel_id, rows, arrivals, groups, graph, domain, allowed, cover, destinations
):
    result = []
    for j, core, cap, _, edges, _, fail, drops in rows:
        edges = [(v, w, k) for v in core for w in core for k in domain(v)[5].get(w, ())]
        assert all(core.index(a) < core.index(b) for a, b, k in edges)

        @cache
        def preimage(v, w, k, packets):
            masks, idx, *_ = domain(v)
            wi = domain(w)[1]
            return maximal(
                sum(((p >> wi[m | 1 << k]) & 4095) << idx[m] for m in masks)
                for p in packets
            )

        outside = {
            v: [
                (groups[v].index(destinations[v][i]), domain(v)[2](packet))
                for i, (src, packet) in enumerate(arrivals[v])
                if src not in core
            ]
            for v in core
        }

        from ..fortytwo.common import get as archive

        retained = next(t for t in archive("union")[panel_id] if t[0] == j)
        trials = []
        for split, _, best in retained[-1]:
            if best is None:
                continue
            bank = {v: tuple(g) for v, g, _ in best[1]}
            # Every original packet remains routed to the original primary
            # unless that primary fails. At the failed vertex take a full
            # replacement, selected only after the loss is known.
            tests = []
            internal = {v: [] for v in core}
            for a, w, k in edges:
                masks, idx, *_ = domain(a)
                wi = domain(w)[1]
                for i, p in enumerate(bank[a]):
                    # Keep each labelled incoming arc, including duplicates.
                    targets = [
                        j
                        for j, t in enumerate(bank[w])
                        if all(
                            not ((p >> idx[m]) & 4095) & ~((t >> wi[m | 1 << k]) & 4095)
                            for m in masks
                        )
                    ]
                    assert targets
                    internal[w].append([a, k, i, targets])
            for v, g, (_, ids) in best[1]:
                menu, need = allowed(v, tuple(core))
                for a, w, k in edges:
                    if a == v:
                        menu = maximal(
                            x & y for x in menu for y in preimage(v, w, k, bank[w])
                        )
                duties = [list() for _ in g]
                for d, p in outside[v]:
                    i = ids.index(d)
                    assert not p & ~g[i]
                    duties[i].append(p)
                for p in need:
                    i = next(i for i, h in enumerate(g) if not p & ~h)
                    duties[i].append(p)
                trials_v = []
                for i, b in enumerate(g):
                    # An exact clone provides the second destination for all
                    # its incoming arcs and inherits the outgoing routes.
                    assert any(not b & ~x for x in menu)
                    assert all(not p & ~b for p in duties[i])
                    for a, w, k in edges:
                        if a == v:
                            assert any(not b & ~h for h in preimage(a, w, k, bank[w]))
                    assigned = [(a, k, j) for a, k, j, t in internal[v] if t[0] == i]
                    critical = [(a, k, j) for a, k, j, t in internal[v] if t == [i]]
                    # Check all primary arcs against survivors and replacement.
                    live = list(g)
                    live[i] = b
                    for a, k, j, t in internal[v]:
                        source = bank[a][j]
                        assert not source & ~preimage(a, v, k, (live[t[0]],))[0]
                    trials_v.append(
                        [ids[i], len(duties[i]), len(assigned), len(critical)]
                    )
                tests.append([v, internal[v], trials_v])
            trials.append([split, tests])
        result.append([j, trials])
    return result


def run(times, inputs):
    z = get("union")
    out = union.run(
        times,
        inputs,
        [partial(check, i, t) for i, (_, t) in enumerate(z)],
        record_destinations=True,
    )
    return [t["records"] for t in out]
