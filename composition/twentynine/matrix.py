"""Third exchange and continuation to every subset on the forced leg."""

from pathlib import Path

from ..twentyeight.common import batch
from ..twentysix.matrix import forced
from .common import old


def run(times, inputs):
    panel = old("matrix")
    table = {(k, m): (s, u, v) for k, (m, s, u, n, *v) in forced()}
    jobs = []
    for k, m, _, _, rows in panel:
        s, u, v = table[k, m]
        jobs.append((k, [m, s, u, *v, len(rows), *sum(rows, [])]))
    raw = batch("basis", jobs, times, 4, Path(__file__).parent)
    before = {(k, m): len(rows) for k, m, _, _, rows in panel}
    out = []
    for k, records in raw.items():
        for r in records:
            assert len(r) == 17 + 4 * r[8]
            if before[k, r[0]]:
                assert r[1] == r[5] == before[k, r[0]]
            out.append(
                dict(
                    host=k,
                    mask=r[0],
                    previous=before[k, r[0]],
                    survive=r[1:9],
                    tested=r[10:17],
                    passed=[r[j : j + 4] for j in range(17, len(r), 4)],
                )
            )
    return out
