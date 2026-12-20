"""Lift each size-eleven path back to its original tensor, one quotient at a time."""

from ..twentytwo.steering import tensor, completion, variants, encode
from .common import get, batch


def run(times, inputs):
    hosts = {
        k: [list(map(int, l.split())) for l in encode(v).splitlines()]
        for k, v in variants()
    }
    jobs = []
    table = {}
    groups = []
    for year, data in [(25, get("nine")), (26, get("nine", inputs))]:
        size = 0
        for k, r in data.items():
            for m, _, why, n, i, u, j, w, _ in r:
                if why or not n:
                    continue
                t = [a for l, a in enumerate(hosts[k]) if m >> l & 1]
                q = completion(t, [(i, u), (j, w)])
                if len(q) != 11:
                    continue
                table[k, m] = tensor(t)
                jobs.append((k, [m, i, u, j, w, 11, *sum(q, [])]))
                size += 1
        groups.append([year, size])
    assert groups[0][1] == 111
    result = batch("direct", jobs, times, 3)
    for k, data in result.items():
        for m, best, visits, *tail in data:
            hist = tail[:10]
            assert sum(hist) == 2048 and visits == sum(
                h * (1 << (11 + i)) for i, h in enumerate(hist[:4])
            )
            rows = [tail[j : j + 3] for j in range(10, len(tail), 3)]
            if visits:
                assert len(rows) == best and tensor(rows) == table[k, m]
            else:
                assert best == 99
    return dict(groups=groups, rows=result)
