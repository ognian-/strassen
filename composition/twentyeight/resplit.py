"""Every elementary rank-two basis exchange on the retained quotients."""

from collections import Counter
from itertools import combinations

from ..twentytwo.steering import completion, encode, tensor, variants
from .common import ARCHIVE, XXV, XXVI, batch, get


def changes(q):
    yield (-1, -1, -1), q
    for a, b in combinations(range(len(q)), 2):
        for leg in range(3):
            if q[a][leg] != q[b][leg]:
                continue
            for i, j in [(a, b), (b, a)]:
                z = [v[:] for v in q]
                p, r = (leg + 1) % 3, (leg + 2) % 3
                z[i][p] ^= q[j][p]
                z[j][r] ^= q[i][r]
                assert all(z[i]) and all(z[j])
                yield (i, j, leg), z


def run(times, inputs):
    hosts = {
        k: [list(map(int, line.split())) for line in encode(v).splitlines()]
        for k, v in variants()
    }
    tasks = [[], []]
    sizes = Counter()
    controls = get("splits", XXVI)
    prior = {(k, r[0]): r for k, v in controls["same"].items() for r in v}
    for year, path in [(25, XXV), (26, XXVI), (27, ARCHIVE), (28, inputs)]:
        for host, rows in get("nine", path).items():
            for m, _, why, num, i, u, j, w, _ in rows:
                if why or not num:
                    continue
                t = [a for pos, a in enumerate(hosts[host]) if m >> pos & 1]
                q = completion(t, [(i, u), (j, w)])
                if len(q) > 14:
                    continue
                assert len(q) >= 11
                tasks[int(len(q) > 11)].append((year, host, [m, i, u, j, w], q))
    assert sum(y < 27 for y, *_ in tasks[0]) == 206
    results = []
    hits = []
    reduced = []
    for group in tasks:
        jobs = []
        order = {}
        for y, k, key, q in group:
            data = []
            ids = []
            goal = tensor(q)
            for tag, z in changes(q):
                assert tensor(z) == goal
                if tag[0] >= 0:
                    shorter = completion(z, [])
                    if len(shorter) < len(q):
                        reduced.append([k, key, tag, len(shorter)])
                data.extend([*key, len(z), *sum(z, [])])
                ids.append(tag)
            jobs.append((k, data))
            order.setdefault(k, []).append((y, key, len(q), ids))
        reports = batch("resplit", jobs, times.setdefault(str(len(results)), {}), 2)
        for k, runs in order.items():
            raw = iter(reports[k])
            for y, key, n, ids in runs:
                m, i, u, j, w = key
                record = []
                for tag in ids:
                    a, rx, ry, visits, *win = next(raw)
                    assert m == a
                    if tag[0] < 0 and y < 27:
                        assert not win
                        if i == j:
                            assert [rx, ry] == prior[k, m][2:4]
                    if win:
                        t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
                        v = list(zip(*[iter(win)] * 3))
                        assert len(v) <= 14 and tensor(t) == tensor(v)
                        hits.append([k, m, tag, v])
                    sizes[y, n, int(i != j), int(tag[0] >= 0)] += 1
                    record.append([*tag, rx, ry, visits])
                results.append([y, k, key, n, record])
            assert not list(raw)
    controls = get("resplit")
    old = {(y, k, t[0]): r for y, k, t, d, r in controls["records"]}
    assert {(y, k, t[0]): r for y, k, t, d, r in results if y < 28} == old
    return dict(
        sizes=sorted(sizes.items()), hits=hits, shortened=reduced, records=results
    )
