"""Signed correlations on Jones orders and moving Walsh programs."""

from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..seventeen import comparisons as p
from ..twentytwo import comparisons as c
from ..twentytwo import phase as old
from .walsh import circuits

modes = range(1, 16)


def sign(j, k):
    return (-1) ** ((j & k).bit_count())


def weight(a, b, u, v):
    return [(2 + u * sign(a, k)) * (2 + v * sign(b, k)) for k in range(16)]


def jones(data, mode, step, exe):
    flags, work, z = t = c.intervene(data, mode, step)
    base, order, ties = p.j.exact(14, p.prices_from_groups(t))
    assert base == c.direct(t, order)
    bylabel = []
    for i in range(16):
        mask = [sum(((f >> (i + 16 * j)) & 1) << j for j in range(3)) for f in flags]
        bylabel.append(p.prices_from_groups((mask, work, z[i::16])))
    cases = list(product(modes, modes, (1, -1), (1, -1)))
    jobs = [(0, 0, 0, 0)] + cases
    inputs = Path(exe).with_suffix(".in")
    with inputs.open("w") as stream:
        for s in range(1 << 14):
            for j in range(14):
                if not s >> j & 1:
                    print(*(x[j][s] for x in bylabel), file=stream)
        for job in jobs:
            print(*job, file=stream)
    with inputs.open() as stream:
        results = check_output([exe], stdin=stream, text=True).splitlines()
    assert list(map(int, results[0].split())) == [4 * base, ties, *order]
    bank = {}

    def charge(schedule):
        schedule = tuple(schedule)
        if schedule in bank:
            return bank[schedule]
        # Independent direct execution with each individual record.
        paid = dead = 0
        row = [0] * 16
        for i in schedule:
            fresh = list(c.j.indices(work[i] & ~paid))
            for j, v in enumerate(z):
                if not dead >> j & 1:
                    row[j % 16] += sum(v[k] for k in fresh)
            paid |= work[i]
            dead |= flags[i]
        bank[schedule] = len(bank), row
        return bank[schedule]

    start = charge(order)

    def answer(a, b, u, v):
        cost, n, *arr = map(int, results[1 + answer.i].split())
        answer.i += 1
        idx, row = charge(arr)
        assert cost == dot(row, weight(a, b, u, v))
        return cost, n, idx

    answer.i = 0
    data = report(start[1], ties, answer)
    return dict(
        base=base, ties=ties, orders=[[list(k), v[1]] for k, v in bank.items()], **data
    )


def dot(row, q):
    return sum(u * v for u, v in zip(row, q, strict=True))


def program(record, swap, static):
    charges = []
    for j in range(16):
        v = [0] + [2 * int(i == (j ^ swap)) for i in range(16)]

        def read(i):
            return v[abs(i)] * (1 if i > 0 else -1)

        for a, b, k in record["ops"]:
            if k < 0:
                assert read(a) % 2 == 0
                t = read(a) // 2
            elif k:
                t = read(a) * 2
            else:
                t = read(a) + read(b)
            v.append(t)
        assert [
            read(i) * (-1 if swap and h >= 8 else 1)
            for h, i in enumerate(record["outputs"])
        ] == [2 * sign(j, h) for h in range(16)]
        charges.append(len(v) - 17 if static else sum(t != 0 for t in v[17:]))
    return charges


def walsh(static):
    bank = [
        [k, b, program(v, b, static)] for k, v in circuits().items() for b in [0, 8]
    ]
    cost = min(sum(r) for k, b, r in bank)
    minim = [i for i, (k, b, r) in enumerate(bank) if sum(r) == cost]

    def answer(a, b, u, v):
        prices = [dot(row, weight(a, b, u, v)) for _, _, row in bank]
        return min(prices), prices.count(min(prices)), prices.index(min(prices))

    return dict(
        programs=bank,
        base=cost,
        minimum=minim,
        **report(bank[minim[0]][2], len(minim), answer),
    )


def report(row, ties, answer):
    results = []
    for a, b in product(modes, repeat=2):
        corners = [answer(a, b, u, v) for u, v in old.SIGNS]
        fixed = [dot(row, weight(a, b, u, v)) for u, v in old.SIGNS]

        def phase(charges):
            return sum(u * v * z for (u, v), z in zip(old.SIGNS, charges))

        frozen = phase(fixed)
        target = dot(row, [sign(a ^ b, i) for i in range(16)])
        assert frozen == 4 * target and sum(fixed) == 16 * sum(row)
        live = phase([r[0] for r in corners])
        gap = sum(fixed) - sum(r[0] for r in corners)
        assert gap >= 0 and all(x >= y[0] for x, y in zip(fixed, corners))
        results.append(
            [a, b, fixed, corners, target, live, gap, ties if not gap else 0]
        )

    def entry(a, b):
        return results[15 * (a - 1) + b - 1]

    trans = []
    for ops in old.shifts():
        codes = []
        for perm in ops:
            ids = [
                sum(1 << i for i in range(4) if sign(b, perm[1 << i]) < 0)
                for b in modes
            ]
            assert all(
                sign(k, m) == sign(b, perm[m])
                for k, b in zip(ids, modes)
                for m in range(16)
            )
            codes.append(ids)
        trans.append(codes)
    trace = []
    for i in [0, 1]:
        trace.append(
            [sum(j == v for j, v in enumerate(perm)) for perm in old.shifts()[i]]
        )
    assert trace[0] == trace[1]
    changes = [0, 0]
    for a, b in product(modes, repeat=2):
        u, v = [entry(a, r[2][b - 1]) for r in trans]
        changes[0] += u[4] != v[4]
        changes[1] += u[5] != v[5]
    return dict(
        cases=results,
        disjoint=sum(bool(r[6]) for r in results),
        errors=sum(4 * r[4] != r[5] for r in results),
        maxgap=max(r[6] for r in results),
        changes=changes,
        transport=trans,
        traces=trace,
    )


def run(times, inputs):
    q, v = c.population(23023, 16)
    data = c.batch(q + v)
    panels = {}
    with TemporaryDirectory(prefix="xxiii-math-") as tmp:
        exe = build(tmp, "phase", Path(__file__).parent)
        for m, j in product((2, 3), (0, 1)):
            t = perf_counter()
            panels[f"{m}/{j}"] = jones(data, m, j, exe)
            times[f"{m}/{j}"] = perf_counter() - t
    return dict(jones=panels, walsh=walsh(False), uniform=walsh(True))
