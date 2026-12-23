"""Further quotient on the remaining four-dimensional supplier side."""

from itertools import product
from pathlib import Path

from ..fortythree.suppliers import batch, earlier
from .common import get, past


def run(times, inputs):
    panel = earlier("supplier")
    out = []
    for i, count, old, rows in get("matrix"):
        rec = panel["records"][i][1]
        name = next(r[0] for r in past(43, "suppliers") if r[1] == i)
        data = []
        hosts = []
        for a, b, c, *z in rows:
            if any(z[1:6:2]):
                continue
            space = {a * u ^ b * v ^ c * w for u, v, w in product(range(2), repeat=3)}
            reps = sorted({min(x ^ y for y in space) for x in range(128)} - {0})
            assert len(reps) == 15
            for d in reps:
                data.extend([a, b, c, d])
            hosts.append([a, b, c, z[-1], reps])
        checks = batch(
            "further", [(name, rec + data)], times, 1, Path(__file__).parent
        )[name]
        assert len(checks) == 15 * len(hosts)
        rejected = 0
        for j, h in enumerate(hosts):
            records = checks[15 * j : 15 * j + 15]
            assert all(t[:3] == h[:3] for t in records)
            h.append([t[3:] for t in records])
            if any(any(t[4:9:2]) for t in records):
                rejected += h[3]
        out.append([i, count - old, rejected, hosts])
    return out
