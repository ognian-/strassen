"""Check a fixed local spare across failures of individual primary hosts."""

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

        from .common import get as archive

        retained = next(t for t in archive("union")[panel_id] if t[0] == j)
        trials = []
        for split, _, best in retained[-1]:
            if best is None:
                continue
            bank = {v: tuple(g) for v, g, _ in best[1]}
            tests = []
            for v, g, (_, ids) in best[1]:
                # All exterior packets have fixed primary destinations.
                assert all(
                    any(z == a and not m & ~b for z, b in zip(ids, g))
                    for a, m in outside[v]
                )
                menu, need = allowed(v, tuple(core))
                for a, w, k in edges:
                    if a == v:
                        menu = maximal(
                            x & y for x in menu for y in preimage(v, w, k, bank[w])
                        )
                duties = []
                for b in g:
                    missing = [
                        x for x in need if not any(x & ~h == 0 for h in g if h != b)
                    ]
                    duties.append(missing)
                # A spare always remains at this node. Keep every other primary.
                shifts = []
                for spare in menu:
                    packets = [
                        len(
                            [
                                1
                                for a, m in outside[v]
                                if a == i
                                and not any(
                                    m & ~u == 0
                                    for u in [
                                        spare,
                                        *[b for b, k in zip(g, ids) if k != i],
                                    ]
                                )
                            ]
                        )
                        for i in ids
                    ]
                    uncovered = [sum(bool(x & ~spare) for x in req) for req in duties]
                    shifts.append(
                        [
                            sum(bool(x + y) for x, y in zip(packets, uncovered)),
                            sum(packets),
                            sum(uncovered),
                            spare,
                            packets,
                            uncovered,
                        ]
                    )
                tests.append(
                    [
                        v,
                        len(g),
                        list(map(len, duties)),
                        min(shifts),
                        [min(q[4][i] + q[5][i] for q in shifts) for i in range(len(g))],
                    ]
                )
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
