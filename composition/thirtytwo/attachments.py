"""Up to two alternative letters on the actual clock. Train on separate depth families."""

from collections import Counter, defaultdict
from itertools import combinations
from math import ceil, log
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..persistence_pilot import contact, homology, simultaneous
from ..thirtyone.attachments import held, next_step, spine, step
from .common import prev


def options(y, k, H, limit, edits=(), start=0, D=0):
    for j in range(start, k - 1):
        if D + 2 * (k - j) > H:
            return
        if len(edits) < 2:
            x, a = next_step(y, False, 1)
            yield from options(x, k, H, limit, edits + (j,), j + 1, D + a)
        y, a = next_step(y, False)
        D += a
    x, a = next_step(y, True)
    if D + a <= H and x < limit:
        yield D + a, x, edits
    while len(edits) < 2 and D + a + 6 <= H:
        x = 64 * x + 21
        a += 6
        if x >= limit:
            break
        yield D + a, x, edits + (k - 1,)


def cohorts(k, t, low=5):
    q = 3**t
    H = ceil(10.46 * log(q)) + 7
    pool = defaultdict(dict)

    # The last-letter menu is nested between greedy and interior
    # deviations. Store the cheapest menu containing this address.
    def priority(idx):
        return (len(idx), idx != (k - 1,), idx)

    for v in range(low, 3**k, 2):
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


def scan(data, k, t):
    from ..thirtyone.attachments import compare

    one = {
        key: {v: (x, e[0] if e else -1) for v, (x, e) in g.items() if len(e) < 2}
        for key, g in data.items()
    }
    scans = compare(one, k, t)
    assert [len(r["rows"]) for r in scans] == [82, 123, 560] and scans[-1][
        "half"
    ] == 153
    assert len(one[39, 69]) == 519
    outcomes = []
    for (d, L), g in data.items():
        rank = len(set(held(g, L // 2)[-1]))
        outcomes.append([d, L, len(g), rank, len(one[d, L])])
    front = []
    for r in sorted(outcomes, key=lambda r: (-r[2], -r[3], r[0], r[1])):
        if front and r[3] <= front[-1][3]:
            continue
        front.append(r)
    examples = []
    for d, L, *_ in front + [
        next(r for r in outcomes if r[:2] == [j, m]) for j, m in [(39, 69), (40, 77)]
    ]:
        rows = []
        for v, (x, e) in data[d, L].items():
            path = spine(x)
            assert (
                path[v] == d
                and path[1] == d + L
                and list(path)[k] == v
                and x % 6 == 3
                and x < 6 * 3**t
            )
            rows.append([x, v, e])
        examples.append([d, L, rows, [len(set(x)) for x in held(data[d, L], L)]])
    return dict(front=front, cuts=sorted(outcomes), witness=examples)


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
        Random(32000 + L).shuffle(pool)
        for i in range(0, min(len(pool) - 15, 16 * 24), 16):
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
        ids = [j for j in range(4) if m // 2 == 0 or j % 2 == m // 2 - 1]
        z = r[3][:6] + r[6][:18]
        for j in ids:
            z.extend(r[3][6 + 4 * j : 10 + 4 * j] + r[6][18 + 19 * j : 37 + 19 * j])
            if m % 2:
                z.extend(r[4][7 * j : 7 * j + 7] + [r[7][j]])
        assert len(r[4]) == 28
        return z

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


def bound(m):
    from fractions import Fraction as F

    units = [i for i in range(m) if i % 3]
    kernels = {
        y: [
            (a + 1, ((y << a) - 1) // 3 % m)
            for a in range(1, 2 * m + 1)
            if (y << a) % 3 == 1 and (y << a) % 9 != 1
        ]
        for y in range(3 * m)
        if y % 3
    }
    rate = 1.28
    w = {i: 1.0 for i in units}
    for _ in range(48):
        h = {
            i: max(
                sum(rate**-c * w[j] for c, j in kernels[y]) for y in range(i, 3 * m, m)
            )
            for i in units
        }
        w = {i: x / max(h.values()) for i, x in h.items()}
    W = {i: round(x * 10**7) for i, x in w.items()}

    def ok(x):
        return all(
            sum(x**-c * W[j] for c, j in k) <= W[y % m] * (1 - x ** (-2 * m))
            for y, k in kernels.items()
        )

    lo, hi = 1200, 1400
    while hi - lo > 1:
        j = (lo + hi) // 2
        if ok(F(j, 1000)):
            hi = j
        else:
            lo = j
    assert ok(F(hi, 1000))
    return [m, hi, sorted(W.items())]


def run(times, inputs):
    panel = prev("attachments")
    fresh = cohorts(12, 18, 3**11)
    test = forecast(fresh)
    for row in test["rows"]:
        L, d, vals = row[:3]
        starts = []
        for v in vals:
            x, e = fresh[d, L][v]
            path = spine(x)
            assert (
                path[v] == d
                and path[1] == d + L
                and list(path)[12] == v
                and x % 6 == 3
                and x < 6 * 3**18
            )
            starts.append([x, e])
        row.append(starts)
    assert not {x for r in panel["forecast"]["rows"] for x in r[2]} & {
        x for r in test["rows"] for x in r[2]
    }
    return dict(
        scan=scan(cohorts(11, 17), 11, 17),
        forecast=test,
        bounds=[bound(m) for m in (3, 9, 27, 81)],
    )
