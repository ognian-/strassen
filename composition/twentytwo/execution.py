"""Frozen decisions with charged probes on fresh batches."""

from ..campaign21 import ARCHIVE
from ..seventeen.execution import old, price


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=1072, starts=(1104, 1136))


def run(times, inputs):
    gaps = (6, 9)
    switches = (8, 15, 12, 10, 7, 9, 13, 16, 6, 11, 17, 14)
    streams = old.previous.run(times, inputs, start_seed=22001, switches=switches)

    def score(row, p, s):
        cost, visits = price(row, (p, p))
        setup = row["training"]
        active = None
        probes = work = 0
        for i, (a, b, c, d, yes) in enumerate(row["batches"]):
            if not i % p:
                probes += a + b
                active = yes
            work += d if active else c
        assert setup + probes + work == cost
        return dict(
            period=p,
            probes=visits,
            accept=[row["batches"][j][-1] for j in visits],
            delay=next((v - s for v in visits if v >= s), None),
            probe_nodes=probes,
            work=work,
            total=cost,
        )

    for row, s in zip(streams, switches, strict=True):
        row.update(switch=s, policies=[score(row, p, s) for p in gaps])
        assert [price(row, (j, j))[0] for j in (24, 1)] == row["nodes"][1:]
    return dict(
        periods=gaps,
        streams=streams,
        totals=[sum(r["policies"][j]["total"] for r in streams) for j in range(2)],
        controls=[sum(r["nodes"][j] for r in streams) for j in range(3)],
    )
