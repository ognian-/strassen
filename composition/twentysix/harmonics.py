"""Conditional prices, signs and physical repair actions on editable faces."""

from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..twentyfive import harmonics as old
from ..twentyfive import incidence, wires
from .common import get
from .digits import marks, u, words


def violations(cells):
    width = 6
    top = [1 << j for j in range(width)]
    values = [a - 2 * b for a, b in cells]
    star = 1 + sum(1 << j for j in top)
    margin = values[0] + sum(values[j] for j in top)
    if not values[0] < 0 or not cells[0][0] > cells[0][1] or any(values[j] <= 0 for j in top):
        raise ArithmeticError("cell")
    if min(values[j] for j in top) <= margin:
        raise ArithmeticError("alias")
    if any(v >= 0 for j, v in enumerate(values) if j.bit_count() > 1):
        raise ArithmeticError("sign")
    if (
        any(a > 3 * b for a, b in cells)
        and sum(a - 3 * b for j, (a, b) in enumerate(cells) if not j or a > 3 * b) > 0
    ):
        raise ArithmeticError("price")
    live = [
        (j, sum(1 << (j ^ i) for i in top if i & j))
        for j, v in enumerate(values)
        if j.bit_count() > 1 and v + margin >= 0
    ]
    winners = {}

    def visit(m, x, k):
        if x <= 0:
            raise ArithmeticError("zero")
        winners[m] = x
        for r in range(k, len(live)):
            j, parents = live[r]
            if parents & m == parents and x + values[j] >= 0:
                visit(m | (1 << j), x + values[j], r + 1)

    visit(star, margin, 0)
    return winners


def collision(cells, alias):
    # A pair of different ideals with equal degree zero means of signed
    # excess and equal current readings.
    words = [i for i in range(32 if alias else 64) if i.bit_count() == 2]
    base = 1 + sum(1 << (1 << i) for i in range(5 if alias else 6))

    def exposures(j):
        if not alias:
            return 16
        return 24 if j & 16 else 16

    seen = {0: 0}
    for j in words:
        t = (cells[j][0] - 2 * cells[j][1]) << (24 - exposures(j))
        for v, s in list(seen.items()):
            z = s | 1 << j
            if t + v in seen:
                x, y = base | seen[t + v], base | z
                price = [sum(cells[k][0] - 2 * cells[k][1] for k in old.bits(m)) for m in (x, y)]
                if price[0] == price[1]:
                    return [x, y, j]
            else:
                seen[t + v] = z
    if alias:
        seen = {0: 0}
        base = sum(1 << j for j in range(32) if j.bit_count() < 3)
        for j in range(32):
            if j.bit_count() != 3:
                continue
            val = cells[j][0] - 2 * cells[j][1]
            for (p, q), s in list((k if k else (0, 0), x) for k, x in seen.items()):
                k = p + val, q + (val if j & 16 else 0)
                if k in seen:
                    return [base | seen[k], base | s | 1 << j, j]
                seen[k] = s | 1 << j
    return []


def catalog():
    panel = get("wires")
    checks = panel["replay"]["families"]
    families = {}
    rows = []
    _, high = old.shadows(6)
    for k, line in enumerate(panel["search"]["hits"]):
        bg = [panel["search"]["types"][i] for i in line[7:]]
        cells = wires.cells(bg, line[1:7])
        v = violations(cells)
        keys = tuple(sorted(v))
        group = families.setdefault(keys, len(families))
        histogram = Counter(m.bit_count() for m in keys)
        assert [histogram[i] for i in range(7, max(histogram) + 1)] == checks[k][0] and min(
            v.values()
        ) == checks[k][1]
        sizes = Counter(sum(high[j] & m == (1 << j) for j in old.bits(m)) for m in keys)
        rows.append(
            [group, min(sizes), sizes[min(sizes)], collision(cells, False), collision(cells, True)]
        )
    return rows, list(families)


def spectra(groups):
    with TemporaryDirectory() as tmp:
        args = [str(len(groups))]
        for v in groups:
            args.append(" ".join(map(str, [len(v), *v])))
        raw = check_output(
            [build(tmp, "harmonics", Path(__file__).parent)],
            input="\n".join(args) + "\n",
            text=True,
        )
    records = []
    for line in raw.splitlines():
        it = iter(map(int, line.split()))
        size = next(it)
        row = []
        for i in range(4):
            depth, degree, n = next(it), next(it), next(it)
            row.append([depth, degree, [[next(it), next(it)] for j in range(n // 2)]])
        if next(it, None) is not None:
            raise ArithmeticError("fields")
        records.append([size, row])
    return records


def small():
    z = wires.cells(
        [(i, min(i, 26)) for i in [9, 10, 10, 13, 19, 22, 35, 36, 36, 36]], [1, 1, 2, 9, 9, 9, 9]
    )
    values = [a - 2 * b for a, b in z]
    arm = [1 << i for i in range(7)]
    data = [values[0] + sum(values[arm[j]] for j in old.bits(m)) for m in range(128)]
    if not data[-1] == 1003378917096108 or max(data[:-1]) >= 0:
        raise ArithmeticError("seven")
    return [
        data[-1],
        sum(data[-1] + values[i | j] > 0 for i, j in combinations(arm, 2)),
        old.threshold([int(x > 0) for x in data], [[m | b for m in range(128)] for b in arm]),
    ]


def wire_panel():
    rows, groups = catalog()
    values = spectra(groups)
    return dict(rows=rows, groups=groups, spectra=values, seven=small())


def charts(keys, bases, t):
    # Condition on the mandatory observations. Intersect each separate
    # one-arm flag with that condition before taking a parity span.
    _, _, _, _, before, after, h, q, _ = t
    _, carry = incidence.projection(before, after)

    def binary(x):
        return u.parity(carry(incidence.unpack(x, len(before))))

    full = set(u.BASES) | {bases[j] for word in keys for j in word}
    matrix = [{b: u.observe(v, b) for b in full} for v in (before, after)]
    if not all([w for r in matrix[0][b] if any(w := carry(r))] == matrix[1][b] for b in full):
        raise ArithmeticError("projection")

    @cache
    def load(axes):
        v, w = (
            u.reduce_flags([r for b in (*u.BASES, *(bases[j] for j in axes)) for r in obs[b]])
            for obs in matrix
        )
        true = u.flags(w)
        arrival = next((d for d, g in enumerate(true, 1) if len(u.basis(g + [h])) == len(g)), 4)
        opts, _, pred = incidence.repair(v, w, [q], binary, carry)
        first = next((d for d, g in enumerate(pred, 1) if len(u.basis(g + [h])) == len(g)), 4)
        if len(axes) > 1:
            sep = u.basis([x for k in axes for x in load((k,))[0]])
        else:
            sep = true[-1]
        width = len(after)
        gap = (1 << (width - len(sep))) - (1 << (width - len(true[-1])))
        return (
            true[-1],
            arrival,
            first,
            gap,
            [i for i in opts if i.bit_count() == opts[0].bit_count()],
        )

    records = []
    for word in keys:
        subsets = [load(tuple(word[j] for j in old.bits(m))) for m in range(64)]
        delta = u.zeta(u.coefficients([v[3] for v in subsets]))
        records.append([[a, p, d, c] for (_, a, p, g, c), d in zip(subsets, delta)])
    return records, load.cache_info().currsize


def aliases(m):
    return (m & 15) | (16 if m & 48 else 0)


def spectrum(data):
    raw = [v for v in data]
    alias = [data[aliases(i)] for i in range(64)]
    edges = [[m | 1 << j for m in range(64)] for j in range(6)]
    combined = [e + [v + 64 for v in e] for e in edges]
    whole = raw + alias
    pool = sorted(set(k for *_, g in data for k in g))
    fields = [
        [v[0] for v in whole],
        [int(v[1] == v[0]) for v in whole],
        [v[2] for v in whole],
        [(v[2] > 0) - (v[2] < 0) for v in whole],
        [v[3][0].bit_count() for v in whole],
        [v[3][0] for v in whole],
        [sum(1 << pool.index(x) for x in v[3]) for v in whole],
    ]
    profiles = []
    for values in fields:
        pair = []
        for v, e in ((values[:64], edges), (values[64:], edges), (values, combined)):
            k, h, p = old.threshold(v, e)
            pair.append([h, k, [[a, b] for a, b, w in p]])
        profiles.append(pair)
    return profiles


def bridge(records):
    # Expose the six arms of the first wire as six editable digit classes.
    # A missing arm restores price two. Check its effect on arrival, sign,
    # and physical correction. Test every newly admitted doubleton too.
    rows = []
    for i, rec in enumerate(records):
        if rec[63][0] != 3 or any(v[0] != 4 for v in rec[:63]):
            raise ArithmeticError("minimal")
        terms = u.coefficients([v[2] for v in rec])
        weights = u.zeta(terms)
        star = sum(weights[1 << j] for j in range(6))
        if star:
            raise ArithmeticError("independent arm")
        drop = [rec[63 ^ (1 << j)] for j in range(6)]
        fees = [v[3][0].bit_count() for v in drop]
        best = [j for j, f in enumerate(fees) if f == min(fees)]
        links = [[m, weights[m], rec[m][3][0].bit_count()] for m in range(64) if m.bit_count() == 2]
        rows.append([best, links])
    return rows


def digit_panel():
    keys, bases = words()
    a, b = marks()
    records, total = charts(keys, bases, a)
    second, n = charts(keys, bases, b)
    if n != total:
        raise ArithmeticError("marking")
    difference = [
        sum(x[j] != y[j] for a1, b1 in zip(records, second) for x, y in zip(a1, b1))
        for j in range(4)
    ]
    other = dict(records=second, profiles=[spectrum(v) for v in second], cross=bridge(second))
    return dict(
        other=other,
        difference=difference,
        records=records,
        subsets=n,
        profiles=[spectrum(v) for v in records],
        cross=bridge(records),
    )


def run(times, inputs):
    started = perf_counter()
    wire = wire_panel()
    times["six"] = perf_counter() - started
    started = perf_counter()
    digits = digit_panel()
    times["digit"] = perf_counter() - started
    started = perf_counter()
    import json

    ctrl = old.run({}, inputs)
    if json.loads(json.dumps(ctrl)) != get("harmonics"):
        raise ArithmeticError("old")
    times["controls"] = perf_counter() - started
    return dict(
        wire=wire,
        digits=digits,
        old=[ctrl["wire"]["flow"], ctrl["wire"]["violations"], len(ctrl["digits"]["control"])],
    )
