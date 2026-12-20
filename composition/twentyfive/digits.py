"""Exact minimal six-class support counts after a marked loop deletion."""

import json
from collections import defaultdict
from math import prod
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import compress

from ..campaign24 import ARCHIVE
from ..nine.matrix import build
from ..twelve import union as u
from ..twentyfour import digits as old


def bits(v):
    return tuple(u.parity([t >> j for t in v]) for j in range(3))


def pool(data, depth):
    weights, first, target, *_ = data
    p = 1 << depth
    pools = defaultdict(list)
    modules = []
    for i, g in enumerate(weights):
        flags = u.flags(u.reduce_flags(g, depth=depth))
        if not flags[-1] or len(u.basis(flags[-1] + [target])) == len(flags[-1]):
            continue
        # The eligible groups here have one or two independent unit pivots.
        basis = []
        for r in g:
            if len(u.basis([u.parity(x) for x in [*basis, r]])) > len(basis):
                basis.append(r)
        if len(basis) not in (1, 2) or any(len(x) != len(basis) for x in flags):
            raise ArithmeticError("nonfree singleton")
        values = {(0,) * 21}
        for v in basis:
            values = {
                tuple((a + j * b) % p for a, b in zip(w, v)) for w in values for j in range(p)
            }
        if len(values) != p ** len(basis) or any(tuple(t % p for t in v) not in values for v in g):
            raise ArithmeticError("group")
        key = tuple(sorted(values))
        if key not in pools:
            modules.append(list(map(bits, basis)))
        pools[key].append(i)
    return modules, list(pools.values())


def protocol(depth, data, qs):
    modules, classes = pool(data, depth)
    args = [f"{depth} {len(classes)} {len(qs)} {data[2]}"]
    for group in modules:
        args.append(" ".join(map(str, [len(group), *(k for v in group for k in v)])))
    for v in qs:
        args.append(" ".join(map(str, bits(v))))
    return "\n".join(args) + "\n", classes


def solve(exe, depth, data, qs):
    inp, classes = protocol(depth, data, qs)
    from subprocess import check_output

    raw = check_output([exe], input=inp, text=True)
    results = []
    pending = []
    factors = list(data[0].values())
    counts = [sum(factors[i] for i in g) for g in classes]
    inverse = {i: j for j, g in enumerate(classes) for i in g}
    previous = json.loads((ARCHIVE / "digits.json").read_text())["second"]
    for row in raw.splitlines():
        if not row.startswith("case"):
            pending.append(tuple(map(int, row.split())))
            continue
        wins, first, *work = map(int, row.split()[1:])
        q = qs[len(results)]
        compressed = pending
        pending = []
        if wins != len(compressed) or compressed != sorted(set(compressed)):
            raise ArithmeticError("order")
        if depth == 2:
            prev = next(v for v in previous if v["q"] == list(bits(q)[:2]))
            if bool(wins) != bool(prev["example"]):
                raise ArithmeticError("XXIV")
            if wins and tuple(sorted(inverse[j] for j in prev["example"])) not in compressed:
                raise ArithmeticError("missing prior gain")
        total = sum(prod(len(classes[i]) for i in x) for x in compressed)
        mass = sum(prod(counts[i] for i in x) for x in compressed)
        example = [classes[i][0] for i in compressed[0]] if wins else []
        results.append(
            dict(
                q=bits(q),
                work=list(zip(work[::2], work[1::2])),
                wins=wins,
                arrival=first,
                classes=total,
                mass=mass,
                example=example,
                labels=compress(b"".join(map(bytes, compressed)), 9).hex(),
            )
        )
    if len(results) != len(qs) or pending:
        raise ArithmeticError("cases")
    return classes, results


def textrows(rows):
    return str(len(rows)) + " " + " ".join(str(t) for v in rows for t in bits(v))


def verify(exe, data, depth, classes, results, visits, qs, initial):
    from subprocess import check_output
    from zlib import decompress

    words = list(data[1].values())
    reps = [words[g[0]] for g in classes]
    lines = [f"{depth} {len(reps)} {len(visits) + len(initial)}"]
    assignments = []
    table = []
    for case in results:
        r = decompress(bytes.fromhex(case["labels"]))
        if len(r) != 6 * case["wins"]:
            raise ArithmeticError("compressed")
        table.append(str(case["wins"]) + " " + " ".join(map(str, r)))
    for i, wt, loops, h, q in [*initial, *visits]:
        j = qs.index(tuple(v % (1 << depth) for v in q))
        case = results[j]
        lines.extend([str(h), textrows([r for b in u.BASES for r in u.observe(loops, b)])])
        lines.extend(textrows(u.observe(loops, b)) for b in reps)
        lines.append(table[j])
        a = old.replay(loops, h, case["example"], words)
        if a and (a[1][0] != depth or min(a[1][1:]) <= depth):
            raise ArithmeticError("replay")
        assignments.append([i, wt, j, a])
    raw = check_output([exe], input="\n".join(lines) + "\n", text=True)
    rows = raw.splitlines()
    for a, s in zip(assignments, rows[:-1], strict=True):
        counts = list(map(int, s.split()))
        if sum(counts) != results[a[2]]["wins"]:
            raise ArithmeticError("counts")
        a.append(counts)
    return assignments, int(rows[-1])


def run(times, inputs):
    t = perf_counter()
    trials = list(old.histories())
    data = old.old.quotient(*next(old.old.controls()))
    initial = [[-1 - i, 0, w, h, (0,) * 21] for i, (w, h) in enumerate(old.old.controls())]
    if data != old.old.quotient(*initial[1][2:4]):
        raise ArithmeticError("quotient")
    visits = [[k, wt, loops, h, q] for k, wt, pair, j, before, loops, h, dropped, q in trials]
    if trials[10][3] != 20 or len(visits) != 100:
        raise ArithmeticError("next edit")
    times["input"] = perf_counter() - t
    archive = {}
    with TemporaryDirectory(prefix="xxv-digits-") as tmp:
        exe = build(tmp, "digits", Path(__file__).parent)
        replay = build(tmp, "six_replay", Path(__file__).parent)
        for depth in (2, 3):
            qs = list(
                dict.fromkeys(
                    tuple(x % (1 << depth) for x in r[-1]) for r in [visits[10], *initial, *visits]
                )
            )
            t = perf_counter()
            classes, results = solve(exe, depth, data, qs)
            times["depth" + str(depth)] = perf_counter() - t
            t = perf_counter()
            assignments, checks = verify(replay, data, depth, classes, results, visits, qs, initial)
            times["verify" + str(depth)] = perf_counter() - t
            archive[str(depth)] = dict(
                groups=classes,
                panel=results,
                visits=assignments,
                checks=checks,
                paths=sum(wt for k, wt, j, v, c in assignments if v),
                total=sum(wt * results[j]["classes"] for k, wt, j, v, c in assignments),
                mass=sum(wt * results[j]["mass"] for k, wt, j, v, c in assignments),
            )
    if archive["2"]["paths"] != 592:
        raise ArithmeticError("old path weights")
    return dict(bases=list(data[1].values()), weights=list(data[0].values()), results=archive)
