"""Finite fold tests for the Campaign XX assessment. Run as composition.fold_pilot."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations
from math import factorial
from random import Random
from string import ascii_lowercase as letters

from .campaign19 import ARCHIVE, render
from .geometry import indices
from .nineteen import fox, trees, union
from .nineteen.comparisons import Support
from .nineteen.comparisons import j as jobs
from .nineteen.variations import boundary, projected, vector


def profile(values):
    """Complement coordinates for arbitrary idempotent insertions."""
    n = len(values)
    a = values[::-1]
    bit = 1
    while bit < n:
        for i in range(n):
            if bit & i:
                a[i] -= a[i ^ bit]
        bit <<= 1
    active = [t for t, x in enumerate(a) if x and t]
    # The union of the unhit supports determines precisely which they are.
    keys = []
    for m in range(n):
        live = 0
        for t in active:
            if not t & m:
                live |= t
        keys.append(live)
    return keys


def unions():
    panels = json.loads((union.ARCHIVE / "union.json").read_text())["panels"]
    results = []
    split = None
    for i, r in enumerate(panels):
        value = [
            0 if m & r["neutral"] else sum(x for h, x in r["terms"] if m & h == h)
            for m in range(256)
        ]
        keys = profile(value)
        # Compare with literal continuation tables for all 256 masks.
        representatives = {}
        classes = {}
        for m, k in enumerate(keys):
            row = tuple(value[m | a] for a in range(256))
            if representatives.setdefault(k, row) != row or classes.setdefault(row, k) != k:
                raise ArithmeticError("insertion class")
        variables = sum(
            1 << j for j in range(8) if any(value[m] != value[m ^ (1 << j)] for m in range(256))
        )
        if variables != keys[0]:
            raise ArithmeticError("essential labels")
        if split is None:
            for a, b in combinations(range(256), 2):
                if keys[a] != keys[b] or (a ^ b) & variables == 0:
                    continue
                bit = a & b
                while bit:
                    h = bit & -bit
                    bit ^= h
                    if value[a & ~h] != value[b & ~h]:
                        split = dict(
                            panel=i,
                            centre=r["centre"],
                            level=r["level"],
                            axes=[*union.u.BASES, *r["extra"]],
                            masks=[a, b],
                            clear=h,
                            before=value[a],
                            after=[value[a & ~h], value[b & ~h]],
                        )
                        break
                if split:
                    break
        results.append((len(set(value)), len(classes), 1 << variables.bit_count()))
    return dict(
        panels=len(panels),
        masks=256 * len(panels),
        totals=list(map(sum, zip(*results))),
        histogram=sorted((*k, v) for k, v in Counter(results).items()),
        split=split,
    )


def shuffle_first(order, free):
    """First interleaving in lexicographic order, preserving the active order."""
    out = []
    free = list(indices(free))
    for i in order:
        while free and free[0] < i:
            out.append(free.pop(0))
        out.append(i)
    return tuple(out + free)


def schedule(m, base, entries):
    """Fold by unhit centred supports. Restore inert tests, including their tie multiplicity."""
    supports = sorted({k // 16 for k, x in entries.items() if x})
    hit = [sum(1 << j for j, t in enumerate(supports) if t >> i & 1) for i in range(m)]
    edges = 0

    @cache
    def solve(live):
        nonlocal edges
        if not live:
            return 0, (), 1
        best = None
        count = 0
        choices = [i for i in range(m) if live & hit[i]]
        active = sum(1 << i for i in choices)
        for i in choices:
            edges += 1
            rest, seq, mult = solve(live & ~hit[i])
            cost = rest + sum(entries.get(16 * supports[k] + i, 0) for k in indices(live & hit[i]))
            free = (active ^ (1 << i)) ^ sum(1 << j for j in seq)
            candidate = (cost, (i, *shuffle_first(seq, free)))
            ways = mult * (factorial(len(choices) - 1) // factorial(len(seq)))
            if best is None or cost < best[0]:
                best, count = candidate, ways
            elif cost == best[0]:
                best = min(best, candidate)
                count += ways
        return (*best, count)

    price, seq, ties = solve((1 << len(supports)) - 1)
    free = ((1 << m) - 1) ^ sum(1 << i for i in seq)
    return dict(
        price=price + base,
        order=list(shuffle_first(seq, free)),
        ties=ties * (factorial(m) // factorial(len(seq))),
        supports=len(supports),
        states=solve.cache_info().currsize,
        edges=edges,
    )


def jones():
    ref = json.loads((ARCHIVE / "comparisons.json").read_text())
    rng = Random(19190)
    g, roots, _ = jobs.p.graph()
    cal = jobs.calibration()
    rows = []
    for name in dict.fromkeys(r["name"] for r in ref):
        if name.startswith("stress"):
            qs = jobs.perturb(Random(int(name[6:])))
        elif name.startswith("perturb"):
            qs = jobs.perturb(rng)
        else:
            qs = [jobs.population(rng, name, rng.choice([4, 32, 128])) for _ in range(48)]
        masks, work, width = jobs.t.compile_batch(g, roots, qs)
        costs, _ = jobs.e.charge(g, [dict(zip(letters, q)) for q in qs], cal)
        groups = list(jobs.grouped(work).items())
        for record in ref:
            if record["name"] != name:
                continue
            state = Support(14, False)
            charges = width if record["mode"] == "width" else costs
            for f, z in zip(jobs.failures(masks, len(charges)), charges, strict=True):
                state.update(groups, f, z, 1)
            r = schedule(14, state.base, state.values)
            if any(r[k] != record[k] for k in ("price", "order", "ties")):
                raise ArithmeticError((record, r))
            rows.append([name, record["mode"], r["supports"], r["states"], r["edges"]])
    return dict(
        rows=rows,
        primary=[sum(v[k] for v in rows[:16]) for k in (3, 4)],
        stress=[sum(v[k] for v in rows[16:]) for k in (3, 4)],
    )


def currents():
    # Numeric consumer prices as in XIX. A right attachment is [N,L_k]=[k in T] N.
    alphabet = [(0, 0, 0)] + [
        (d, i, j) for d in range(1, 16) for i, j in permutations(indices(d), 2)
    ]

    def read(key, s):
        d, i, j = key
        return sum(
            u * ((u >> i & 1) - (u >> j & 1))
            for t in range(1, 16)
            if not (d | s) & ~t
            for u in range(1, 16)
            if not u & ~t
        )

    a = [[read(key, s) for s in range(16)] for key in alphabet]
    for (d, i, j), row in zip(alphabet[1:], a[1:], strict=True):
        for s, v in enumerate(row):
            h = (d | s).bit_count()
            if v != (2**i - 2**j) * 2 ** (h - 2) * 3 ** (4 - h):
                raise ArithmeticError("attachment")
    sizes = {
        m: len({tuple(r[k] for k in [0, *(1 << i for i in indices(m))]) for r in a})
        for m in range(16)
    }
    s = min((m for m, v in sizes.items() if v == len(a)), key=lambda m: (m.bit_count(), m))
    i, j, k = next(
        (i, j, k)
        for i, j in combinations(range(len(a)), 2)
        for k in range(4)
        if a[i][0] == a[j][0] and a[i][1 << k] != a[j][1 << k]
    )
    return dict(
        symbols=len(a),
        observed=sizes[0],
        probes=list(indices(s)),
        best=[max(v for m, v in sizes.items() if m.bit_count() == k) for k in range(5)],
        example=[alphabet[i], alphabet[j], a[i][0], k, a[i][1 << k], a[j][1 << k]],
    )


def walsh():
    cases = list(trees.cases())
    old = json.loads((ARCHIVE / "trees.json").read_text())["records"]
    stats = []
    witness = None
    for cid, (data, record) in enumerate(zip(trees.solve(cases, 0), old, strict=True)):
        shared, *r = data
        groups = defaultdict(list)
        for i in range(0, 9800, 4):
            z, d, a, c = r[i : i + 4]
            groups[d, a].append((z, c))
        if shared or len(groups) != record["classes"]:
            raise ArithmeticError("tree grouping")
        counts = [Counter(c for z, c in rows) for rows in groups.values()]
        diffs = [max(b) - min(b) for b in counts]
        equal = sum(n * (n - 1) // 2 for b in counts for n in b.values())
        if equal != record["pairs"] - record["unequal"]:
            raise ArithmeticError("pair count")
        stats.append(
            [
                len(groups),
                sum(map(len, counts)),
                sum(d > 0 for d in diffs),
                max(diffs),
                max(map(len, counts)),
                max(max(b.values()) for b in counts),
                equal,
            ]
        )
        for (d, a), rows in groups.items():
            low = min(rows, key=lambda x: x[1])
            high = max(rows, key=lambda x: x[1])
            if witness is None or high[1] - low[1] > witness["spread"]:
                witness = dict(
                    case=cid, distance=d, hops=a, low=low, high=high, spread=high[1] - low[1]
                )

    def summary(block):
        return [(sum if i in (0, 1, 2, 6) else max)(v) for i, v in enumerate(zip(*block))]

    return dict(fit=summary(stats[:8]), held=summary(stats[8:]), witness=witness)


def pencil():
    # Order two uses radicands (1,2,3,5,6,7,10,11).
    t, radicals, rows, _ = fox.clock_rows(6)
    w = [[1, 1, 1, 5, 11], [3, 5, 6, 5, 3]]
    extra = [fox.x.evaluate(b, list(zip(*rows[16:21]))) for b in w]
    basic = rows[:16]
    reduced = basic + extra
    k = fox.kernel(reduced)
    gradient = [fox.x.evaluate(range(1, 7), fox.hessian(t, v)) for v in fox.kernel(basic)]
    if (
        radicals != [1, 2, 3, 5, 6, 7, 10, 11]
        or len(k) != 6
        or fox.rank(gradient) != 2
        or any(any(fox.x.evaluate(range(1, 7), fox.hessian(t, v))) for v in k)
    ):
        raise ArithmeticError("gradient response")
    return t, k, w


def fox_response():
    t, k, weights = pencil()
    # Evaluate quintics on all nonnegative integer vectors summing to five.
    triples = list(combinations(range(5), 3))
    minors = list(combinations_with_replacement(triples, 2))
    quadratics = list(combinations_with_replacement(range(6), 2))
    values = []
    for abc in combinations_with_replacement(range(6), 5):
        h = fox.hessian(t, [sum(k[i][j] for i in abc) for j in range(21)])
        a = [fox.determinant([[h[i][j] for j in b] for i in r]) for r, b in minors]
        u = [abc.count(i) for i in range(6)]
        values.append([d * u[i] * u[j] for i, j in quadratics for d in a])
    prime = 1009
    basis = {}
    certificate = []
    for number, w in enumerate(zip(*values)):
        v = [x % prime for x in w]
        for i, b in basis.items():
            if v[i]:
                v = [(x - v[i] * y) % prime for x, y in zip(v, b)]
        if any(v):
            i = next(i for i, x in enumerate(v) if x)
            inv = pow(v[i], -1, prime)
            basis[i] = [x * inv % prime for x in v]
            certificate.append(number)
            if len(basis) == 252:
                break
    if len(basis) != 252:
        raise ArithmeticError("quintics")
    return dict(
        weights=weights, gradient_rank=2, remaining=len(k), prime=prime, columns=certificate
    )


def boundary_rank():
    """Projection away from supports meeting tests 4, 5, 6, 11 (mask 1080)."""
    p = 1000000007
    trials = []
    B = list(boundary())
    cal = jobs.calibration()
    piv = [{}, {}]
    cols = [set(), set()]

    def add(batch):
        for a in range(0, len(batch), 128):
            part = batch[a : a + 128]
            g, wx, c = projected(part, cal)
            for t, charges in enumerate((wx, c)):
                for (f, q), z in zip(part, charges):
                    v = {
                        k: x % p
                        for k, x in vector(
                            f, {u: sum(z[i] for i in ids) for u, ids in g.items()}
                        ).items()
                        if not (k // 16) & 1080
                    }
                    cols[t].update(v)
                    while v:
                        i = min(v)
                        if i not in piv[t]:
                            inv = pow(v[i], -1, p)
                            piv[t][i] = {k: x * inv % p for k, x in v.items()}
                            break
                        y = v[i]
                        for k, x in piv[t][i].items():
                            v[k] = (v.get(k, 0) - y * x) % p
                            if not v[k]:
                                del v[k]
        trials.append([len(batch), *[len(piv[i]) for i in (0, 1)]])

    add(B)
    batch = []
    for f, q in B:
        for i, key in [
            (1, "w"),
            (2, "g"),
            (3, "f"),
            (7, "r"),
            (8, "v"),
            (10, "i"),
            (12, "b"),
            (13, "s"),
            (14, "t"),
        ]:
            if not (f >> (i - 1) & 1):
                continue
            z = list(q)
            z[letters.index(key)] += 2**2048
            batch.append((f, tuple(z)))

    add(batch)
    batch = []
    for f, q in B:
        if f & 3:
            continue
        for key in "wg":
            z = list(q)
            z[letters.index(key)] += 2**2048
            batch.append((f, tuple(z)))

    add(batch)
    g, _, _ = projected(B, cal)
    assert len({f for f, q in B}) == 64 and all(f & 3 in (0, 3) and not f & 1080 for f, q in B)
    assert {u for u in g if not u & 1080 and u & 3 in (1, 2)} == {1, 2, 2 | 4 | 512}
    for i in (0, 1):
        assert len(piv[i]) == 432 and len(cols[i]) == 448
        assert Counter((k // 16 & 3, k % 16 + 1) for k in cols[i] - set(piv[i])) == {(2, 10): 16}

    masks = {f for f, q in B}
    if masks != {
        f for f in range(1 << 14) if not f & 1080 and f & 6148 == 6148 and f & 3 in (0, 3)
    }:
        raise ArithmeticError("boundary family")
    # A global upper bound for these masks from all possible consumer sets.
    upper = 0
    for t in range(1 << 14):
        if t & 1080 or t & 6148 != 6148:
            continue
        if t & 3 in (0, 3):
            upper += t.bit_count() - 1
        else:
            upper += 1 + int(t & 3 == 2 and bool(t & 512))
    assert upper == 432
    return dict(trials=trials, upper=upper, active=len(cols[0]), lower=89088 + 2816 + upper)


def run():
    return dict(
        boundary=boundary_rank(),
        fox=fox_response(),
        currents=currents(),
        unions=unions(),
        walsh=walsh(),
        jones=jones(),
    )


if __name__ == "__main__":
    print(render(run()))
