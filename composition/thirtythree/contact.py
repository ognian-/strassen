"""One common labelled edge and four-point statistic on both families."""

from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from collections import defaultdict, Counter
from itertools import combinations
from random import Random
from ..persistence_pilot import homology, contact
from ..thirtyone.attachments import held
from .common import get


def metric(n, edges):
    adj = [[] for i in range(n)]
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    # A common hub at cost two makes disconnected cases comparable.
    dist = []
    for i in range(n):
        d = [4] * n
        d[i] = 0
        q = [i]
        for j in q:
            if d[j] >= 3:
                continue
            for k in adj[j]:
                if d[k] > d[j] + 1:
                    d[k] = d[j] + 1
                    q.append(k)
        dist.append(d)
    return dist


def measure(n, edges, pair, full):
    lost = metric(n, edges - {pair})

    return scan(full, pair) + scan(lost, pair)


def scan(d, pair):
    n = len(d)
    u, v = pair
    gaps = []
    for i, j in combinations([k for k in range(n) if k not in pair], 2):
        a, b, c = sorted([d[u][v] + d[i][j], d[u][i] + d[v][j], d[u][j] + d[v][i]])
        gaps.append(c - b)
    return [max(gaps), sum(gaps)]


def tree(values, clock):
    # The first synchronous meeting time is ultrametric for the actual
    # deterministic map. Held odd observations alone lack the phase.
    pos = list(values)
    d = [[0 if i == j else clock + 1 for j in values] for i in values]
    for t in range(clock + 1):
        for i, j in combinations(range(len(values)), 2):
            if pos[i] == pos[j]:
                d[i][j] = d[j][i] = min(t, d[i][j])
        pos = [3 * x + 1 if x % 2 else x // 2 for x in pos]
    return d


def shortcut(d, pair):
    u, v = pair
    assert scan(d, pair) == [0, 0]
    dist = [
        [min(z, row[u] + 1 + d[v][j], row[v] + 1 + d[u][j]) for j, z in enumerate(row)]
        for row in d
    ]
    return scan(dist, pair)


def run(times, inputs):
    panel = get("attachments")["forecast"]
    rows = panel["rows"]
    log = []
    for r in rows:
        frames = held(r[2], 17)
        data = []
        base = tree(r[2], 17)
        for m in [32, 27, 64, 81]:
            early = contact(frames, 0, 8, m)
            late = contact(frames, 0, 17, m)
            degrees = Counter(v for e in late for v in e)
            by = defaultdict(list)
            for e in sorted(late):
                by[e in early, *sorted(degrees[t] for t in e)].append(e)
            # First repeat of a degree pair at the same clock, modulus and depth.
            pairs = next((v[:2] for k, v in sorted(by.items()) if len(v) > 1), [])
            dist = metric(16, late)
            for e in pairs:
                rank = homology(16, early - {e}, late - {e})[2]
                data.append(
                    [
                        m,
                        e,
                        sorted(degrees[t] for t in e),
                        int(e in early),
                        rank,
                        measure(16, late, e, dist),
                        shortcut(base, e),
                    ]
                )
        log.append(data)
    shuffled = log[:]
    Random(3300).shuffle(shuffled)

    def vector(r, m):
        idx = ids[id(r)]
        z = r[3] + r[6]
        if m == 0:
            return z
        if m == 1:
            return z + r[4] + r[7]
        vals = (shuffled if m in (5, 7) else log)[idx]
        for t in (32, 27, 64, 81):
            v = [q for q in vals if q[0] == t]
            for i in range(2):
                block = [0] * 10
                if v:
                    block = [*v[i][2], v[i][3], v[i][4], *v[i][5], *v[i][6]]
                z += block[: (3 if m == 2 else 4 if m == 3 else 8 if m <= 5 else 10)]
        return z

    ids = {id(r): i for i, r in enumerate(rows)}
    txt = []
    for m in range(8):
        txt.append(f"{len(rows)} {len(vector(rows[0], m))}")
        txt.extend(" ".join(map(str, [r[0], *vector(r, m)])) for r in rows)
    with TemporaryDirectory() as d:
        exe = Path(d) / "predict"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).parents[1] / "thirtyone/neighbours.cpp",
                "-o",
                exe,
            ]
        )
        lines = iter(check_output([exe], text=True, input="\n".join(txt)).splitlines())
    fits = []
    for include in range(8):
        for split in range(3):
            errors = []
            for i, row in enumerate(rows):
                if row[0] % 3 != split:
                    continue
                idx, *ids = map(int, next(lines).split())
                assert (
                    idx == i
                    and len(set(ids)) == 5
                    and all(rows[t][0] % 3 != split for t in ids)
                )
                errors.append(
                    [row[0], row[2][0], 5 * row[5], sum(rows[t][5] for t in ids)]
                )
            fits.append(
                [
                    include,
                    split,
                    len(errors),
                    sum(abs(y - z) for _, _, y, z in errors),
                    errors,
                ]
            )
    assert next(lines, None) is None
    return dict(log=log, errors=[r[:4] for r in fits])
