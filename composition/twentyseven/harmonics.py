"""Positive and single-clear harmonic tests on the six- and seven-arm catalogues."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..twentysix import harmonics as old
from ..twentysix import wires
from .common import HERE, get


def args(groups, d):
    seq = [f"{d} {len(groups)}"]
    for v in groups:
        seq.append(str(len(v)))
        seq.extend(f"{x % (1 << 64)} {x >> 64}" for x in v)
    return "\n".join(seq) + "\n"


def seven():
    panel = get("wires")
    classes = {}
    rows = []
    for rec, v in zip(panel["search"]["hits"], panel["replay"]["rows"], strict=True):
        cells = wires.prior.cells([panel["search"]["types"][k] for k in rec[8:]], rec[1:8])
        values = [x - 2 * y for x, y in cells]
        margin = sum(values[k] for k in (0, *wires.BITS))
        if (
            min(values[k] for k in wires.BITS) <= margin
            or max(values[j] for j, m in wires.TOP) >= 0
        ):
            raise ArithmeticError("alias")
        if (
            not cells[0][0] > cells[0][1]
            or sum(x - 3 * y for j, (x, y) in enumerate(cells) if not j or x > 3 * y) > 0
        ):
            raise ArithmeticError("price")
        possible = [(j, m) for j, m in wires.TOP if margin + values[j] >= 0]
        winners = []
        least = margin

        def visit(m, p, i):
            nonlocal least
            if p <= 0:
                raise ArithmeticError("exact price tie")
            winners.append(m)
            least = min(least, p)
            for k in range(i, len(possible)):
                j, u = possible[k]
                if u & m == u and p + values[j] >= 0:
                    visit(m | 1 << j, p + values[j], k + 1)

        visit(wires.STAR, margin, 0)
        counts = Counter(m.bit_count() for m in winners)
        assert [counts[j] for j in range(8, max(counts) + 1)] == v[2] and least == v[3]
        f = classes.setdefault(tuple(sorted(winners)), len(classes))
        rows.append(f)
    if sum(sum(r[2]) for r in panel["replay"]["rows"]) != 625659:
        raise ArithmeticError("total")
    return rows, list(classes)


def parse(raw, d):
    data = []
    for line in raw.splitlines():
        it = iter(map(int, line.split()))
        live, cols = next(it), next(it)
        measurements = []
        for j in range(4):
            depth, degree, n = next(it), next(it), next(it)
            curve = [[next(it), next(it)] for k in range(n // 2)]
            measurements.append([depth, degree, curve])
        common = [[next(it), next(it), next(it)] for k in measurements[0][2]]
        row = dict(live=live, labels=cols, measure=measurements, price=common)
        if d == 6:
            row.update(
                visits=next(it),
                eligible=next(it),
                known=[[next(it) for k in range(63)] for i in range(4)],
                hidden=[next(it) for k in range(5)],
                undo=[[next(it) for k in range(5)] for i in range(4)],
            )
        if next(it, None) is not None:
            raise ArithmeticError("length")
        data.append(row)
    return data


def solve(exe, groups, d):
    return parse(check_output([exe], input=args(groups, d), text=True), d)


def examples(groups, spectra, w):
    # Find a common-cost cheapest decision with more than one answer menu,
    # even with access to the entire positive price profile.
    low, high = old.old.shadows(w)
    k = next(i for i, v in enumerate(spectra) if v["price"][-1][2])
    good = set(groups[k])

    def answers(m):
        cost = min((u & ~m).bit_count() for u in low[1:] if m | u not in good)
        return [
            i for i, v in enumerate(low) if i and m | v not in good and (v & ~m).bit_count() == cost
        ]

    def future(m):
        return tuple(v for v in low if m | v in good)

    buckets = {}
    for m in sorted(good):
        menu = answers(m)
        for x, a in buckets.get(future(m), []):
            if a == menu:
                continue
            # Every hypothetical continuation to a safe ideal is absorbing
            # for these star-containing histories. Enumerate a smaller set
            # of positive suffixes that suffice to witness a difference.
            if all((x | q in good) == (m | q in good) for q in good):
                if not set(a) & set(menu):
                    raise ArithmeticError("choice")
                return [k, x, m, a, menu]
        buckets.setdefault(future(m), []).append((m, menu))
    raise ArithmeticError("missing witness")


def cross(six):
    # Mask bit m records availability of the m-subset of six added labels.
    # Clearing a doubleton removes only faces containing it.
    panel = get("harmonics")["digits"]
    star = 1 + sum(1 << j for j in (1, 2, 4, 8, 16, 32))
    assert six[0] == [star]
    high = old.old.shadows(6)[1]
    full = (1 << 64) - 1
    for j in range(64):
        if j.bit_count() == 2:
            assert (star | 1 << j) & ~high[j] == star and full & ~high[j] != star
    rows = []
    for j in range(64):
        if j.bit_count() != 2:
            continue
        terms = []
        for p in (panel, panel["other"]):
            trial = []
            for rec in p["records"]:
                stats = []
                for x in (star | 1 << j, full, star, full & ~high[j]):
                    # Labels are stack-specific. Bill per requested face,
                    # separately on the two histories.
                    fees = sum(rec[m][3][0].bit_count() for m in old.old.bits(x))
                    eligible = sum(rec[m][0] == 3 for m in old.old.bits(x))
                    stats.append([fees, eligible])
                trial.append(stats)
            terms.append(trial)
        rows.append([j, terms])
    # Restore the actual signed pivot rows of the first disappearing full face.
    from ..twentysix import digits

    keys, bases = digits.words()
    labels = []
    for t, p in zip(digits.marks(), (panel, panel["other"])):
        chart = digits.u.reduce_flags(
            [
                r
                for b in (*digits.u.BASES, *(bases[j] for j in keys[0]))
                for r in digits.u.observe(t[4], b)
            ]
        )
        support = p["records"][0][63][3][0]
        pivots = [(d, m, row) for d, group in enumerate(chart) for m, row in group]
        labels.append([t[0], support, [[i, *pivots[i]] for i in old.old.bits(support)]])
    return dict(rows=rows, labels=labels)


def run(times, inputs):
    started = perf_counter()
    before = get("harmonics")["wire"]
    six = before["groups"]
    active = [i for i, v in enumerate(before["rows"]) if v[1] == 3]
    assert len(active) == 49 and len(before["rows"]) == 2020
    rows, groups = seven()
    # Omit the physical final singleton after aliasing the final arm
    # to its predecessor. No positive-price violation survives.
    alias = [
        sum(1 for g in fam for m in g if not m & (1 << (1 << (w - 1))))
        for fam, w in ((six, 6), (groups, 7))
    ]
    assert alias == [0, 0]
    times["prepare"] = perf_counter() - started
    with TemporaryDirectory() as d:
        started = perf_counter()
        exe = build(d, "harmonics", HERE)
        second = solve(exe, groups, 7)
        times["seven"] = perf_counter() - started
        started = perf_counter()
        first = solve(exe, six, 6)
        for v, (k, f) in zip(first, before["spectra"], strict=True):
            if [v["live"], v["measure"]] != [k, f]:
                raise ArithmeticError("XXVI")
        times["six"] = perf_counter() - started
    started = perf_counter()
    transfer = cross(six)
    data = dict(
        seven=dict(rows=rows, groups=groups, spectra=second, example=examples(groups, second, 7)),
        six=dict(short=active, spectra=first, example=examples(six, first, 6)),
        cross=transfer,
        alias=alias,
    )
    times["reverse"] = perf_counter() - started
    return data
