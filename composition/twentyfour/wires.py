"""Five free directions and the six-coordinate compulsory section bound."""

from collections import Counter
from itertools import product, combinations_with_replacement
from functools import cache
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from ..twentythree import wires as prev
from ..twentytwo.wires import build

x = prev.x


@cache
def ideals(n):
    if n == 0:
        return ((1, 0),)
    half = 1 << (n - 1)
    out = []
    for a, _ in ideals(n - 1):
        for b in [0] + [v for v, k in ideals(n - 1)]:
            if b & ~a:
                continue
            bits = a | (b << half)
            k = 0
            for i in range(n):
                v = sum(1 << j for j in range(1 << n) if (j >> i) & 1)
                k += not bits & v or ((bits & v) >> (1 << i)) == (bits & ~v)
            out.append((bits, k))
    return tuple(out)


def scan(end=16):
    types = [(c, c) for c in range(2, 27)] + [(c, 26) for c in range(29, 37)]
    masks = [v for v, k in ideals(5) if k]
    with TemporaryDirectory(prefix="xxiv-math-") as tmp:
        exe = build(tmp, "wires", Path(__file__).parent)
        data = (
            f"{len(types)} {end} {len(masks)}\n"
            + "".join(f"{c} {d}\n" for c, d in types)
            + " ".join(map(str, masks))
            + "\n"
        )
        rows = check_output([exe], input=data, text=True).splitlines()
    records = []
    hits = []
    for row in rows:
        if row.startswith("hit"):
            hits.append(list(map(int, row.split()[1:])))
        else:
            rec = list(map(int, row.split()))
            n, num, leaves, passing, wins = rec
            assert num == comb(33 + n - 6, n - 5)
            assert wins == sum(q[0] == n for q in hits)
            records.append(rec)
    return dict(types=types, records=records, hits=hits, masks=masks)


@cache
def terms(v):
    if not v:
        return ((1,),)
    d, u = v[0]
    return tuple(
        tuple(x.w.multiply([0, 1, 0] if a else [1, u, d], w))
        for a, w in product([0, 1], terms(v[1:]))
    )


def certificate(v, maximum, s=64):
    low = [x.w.multiply(c, [1, -v[0][0]]) for c in terms(v[1:])[1:]]
    high = [x.w.multiply(c, [1, -v[5][0]]) for c in terms(v[:-1])[:-1]]
    assert all(min(q[:5]) >= 0 and max(q[6:]) <= 0 for q in low + high)
    left = [tuple(c * s**i for i, c in enumerate(row[3:])) for row in low]
    right = [tuple(c * s**i for i, c in enumerate(row[:7])) for row in high]
    mass = []
    for j in range(31):
        p = 1
        for i in range(5):
            if j >> (4 - i) & 1:
                p *= maximum[v[i]]
        mass.append(p)

    def lower(t, x, y):
        for d, e, f, g, h, u, j, k, l0 in left:
            q = (d * y + e) * x + f
            if (((((q * t + g) * t + h) * t + u) * t + j) * t + k) * t + l0 < 0:
                return False
        return True

    def upper(t, x, y, z, w):
        value = 0
        for i, (a, b, c, d, e, f, g) in enumerate(right):
            q = (((((a * w + b) * w + c) * z + d) * y + e) * x + f) * t + g
            if not i or q > 0:
                value += mass[i] * q
            if value > 0:
                return False
        return True

    assert lower(64 * s, 0, 0)
    count = [0, 0]

    def visit(t, x, y, z, w, h):
        if t and lower(t, x, y):
            count[0] += 1
            return
        if upper(t + h, x + h, y + h, z + h, w + h):
            count[1] += 1
            return
        if h == 1:
            return (t, x, y, z, w)
        m = h // 2
        for d0, d1, d2, d3, d4 in product((0, m), repeat=5):
            if t + d0 >= x + d1 >= y + d2 >= z + d3 >= w + d4:
                f = visit(t + d0, x + d1, y + d2, z + d3, w + d4, m)
                if f:
                    return f

    q = visit(0, 0, 0, 0, 0, 64 * s)
    return [*count, q]


def mixed(menu):
    maximum = Counter()
    for c, r, k in menu:
        if k:
            maximum[c - r, r - 1] = max(k, maximum[c - r, r - 1])
    out = []
    for v in combinations_with_replacement(sorted(maximum), 6):
        if v[0][0] != v[-1][0]:
            out.append([v, *certificate(v, maximum)])
    return out


def certify(s, seeds):
    groups = Counter()
    for i, rec in enumerate(s["hits"]):
        n, *v = rec
        bg = [(*s["types"][k], 0) for k in v[5:]]
        free = [(18, 17, k) for k in v[:5]]
        types = [(*a, 1) for a in bg + free]
        data = x.w.layer_data(types)
        flow = x.w.mixed(types, n, data)
        assert flow["price"] == 3 and flow["box"] == 2
        cells = {
            sum(j << h for h, j in enumerate(mask[-5:])): (sum(q), sum(q[: n + 1]))
            for mask, q in data.items()
        }
        totals = {}
        for mask, k in ideals(5):
            demand = cap = 0
            indices = mask
            while indices:
                u = indices & -indices
                a, b = cells[u.bit_length() - 1]
                demand += a
                cap += b
                indices -= u
            if demand > 2 * cap:
                assert not k
                totals[mask] = demand - 2 * cap
        star = 1 + sum(1 << (1 << k) for k in range(5))
        assert star in totals
        if not groups[n]:
            assert x.w.price([x.partition(seeds[q]) for q in bg + free], n) == 3
            yield dict(
                record=i,
                shapes=[seeds[q] for q in bg + free],
                cells=[cells[m] for m in range(32)],
                flow=flow,
                extra=sorted(totals.items()),
            )
        else:
            yield [i, len(totals), totals[star], flow["price"]]
        groups[n] += 1


def run(times, inputs):
    seeds = x.menu()
    t = perf_counter()
    search = scan()
    times["search"] = perf_counter() - t
    t = perf_counter()
    result = list(certify(search, seeds))
    assert len(result) == sum(r[-1] for r in search["records"])
    times["flow"] = perf_counter() - t
    t = perf_counter()
    records = mixed(seeds)
    assert len(records) == 12254 and all(r[3] is None for r in records)
    times["sign"] = perf_counter() - t
    controls = []
    for sizes, counts in [
        ((7, 9, 10, 11, 11, 24, 29, 36, 36, 36, 36), (1, 1, 7)),
        ((8, 10, 10, 15, 17, 17, 36, 36, 36, 36), (1, 1, 1, 7)),
    ]:
        a = tuple((c, min(c, 26), 0) for c in sizes)
        b = tuple((18, 17, k) for k in counts)
        control = x.certify(a, b, seeds)
        assert control["flow"]["price"] == 3 and all(
            s <= 2 for shape, k, s, d, c in control["ideals"] if k
        )
        controls.append(control)
    return dict(search=search, replay=result, signs=records, controls=controls)
