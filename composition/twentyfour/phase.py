"""Parametric common-minimum tests, with exact optimal schedules on all faces."""

from functools import lru_cache
from fractions import Fraction as F
from math import gcd, lcm, isqrt
from pathlib import Path
from subprocess import Popen, PIPE
from tempfile import TemporaryDirectory
from time import perf_counter
import json

from ..campaign23 import ARCHIVE
from ..nine.matrix import build
from ..twentythree import phase as prev
from ..twentytwo import comparisons as c

SIGNS = prev.old.SIGNS
DEG = [min(2, i.bit_count()) for i in range(16)]
BASE = (1,) * 16
TRI = ((F(0), F(0)), (F(1, 2), F(0)), (F(1), F(1)))


def encode(pt):
    x, y = pt
    d = lcm(x.denominator, y.denominator)
    return (d, int(d * x), int(d * y))


def middle(face):
    d, x, y = map(sum, zip(*(encode(pt) for pt in face)))
    return F(x, d), F(y, d)


def dot(row, pt):
    return row[0] + row[1] * pt[0] + row[2] * pt[1]


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y, strict=True))


def linear(coeff, rows):
    return tuple(prev.dot(coeff, col) for col in zip(*rows))


def plane(w, row):
    return tuple(sum(u * v for u, v, d in zip(w, row, DEG) if d == j) for j in range(3))


def edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def clip(poly, row):
    """Keep row <= 0, with rational intersections. Lower dimensional faces handled later."""
    ps = []
    for a, b in edges(poly):
        u, v = dot(row, a), dot(row, b)
        if u <= 0:
            ps.append(a)
        if u * v < 0:
            ps.append(tuple((v * x - u * y) / (v - u) for x, y in zip(a, b)))
    return tuple(ps) if len(ps) >= 3 else ()


def cover(poly, rows):
    for a in sorted(rows):
        p = poly
        for b in sorted(rows):
            if a != b:
                p = clip(p, sub(a, b))
            if not p:
                break
        if p:
            yield p


def envelope(ask):
    bank = {ask(pt)[0] for pt in TRI}
    while True:
        cells = list(cover(TRI, bank))
        new = {ask(pt)[0] for p in cells for pt in p}
        if new <= bank:
            return bank
        bank |= new


def direction(a, b):
    d, x, y = encode(a)
    e, u, v = encode(b)
    z = (x * v - y * u, y * e - d * v, d * u - x * e)
    h = gcd(*z)
    return tuple(w // h for w in z)


def faces(cells):
    es = {tuple(sorted(e)) for p in cells for e in edges(p)}
    vs = {v for e in es for v in e}
    assert len(vs) - len(es) + len(cells) == 1
    assert sum(a[0] * b[1] - a[1] * b[0] for p in cells for a, b in edges(p)) == F(1, 2)
    return [(v,) for v in sorted(vs)] + sorted(es) + cells


def schedule_oracle(exe, step):
    q, v = c.population(23023, 16)
    flags, work, z = t = c.intervene(c.batch(q + v), 3, step)
    cols = []
    for i in range(16):
        mask = [sum(((f >> (i + 16 * j)) & 1) << j for j in range(3)) for f in flags]
        cols.append(prev.p.prices_from_groups((mask, work, z[i::16])))
    job = Popen([exe], stdin=PIPE, stdout=PIPE, text=True)
    job.stdin.write(
        " ".join(
            str(x[j][s])
            for s in range(1 << 14)
            for j in range(14)
            if not s >> j & 1
            for x in cols
        )
        + "\n"
    )
    bank = {}
    trees = {}

    @lru_cache(None)
    def charge(schedule):
        dead = paid = 0
        row = [0] * 16
        for i in schedule:
            fresh = list(c.j.indices(work[i] & ~paid))
            for j, r in enumerate(z):
                if not dead >> j & 1:
                    row[j % 16] += sum(r[k] for k in fresh)
            paid |= work[i]
            dead |= flags[i]
        assert sum(row) == c.direct(t, schedule)
        bank[schedule] = row
        return row

    @lru_cache(None)
    def ask(w, pt):
        d, x, y = encode(pt)
        assert 0 <= y <= x <= d < 1 << 85
        print(*w, d, x, y, file=job.stdin, flush=True)
        hi, lo, count, *choices = map(int, job.stdout.readline().split())
        key = tuple(choices)
        if key not in trees:
            adj = dict(zip(choices[::2], choices[1::2]))
            nums = {(1 << 14) - 1: 1}
            for s in reversed(adj):
                nums[s] = sum(nums[s | 1 << j] for j in c.j.indices(adj[s]))
            assert count == nums[0] and len(nums) == len(adj) + 1
            s = 0
            order = []
            while s in adj:
                j = next(iter(c.j.indices(adj[s])))
                order.append(j)
                s |= 1 << j
            order = tuple(order)
            assert len(order) == 14
            trees[key] = (len(trees), count, order)
        idx, n, order = trees[key]
        row = plane(w, charge(order))
        assert count == n and d * dot(row, pt) == (hi << 60) + lo
        return row, idx, bank[order]

    def finish():
        job.stdin.close()
        job.stdout.close()
        assert job.wait() == 0
        return dict(
            queries=ask.cache_info().misses,
            orders=list(bank),
            charges=list(bank.values()),
            ties=[
                [n, list(bank).index(order), *key]
                for key, (_, n, order) in trees.items()
            ],
        )

    return ask, finish


def walsh_oracle(programs):
    # Subtract a program-independent term before grouping by bits zero and three.
    charges = [sub(r[2], programs[0][2]) for r in programs]
    assert all(not x for row in charges for i, x in enumerate(row) if i & 6)

    def ask(w, pt):
        rows = [plane(w, row) for row in charges]
        prices = [dot(row, pt) for row in rows]
        m = min(prices)
        i = prices.index(m)
        mask = sum(1 << j for j, t in enumerate(prices) if t == m)
        return rows[i], mask, charges[i]

    return ask


def roots(row):
    """All real roots, encoded by a primitive minimal polynomial and a branch."""
    c, b, a = row
    if not a:
        if b:
            r = F(-c, b)
            yield (-r.numerator, r.denominator, 0, 0), r, r
        return
    h = gcd(a, b, c) * (1 if a > 0 else -1)
    c, b, a = c // h, b // h, a // h
    D = b * b - 4 * a * c
    if D < 0:
        return
    if isqrt(D) ** 2 == D:
        for j in sorted({-isqrt(D), isqrt(D)}):
            r = F(-b + j, 2 * a)
            yield (-r.numerator, r.denominator, 0, 0), r, r
    else:
        z = 1 << 200
        v = isqrt(D * z * z)
        for k in (-1, 1):
            lo, hi = sorted([F(-b * z + k * (v + j), z * 2 * a) for j in (0, 1)])
            yield (c, b, a, k), lo, hi


def quadratic_sign(row, root):
    k, lo, hi = root
    if lo == hi:
        return dot(row, (lo, lo**2))
    if row == [0, 0, 0] or not any(row):
        return 0
    if any(key == k for key, u, v in roots(row)):
        return 0
    x = dot(row, (lo, lo**2))
    assert abs(x) > (hi - lo) * (abs(row[1]) + 3 * abs(row[2]))
    return x


def on_curve(allfaces, coeff):
    events = {}
    for i, f in enumerate(allfaces):
        if len(f) == 1:
            x, y = f[0]
            if x * x == y:
                k = (-x.numerator, x.denominator, 0, 0)
                events[k] = (x, x, i)
        if len(f) == 2:
            a, b = f
            for key, lo, hi in roots(direction(a, b)):
                if a[0] < lo <= hi < b[0]:
                    events[key] = (lo, hi, i)
        if len(f) >= 3:
            for r in roots(coeff[i]):
                key, lo, hi = r
                if (
                    lo >= 0
                    and hi <= 1
                    and all(quadratic_sign(direction(a, b), r) > 0 for a, b in edges(f))
                ):
                    events[key] = (lo, hi, i)
    data = []
    hi = None
    for (lo, z, i), key in sorted((v, k) for k, v in events.items()):
        if hi is not None:
            assert hi < lo
            t = (hi + lo) / 2
            (m,) = [
                j
                for j, f in enumerate(allfaces)
                if len(f) >= 3
                and all(dot(direction(a, b), (t, t * t)) > 0 for a, b in edges(f))
            ]
            d = dot(coeff[m], (t, t * t))
            data[-1].extend([m, int(d > 0) - int(d < 0)])
        h = quadratic_sign(coeff[i], (key, lo, z))
        data.append([key, i, int(h > 0) - int(h < 0)])
        hi = z
    return data


def evaluate(a, b, ask, clocks):
    weights = [BASE] + [tuple(prev.weight(a, b, *s)) for s in SIGNS]
    cells = [TRI]
    counts = []
    for w in weights:
        pool = envelope(lambda p: ask(w, p))
        counts.append(len(pool))
        cells = [q for poly in cells for q in cover(poly, pool)]
    allfaces = faces(cells)
    frozen = ask(BASE, TRI[-1])[2]
    ids = {}
    cert = []
    for f in allfaces:
        pt = middle(f)
        rows, ties, refs = map(list, zip(*(ask(w, pt) for w in weights)))
        for v in f:
            if len(f) > 1:
                assert all(
                    dot(p, v) == dot(ask(w, v)[0], v) for p, w in zip(rows, weights)
                )
        corners = rows[1:]
        gap = linear([16, -1, -1, -1, -1], rows)
        assert all(dot(gap, v) >= 0 for v in f)
        common = dot(gap, pt) == 0
        if common:
            assert all(dot(gap, v) == 0 for v in f)
        delta = linear(
            [u * v for u, v in SIGNS],
            [sub(r, plane(w, frozen)) for r, w in zip(corners, weights[1:])],
        )
        if len(f) == 1:
            ids[f[0]] = len(ids)
        cert.append([[ids[p] for p in f], ties, int(common), gap, delta])
    curve = on_curve(allfaces, [r[-1] for r in cert])
    samples = [cert[ids[TRI[-1]]][0][0]]
    scale = clocks["scale"]
    for row in clocks["K"][1:]:

        def lower(v):
            return v[0] * scale + sum(
                min(j * x for x in r) for j, r in zip(v[1:], row[1:3])
            )

        (k,) = [
            i
            for i, p in enumerate(allfaces)
            if len(p) >= 3 and all(lower(direction(x, y)) > 0 for x, y in edges(p))
        ]
        d = cert[k][-1]
        assert (
            lower(d) > 0
            or lower([-x for x in d]) > 0
            or not cert[k][2]
            and not any(d)
            or all(sum(v * w for v, w in zip(d, encode(x))) == 0 for x in allfaces[k])
        )
        samples.append(k)
    return dict(
        planes=counts,
        vertices=list(map(encode, ids)),
        faces=cert,
        curve=curve,
        samples=samples,
    )


def run(times, inputs):
    data = json.loads((ARCHIVE / "phase.json").read_text())
    clocks = json.loads((inputs / "clocks.json").read_text())
    last = next(r[:2] for r in data["jones"]["3/1"]["cases"] if not r[6])
    pairs = [(1, 9), (2, 8), (1, 1), tuple(last)]
    result = {}
    with TemporaryDirectory(prefix="xxiv-math-") as tmp:
        exe = build(tmp, "phase", Path(__file__).parent)
        for step in (0, 1):
            start = perf_counter()
            ask, finish = schedule_oracle(exe, step)
            tests = {}
            for a, b in pairs if not step else pairs[-1:]:
                tab = evaluate(a, b, ask, clocks)
                ref = data["jones"][f"3/{step}"]["cases"][15 * (a - 1) + b - 1]
                assert tab["faces"][tab["samples"][0]][2] == int(not ref[6])
                tests[f"{a}/{b}"] = tab
            result[step] = dict(**finish(), tests=tests)
            times[f"orders/{step}"] = perf_counter() - start
    start = perf_counter()
    ask = walsh_oracle(data["walsh"]["programs"])
    groups = {}
    for a, b, _, _, target, live, gap, _ in data["walsh"]["cases"]:
        if gap and live == 4 * target:
            groups.setdefault((a & 9, b & 9), []).append([a, b])
    assert sum(map(len, groups.values())) == 56
    tests = {}
    for (a, b), group in groups.items():
        tab = evaluate(a, b, ask, clocks)
        for face, ties, common, g, d in tab["faces"]:
            base = tie = ties[0]
            for t in ties[1:]:
                tie &= t
            assert bool(tie) == bool(common) and tie in (0, base)
            for i in face:
                z, x, y = tab["vertices"][i]
                assert d[0] * z + d[1] * x + d[2] * y <= -4 * (z - x)
        tests[f"{a}/{b}"] = dict(pairs=group, **tab)
    times["programs"] = perf_counter() - start
    return dict(jones=result, walsh=tests)
