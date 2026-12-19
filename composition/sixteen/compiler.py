"""Price joint synthesis with all local three-letter input forms available."""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from itertools import product, combinations
from ..campaign15 import ARCHIVE as XV
from ..fifteen.compiler import library, orient, support, bases, embed, compact, indices, ARCHIVE
from ..six.overlap import solve

UNIT = tuple(tuple(int(i == j) for i in range(9)) for j in range(9))


@lru_cache(None)
def alphabet(axis):
    return tuple(
        sorted(
            {
                embed(orient(v), axis, j)
                for j in range(3)
                for v in product((-1, 0, 1), repeat=3)
                if any(v)
            }
        )
    )


def joint(job):
    axis, rows = job
    r = solve(rows + UNIT, cap=1000000, extra=alphabet(axis))
    return dict(
        gates=r["gates"],
        outputs=r["outputs"][: len(rows)],
        states=r["states"],
        size=r["alphabet"],
        cost=len(r["gates"]),
    )


def price(job):
    return joint(job)["cost"]


def full(times, inputs):
    # Also test all signed pairs and triples, including cross-row parents.
    hosts, _ = library()
    lib = tuple(
        tuple((1, *sign)[s.index(j)] if j in s else 0 for j in range(9))
        for k in (2, 3)
        for s in combinations(range(9), k)
        for sign in product((1, -1), repeat=k - 1)
    )
    ids = {}
    links = [[ids.setdefault(rows, len(ids)) for rows in zip(*host)] for host in hosts]
    programs = []
    for rows in ids:
        r = solve(rows, cap=1000000, extra=lib)
        programs.append(
            dict(
                gates=r["gates"],
                outputs=r["outputs"],
                states=r["states"],
                alphabet=r["alphabet"],
                after=r["reversed"],
            )
        )
    prices = [
        len(programs[i]["gates"]) + len(programs[j]["gates"]) + programs[k]["after"]
        for i, j, k in links
    ]
    return dict(prices=prices, programs=programs, links=links)


def envelope(rows):
    for p, (a, *plan) in sorted(rows.items()):
        lo = max([Fraction(0)] + [Fraction(a - r[0], q - p) for q, r in rows.items() if q > p])
        hi = min((Fraction(r[0] - a, p - q) for q, r in rows.items() if q < p), default=None)
        if hi is None or hi > lo:
            yield [p, a, str(lo), str(hi) if hi is not None else None, *plan]


def run(times, inputs):
    old = json.loads((XV / "compiler.json").read_text())

    # The incumbent is piecewise linear. Compare at endpoints and infinity.
    @lru_cache(None)
    def limit(mask, p):
        lines = old["curves"][mask - 1]
        if p < min(r[0] for r in lines):
            return float("inf")
        return max(a + (q - p) * Fraction(lo) for q, a, lo, *_ in lines).__ceil__()

    hosts, _ = library()
    lib = list(bases())
    letters = {}
    dot = []
    for i in range(9):
        choices = []
        for j, pairs in enumerate(lib):
            mask = 0
            keys = set()
            for u, v in pairs:
                a = embed(u, 0, i // 3)
                b = embed(orient(v), 1, i % 3)
                keys.add((a, b))
                for axis, w in enumerate((a, b)):
                    if sum(map(abs, w)) > 1:
                        mask |= 1 << letters.setdefault((axis, w), len(letters))
            choices.append((j, keys, mask))
        dot.append(choices)
    names = list(letters)

    @lru_cache(None)
    def menu(i, products, known):
        opts = {0: (0, ())}
        for j, keys, mask in dot[i]:
            hit = len(keys & products)
            if hit > opts.get(mask & ~known, (0,))[0]:
                opts[mask & ~known] = (hit, ((i, j),))
        return compact(opts)

    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    outprices = []
    for cert in panel["certificates"]:
        costs = [r[-1] for r in panel["baseline"]]
        for on, off, v in cert["cubes"]:
            if v[-1]:
                for m in range(1, 512):
                    if m & on == on and not m & off:
                        costs[m - 1] += v[-1]
        outprices.append(costs)
    counts = Counter()
    tasks = {}
    check = []
    for j, host in enumerate(hosts):
        active = support(host)
        keys = [(orient(a), orient(b)) for a, b, c in host]
        for m in range(1, 512):
            used = frozenset(v for v, s in zip(keys, active) if s & m)
            target = [{w[t] for w in used if sum(map(abs, w[t])) > 1} for t in (0, 1)]
            known = sum(1 << idx for (axis, w), idx in letters.items() if w in target[axis])
            p = len(used)
            # Absolute lower bound on both input programs. Keep the output program of XIV.
            fixed = outprices[j][m - 1]
            lower = fixed + sum(map(len, target))

            def record(r, choices):
                for extra, (saved, how) in choices.items():
                    count = p + 3 * r.bit_count() - saved
                    counts["retained"] += 1
                    if lower + 2 * r.bit_count() + extra.bit_count() >= limit(m | r, count):
                        continue
                    ids = []
                    for t in (0, 1):
                        rows = tuple(
                            sorted(
                                target[t]
                                | {names[i][1] for i in indices(extra) if names[i][0] == t}
                            )
                        )
                        ids.append(tasks.setdefault((t, rows), len(tasks)))
                    check.append(
                        (m | r, count, fixed + 2 * r.bit_count(), j, m, how, saved, ids, extra)
                    )

            work = {0: {0: (0, ())}}
            record(0, work[0])
            for i in indices(511 ^ m):
                opts = menu(i, used, known)
                for r, plans in list(work.items()):
                    nxt = {}
                    for u, (h, path) in plans.items():
                        for v, (k, steps) in opts.items():
                            if h + k > nxt.get(u | v, (-1,))[0]:
                                nxt[u | v] = (h + k, path + steps)
                    work[r | 1 << i] = compact(nxt)
                    record(r | 1 << i, work[r | 1 << i])
    with ProcessPoolExecutor(4) as pool:
        prices = list(pool.map(price, tasks, chunksize=8))
    ledger = [{p: [a, *rest, False] for p, a, lo, hi, *rest in lines} for lines in old["curves"]]
    for mask, p, a, j, m, how, saved, ids, extra in check:
        total = a + sum(prices[i] for i in ids)
        before = ledger[mask - 1].get(p)
        if not before or total < before[0]:
            ledger[mask - 1][p] = [total, j, m, how, saved, True]
    curves = [list(envelope(v)) for v in ledger]
    trials = {}
    for c in (1, 12, 16, 24, 32, 64, 128):
        scores = [
            [min(p * c + a for p, a, *_ in row) for row in table]
            for table in (old["curves"], curves)
        ]
        trials[c] = dict(
            before=sum(scores[0]), after=sum(scores[1]), wins=sum(a > b for a, b in zip(*scores))
        )
    counts.update(
        screened_in=len(check),
        tasks=len(tasks),
        triples=sum(any(sum(map(abs, names[i][1])) == 3 for i in indices(r[-1])) for r in check),
    )
    return dict(counts=counts, prices=trials, curves=curves)
