"""One alternative letter on the actual clock. Train on separate depth families."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from math import ceil, log
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..persistence_pilot import contact, homology, simultaneous
from ..thirty.attachments import digits, spine, step
from .common import old


def next_step(y, last, skip=0):
    a = 1 if y % 3 == 2 else 2
    while True:
        x = ((y << a) - 1) // 3
        if (x % 3 == 0) == last:
            if skip == 0:
                return x, a + 1
            skip -= 1
        a += 2


def options(v, k, H, limit):
    x = v
    D = 0
    for j in range(k):
        if j == k - 1:
            z, c = next_step(x, True)
            if D + c <= H and z < limit:
                yield D + c, z, -1
            while D + c + 6 <= H and z < limit:
                z = 64 * z + 21
                c += 6
                if z < limit:
                    yield D + c, z, j
            break
        z, c = next_step(x, False, 1)
        for h in range(j + 1, k):
            z, a = next_step(z, h == k - 1)
            c += a
        if D + c <= H and z < limit:
            yield D + c, z, j
        x, c = next_step(x, False)
        D += c


def cohorts(k, t):
    q = 3**t
    H = ceil(10.46 * log(q)) + 7
    pool = defaultdict(dict)

    # The last-letter menu is nested between greedy and interior
    # deviations. Store the cheapest menu containing this address.
    def priority(idx):
        return (idx != -1, idx != k - 1, idx)

    for v in range(5, 3**k, 2):
        if v % 3 == 0:
            continue
        x = v
        L = 0
        while x != 1 and L <= H - 2 * k:
            x, a = step(x)
            L += 1 + a
        if x != 1 or L + 2 * k > H:
            continue
        for d, y, j in options(v, k, H - L, 6 * q):
            g = pool[d, L]

            if v not in g or priority(j) < priority(g[v][1]):
                g[v] = (y, j)
    return pool


def held(values, stop):
    rows = []
    for v in values:
        row = []
        while len(row) <= stop:
            if v == 1:
                row.extend([1] * (stop + 1 - len(row)))
                break
            u, a = step(v)
            row.extend([v] * (a + 1))
            v = u
        rows.append(row[: stop + 1])
    return list(zip(*rows, strict=True))


def compare(data, k, t):
    def group(h, kind):
        return [
            (n, v, j)
            for v, (n, j) in data[h].items()
            if j < 0 or j == k - 1 and kind >= 1 or kind == 2
        ]

    result = []
    for kind in range(3):
        lengths = {h: len(group(h, kind)) for h in data}
        d, L = min(data, key=lambda h: (-lengths[h], h))
        rows = group((d, L), kind)
        assert len(set(n for n, v, j in rows)) == len(rows)
        for n, v, j in rows:
            path = spine(n)
            assert (
                n % 6 == 3
                and 0 < n < 6 * 3**t
                and path[v] == d
                and path[1] == d + L
                and list(path)[k] == v
            )
        frames = held([v for n, v, j in rows], L)
        ranks = []
        for e, r in enumerate(frames):
            cells = Counter(r)
            assert max(cells.values()) * 3 ** (e + 1) <= 4 ** (e + 1)
            ranks.append(len(cells))
        assert ranks[0] == len(rows) and ranks[-1] == 1
        result.append(
            dict(
                cut=[d, L],
                ties=sum(a == len(rows) for a in lengths.values()),
                rows=rows,
                curve=ranks,
                ratio=[k, t],
                half=ranks[L // 2],
            )
        )
    return result


def features(frames):
    n = len(frames[0])
    base = [len(set(frames[t])) for t in (0, 8, 17)]
    base.append(sum(x == y for a, b in zip(frames, frames[1:]) for x, y in zip(a, b)))
    topo = []
    short = []
    for m in (32, 27, 64, 81):
        seq = [contact(frames, i, i, m) for i in range(18)]
        a = set.union(*seq[:9])
        b = set.union(*seq)
        base.extend(
            [
                len(a),
                len(b),
                sum(map(len, seq)),
                sum(len({x % m for x in f}) for f in frames),
            ]
        )
        early, late, rank = homology(n, a, b)
        short.append(homology(n, set.union(*seq[:5]), a)[2])
        joint = simultaneous(frames, 8, m, 17)
        topo.extend([*early, *late, rank, joint["lost"], joint["still_lost"]])
    return base, topo, short


def details(frames, log):
    # Contact duration distribution and run lengths use no future data.
    tags = []
    pairs = list(combinations(range(16), 2))
    from itertools import groupby

    counts = Counter(
        sum(1 for _ in group) for col in zip(*frames[:18]) for _, group in groupby(col)
    )
    tags.extend(counts[i] for i in range(1, 19))
    for m in (32, 27, 64, 81):
        durations = Counter()
        for i, j in pairs:
            count = sum(f[i] % m == f[j] % m for f in frames[:18])
            durations[count] += 1
            if frames[17][i] != frames[17][j]:
                log[m, int(bool(count)), int(frames[34][i] == frames[34][j])] += 1
        tags.extend(durations[i] for i in range(19))
    return tags


def forecast(data):
    # All rows of a depth go to one side. No two sampled cohorts share starts.
    rows = []
    seen = set()
    by = defaultdict(list)
    for d, L in data:
        if L > 34:
            by[L].append(d)
    for L, ds in sorted(by.items()):
        d = min(ds, key=lambda d: (-len(data[d, L]), d))
        pool = sorted(data[d, L])
        Random(31000 + L).shuffle(pool)
        for i in range(0, len(pool) - 15, 16):
            vals = pool[i : i + 16]
            assert not seen.intersection(vals)
            seen.update(vals)
            frames = held(vals, 34)
            base, topo, short = features(frames[:18])
            rows.append([L, d, vals, [L, d, *base], topo, len(set(frames[34])), short])
    log = Counter()
    for r in rows:
        r.insert(6, details(held(r[2], 34), log))

    def vector(r, m):
        return (
            r[3]
            + (r[4] if m % 2 or m == 4 else [])
            + (r[6] if m in (2, 3, 5) else [])
            + (r[7] if m >= 4 else [])
        )

    txt = []
    for m in range(6):
        txt.append(f"{len(rows)} {len(vector(rows[0], m))}")
        txt.extend(" ".join(map(str, [r[0], *vector(r, m)])) for r in rows)
    with TemporaryDirectory() as d:
        exe = Path(d) / "predict"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("neighbours.cpp"),
                "-o",
                exe,
            ]
        )
        lines = iter(check_output([exe], text=True, input="\n".join(txt)).splitlines())
    fits = []
    for include in range(6):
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
    return dict(rows=rows, fits=fits, pairs=sorted(log.items()))


def contrast(data):
    # At exactly the old deadline and depth, compare disjoint groups
    # inside the greedy set with the extra accessible suffixes.
    groups = data[39, 69]
    pairs = []
    for greedy in (True, False):
        vals = sorted(v for v, (_, j) in groups.items() if (j == -1) == greedy)
        Random(31069).shuffle(vals)
        samples = []
        for i in range(0, len(vals) - 15, 16):
            cohort = vals[i : i + 16]
            frames = held(cohort, 34)
            samples.append([cohort, *features(frames[:18]), len(set(frames[34]))])
        pairs.append([len(vals), samples])
    return pairs


def run(times, inputs):
    panel = old("attachments")
    controls = []
    for sign in [1, -1]:
        a = digits(11, sign, 32)
        assert json.loads(json.dumps(a)) in panel["cyclic"]
        controls.append(a)
    results = []
    for q in panel["cuts"]:
        k, t = q["k"], q["t"]
        data = cohorts(k, t)
        scans = compare(data, k, t)
        assert len(scans[0]["rows"]) == len(q["rows"])
        results.append([k, t, scans])
        if (k, t) == (11, 17):
            pred = forecast(data)
            paired = contrast(data)
    return dict(results=results, controls=controls, forecast=pred, paired=paired)
