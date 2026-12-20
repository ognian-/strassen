"""Fresh legal faces, source edits, signed transforms and exact submenu search."""

from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from .. import frontier_pilot as fp
from ..eleven import digits as r
from ..nine import geometry as ix
from ..nine.matrix import build
from ..ten import digits as x
from ..twelve import union as u

BASES = ix.BASES


def centres(primes):
    for j in range(10):
        n = 2**22 + 65537 * j
        while ix.small_divisor(n, primes):
            n += 1
        yield n


def blocks(primes):
    records = []
    groups = {k: ix.support_sets(12, k) for k in (1, 2, 3, 4)}
    for j in range(12):
        start = 2**23 + j * 4096
        bits = [int(not ix.small_divisor(n, primes)) for n in range(start, start + 4096)]
        ones = [i for i, v in enumerate(bits) if v]
        # Only pair enumeration uses the list of prime suffixes.
        delta = [0] * 4096
        delta[0] = len(ones)
        for a, b in combinations(ones, 2):
            delta[a ^ b] += 2
        w = ix.walsh(bits)
        charts = []
        for k, masks in groups.items():
            power = [0] * (1 << (12 // k))
            direct = [0] * len(power)
            for i, m in enumerate(masks):
                power[m] += w[i] ** 2
                direct[m] += delta[i]
            if ix.counts(power, k) != [4096 * z for z in direct]:
                raise ArithmeticError("changed positions")
            charts.append([1 << k, power, direct])
        records.append({"start": start, "primes": len(ones), "charts": charts})
    return records


def diagnostic(t):
    states, order, distance, misses = fp.analyse([t])
    return [states, order, distance, len(misses), *fp.collisions(t)]


def inclusion(loops):
    return fp.acquisition(loops)(BASES)


def edited(n, graph):
    # At z a square x,y has y=n+z-x. No two distinct squares share a route.
    items = []
    full = []
    total = sum(len(h) for h in graph.values())
    threshold = [0, 0]
    for z, h in sorted(graph.items()):
        distance = sum(ix.change(n, z, b) == 2 for b in BASES)
        if len({a for edge in h for a in edge}) != 2 * len(h):
            raise ArithmeticError("paired routes")
        for (a, b), support in sorted(h.items()):
            if a + b != n + z or r.carry(n, a, z) != r.carry(n, b, z):
                raise ArithmeticError("signed path")
            threshold[0] += int(len(support) >= 2)
            threshold[1] += int(distance >= 2)
        if len(h) > 1:
            items.extend((z, a, b) for a, b in sorted(h))
    powers = {}
    witness = None
    for m in range(64):
        sources = {b for i, b in enumerate(BASES) if m >> i & 1}
        loops = [(n, *row, n) for row in fp.routes(graph, sources)]
        if m == 63:
            full = loops
        # Independently enumerate the selected representatives, fixing a new root.
        rebuilt = []
        retained = 0
        for z, h in sorted(graph.items()):
            roots = sorted(a for (a, b), support in h.items() if support & sources)
            retained += len(roots)
            rebuilt.extend((n, a, z, roots[0], n) for a in roots[1:])
        if sorted(loops) != sorted(rebuilt):
            raise ArithmeticError("source components")
        # If both isolated routes remain after a face deletion, the fixed graph
        # loses one independent relation per deleted face.
        isolated = 2 * total - len(graph) - retained
        stats = r.summary([r.columns(n, z, [v, a])[0] for _, a, z, v, _ in rebuilt])
        tables = inclusion(rebuilt)
        powers[m] = [retained, isolated, stats, *map(diagnostic, tables)]
        if witness is None:
            for d, t in enumerate(tables, 2):
                if any(t):
                    witness = {"centre": n, "source": m, "level": d, "loops": rebuilt, "error": t}
                    break
    # Delete one whole route pair at a time. Dropping only one route leaves
    # its partner, which has the identical carry. Empty one-pair fibres are inert.
    edits = []
    for z, a, b in items:
        rebuilt = []
        for h, pairs in sorted(graph.items()):
            if len(pairs) < 2:
                continue
            roots = sorted(i for i, j in pairs if (h, i, j) != (z, a, b))
            rebuilt.extend(r.columns(n, h, roots))
        report = r.summary(rebuilt)
        if report[0] != len(full) - 1:
            raise ArithmeticError("component deletion")
        edits.append([z, a, b, *report])
    full_extra = fp.acquisition(full)((*BASES, 43, 55))
    orders = [fp.analyse([t]) for t in full_extra]
    return {
        "centre": n,
        "distinct": total,
        "ends": len(graph),
        "threshold": threshold,
        "masks": list(powers.values()),
        "edits": edits,
        "inert": total - len(items),
        "loops": full,
        "extra": orders,
    }, witness


def one_block():
    # Exhaustive parity projection on the independent triple A,B,G.
    rows = [(1, 0, 0), (0, 1, 0), (1, 1, 2), (1, 2, 0)]
    lifts = [set() for _ in range(16)]
    for v in product(range(4), repeat=3):
        live = sum(
            1 << j for j, row in enumerate(rows) if sum(a * b for a, b in zip(row, v)) % 4 == 0
        )
        for m in range(16):
            if m & live == m:
                lifts[m].add(tuple(x % 2 for x in v))
    a = [
        len(set.intersection(lifts[0], *(lifts[1 << i] for i in range(4) if j >> i & 1)))
        for j in range(16)
    ]
    return [u.zeta(u.coefficients(v)) for v in (a, list(map(len, lifts)))]


def submenu():
    control = fp.large_chart()
    f, g = one_block()
    with TemporaryDirectory(prefix="xxii-digits-") as tmp:
        result = check_output(
            [build(tmp, "faces", Path(__file__).parent)], input=" ".join(map(str, f + g)), text=True
        )
    records = [list(map(int, t.split())) for t in result.splitlines()]
    if any(t[2] != comb(16, t[0]) for t in records) or not records[-1][3]:
        raise ArithmeticError("menu coverage")
    _, _, _, _, sel, m, l, z = records[-1]
    sub = [b for i, b in enumerate(control["bases"]) if sel >> i & 1]

    def local(q):
        return sum(((q >> i) & 1) << j for j, i in enumerate(fp.indices(sel)))

    a, b, w = map(local, (m, l, z))
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 1282529)
    rows = [u.observe(loops, k)[0] for k in sub]
    # Fresh direct stack every time, independent of the four-block recurrence.
    gaps = []
    for s in range(1 << len(sub)):
        stack = [rows[i] for i in fp.indices(s)]
        left = len(u.basis(u.parity(row) for row in stack))
        right = len(u.flags(u.reduce_flags(stack, depth=2))[-1])
        gaps.append((1 << (len(loops) - left)) - (1 << (len(loops) - right)))
    values = u.zeta(u.coefficients(gaps))
    v, y = (ix.walsh([values[j | s] for s in range(len(values))]) for j in (a, b))
    different = [i for i in range(len(v)) if v[i] != y[i]]
    if (
        values[a] != values[b]
        or values[a | w] == values[b | w]
        or min(i.bit_count() for i in different) < 3
    ):
        raise ArithmeticError("low-order collision")
    return {
        "control": control,
        "block": [f, g],
        "search": records,
        "bases": sub,
        "masks": [a, b, w],
        "answers": [values[a], values[a | w], values[b | w]],
        "modes": [[i, v[i], y[i]] for i in different],
    }


def run(times, inputs):
    primes = ix.sieve(12000)
    start = perf_counter()
    charts = [ix.chart(n, b, primes) for n in centres(primes) for b in BASES]
    times["geometry"] = perf_counter() - start
    stats = Counter()
    for c in charts:
        stats.update(squares=c["squares"], returns=c["spectrum"][2])
        for record in c["charts"].values():
            stats.update(
                unequal=record.get("unequal", 0), unequal_return=record.get("unequal_return", 0)
            )
    start = perf_counter()
    typed = []
    sample = None
    for n, graph in sorted(x.extract(charts).items()):
        z, witness = edited(n, graph)
        typed.append(z)
        sample = sample or witness
    times["edits"] = perf_counter() - start
    start = perf_counter()
    suffix = blocks(primes)
    times["suffix"] = perf_counter() - start
    start = perf_counter()
    menu = submenu()
    times["minimum"] = perf_counter() - start
    return {
        "totals": stats,
        "charts": charts,
        "complexes": typed,
        "sample": sample,
        "blocks": suffix,
        "menu": menu,
    }
