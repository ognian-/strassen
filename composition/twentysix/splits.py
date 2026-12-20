"""Close residual freedom over both legs on XXV and XXVI retained paths."""

from collections import Counter
from ..twentytwo.steering import tensor, completion, variants, encode
from .common import get, batch


def run(times, inputs):
    hosts = {
        k: [list(map(int, l.split())) for l in encode(v).splitlines()]
        for k, v in variants()
    }
    jobs = [[], []]
    sizes = Counter()
    for year, data in [(25, get("nine")), (26, get("nine", inputs))]:
        for k, r in data.items():
            for m, _, why, num, i, u, j, w, _ in r:
                if why or not num:
                    continue
                t = [a for l, a in enumerate(hosts[k]) if m >> l & 1]
                q = completion(t, [(i, u), (j, w)])
                if len(q) > 14:
                    continue
                assert len(q) >= 11
                sizes[year, int(i != j), len(q)] += 1
                jobs[int(i != j)].append((k, [m, i, u, j, w, len(q), *sum(q, [])]))
    same = batch("splits", jobs[0], times.setdefault("same", {}), 3)
    mixed = batch("direct", jobs[1], times.setdefault("mixed", {}), 3)
    hits = []
    previous = {
        (k, v[0]): v for k, rows in get("direct", inputs)["rows"].items() for v in rows
    }
    for mode, groups in enumerate((same, mixed)):
        for k, data in groups.items():
            for v in data:
                m = v[0]
                if mode:
                    if (k, m) in previous:
                        assert previous[k, m] == v
                    if v[1] > 14:
                        continue
                    rows = v[13:]
                else:
                    if not v[4]:
                        continue
                    rows = v[5:]
                witness = [rows[i : i + 3] for i in range(0, len(rows), 3)]
                t = [a for l, a in enumerate(hosts[k]) if m >> l & 1]
                assert len(witness) <= 14 and tensor(t) == tensor(witness)
                hits.append([k, m, witness])
    return dict(sizes=sorted(sizes.items()), same=same, mixed=mixed, hits=hits)
