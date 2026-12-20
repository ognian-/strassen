"""Exact lower envelopes for every request and every positive rational price."""

import json
from fractions import Fraction
from functools import reduce
from itertools import combinations
from operator import and_
from time import perf_counter

from ..twentytwo.dispatch import ARCHIVE, indices, matrix, p, prune, signed


def charges(programs, rays):
    out = []
    for mask in range(512):
        row = []
        for w, prog in zip(rays, programs):
            nodes = reduce(int.__or__, (w[i] for i in indices(mask)), 0)
            products = sum(prog["ops"][j][0] == "*" for j in indices(nodes))
            row.append((nodes.bit_count() - products, products))
        out.append(row)
    return out


def breaks(row):
    # At equal slope only the lowest intercept can ever be optimal.
    lines = {}
    for a, b in row:
        lines[b] = min(a, lines.get(b, a))
    for (b, a), (d, c) in combinations(lines.items(), 2):
        x = Fraction(c - a, b - d)
        if x > 0 and all(a + b * x <= u + v * x for v, u in lines.items()):
            yield x


def optimum(row, x):
    val = [x.denominator * a + x.numerator * b for a, b in row]
    low = min(val)
    return sum(1 << j for j, t in enumerate(val) if t == low)


def schoolbook():
    ops = []
    outputs = []
    rays = []
    for i in range(9):
        j = len(ops)
        for k in range(3):
            ops.append(["*", 1 + (i // 3) * 3 + k, 10 + 3 * k + i % 3])
        ops.extend([["+", 19 + j, 20 + j], ["+", 22 + j, 21 + j]])
        rays.append(31 << j)
        outputs.append(23 + j)
    return dict(ops=ops, outputs=outputs), rays


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    programs = [signed(panel, row) for row in panel["results"]]
    rays = [matrix(panel, r) for r in panel["results"]]
    start = perf_counter()
    data = charges(programs, rays)
    times["charges"] = perf_counter() - start
    start = perf_counter()
    original = envelope(times, programs, data)
    plain, ray = schoolbook()
    added = charges([plain], [ray])
    for row, v in zip(data, added):
        row.extend(v)
    return dict(original=original, augmented=envelope(times, programs + [plain], data))


def envelope(times, programs, data):
    name = str(len(programs))
    start = perf_counter()
    points = sorted(set(x for row in data for x in breaks(row)))
    rates = sorted(
        {
            *points,
            *((a + b) / 2 for a, b in zip([0] + points, points)),
            (points or [0])[-1] + 1,
            *map(Fraction, [1, 2, 4, 8]),
        }
    )
    opts = [[optimum(row, x) for row in data] for x in rates]
    times["hull" + name] = perf_counter() - start
    late = []
    failures = []
    for m, row in enumerate(data):
        meet = reduce(and_, (opt[m] for opt in opts))
        robust = sum(
            1 << k
            for k, (a, b) in enumerate(row)
            if a == min(x[0] for x in row) and b == min(x[1] for x in row)
        )
        assert meet == robust
        late.append(meet)
        if not meet:
            assert not opts[0][m] & opts[-1][m]
            failures.append([m, next(indices(opts[0][m])), next(indices(opts[-1][m]))])
    stream = []
    start = perf_counter()
    for i in range(1, 1024):
        t = i % 512
        m = t ^ (t >> 1)
        j = i % len(rates)
        h = next(indices(opts[j][m]))
        r = prune(programs[h], m)
        a, b = data[m][h]
        assert a + b == len(r["ops"]) and b == sum(op == "*" for op, *_ in r["ops"])
        left = tuple(range(-4, 5))
        right = tuple(range(3, 12))
        assert p.execute(r, left, right) == [
            sum(left[3 * (k // 3) + d] * right[k % 3 + 3 * d] for d in range(3))
            for k in indices(m)
        ]
        stream.append([m, j, h, a, b])
    times["execute" + name] = perf_counter() - start
    return dict(
        breaks=list(map(str, points)),
        rates=list(map(str, rates)),
        before=opts,
        after=late,
        failures=failures,
        stream=stream,
    )
