"""Partial clock sharing, signed coverage moments and last-use Gamma jets."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import comb, factorial, isqrt
from statistics import median
from time import perf_counter

from ..eleven import fox as x


def radical(e):
    d = max(i for i in range(1, isqrt(e) + 1) if e % (i * i) == 0)
    return e // (d * d), d


def rank(rows):
    pivots = {}
    for row in rows:
        v = list(map(Q, row))
        for i in range(len(v)):
            if not v[i]:
                continue
            if i not in pivots:
                pivots[i] = [a / v[i] for a in v]
                break
            v = [a - v[i] * b for a, b in zip(v, pivots[i])]
    return len(pivots)


def clock_rows(modes):
    # Zero modes may be omitted on both sides
    # because pairing a zero with any exponent gives identically zero gap.
    types = list(combinations_with_replacement(range(1, modes + 1), 2))
    basis = sorted(set(radical(i)[0] for i in range(1, 2 * modes + 1)))
    rows = []
    for n in range(x.ORDER + 1):
        for r in basis:
            line = []
            for a, b in types:
                value = sum(
                    sign * d
                    for e, sign in ((a, 1), (b, 1), (a + b, -1))
                    for key, d in [radical(e)]
                    if key == r
                )
                line.append(value * (a + b) ** n)
            rows.append(line)
    for h, (a, b) in enumerate(types):
        c = x.clock_product([a], [b])
        for j, row in enumerate(rows):
            n, i = divmod(j, len(basis))
            q = c["half_gap"].get(basis[i])
            if row[h] * (-x.RATE) ** n / factorial(n) != (Q(q[n]) if q else Q()):
                raise ArithmeticError("half log")
        for t in (Q(1, 2), Q(2, 3)):
            if t**a * t**b != t ** (a + b):
                raise ArithmeticError("exponential control")
    ranks = [rank(rows[: i * len(basis)]) for i in range(1, x.ORDER + 2)]
    return types, basis, rows, ranks


def partial():
    types, basis, rows, ranks = clock_rows(4)
    end = ranks.index(len(types)) + 1
    profiles = list(product(*(range(1 + comb(4, j)) for j in range(1, 5))))[1:]
    known = {}
    seen = [{} for _ in range(end)]
    collisions = {}
    for left, right in combinations_with_replacement(profiles, 2):
        weights = tuple(
            left[a - 1] * right[b - 1] + (left[b - 1] * right[a - 1] if a != b else 0)
            for a, b in types
        )
        pair = (left, right)
        if weights in known:
            collisions.setdefault("weights", [known[weights], pair, weights])
            continue
        known[weights] = pair
        data = x.evaluate(weights, rows[: end * len(basis)])
        if not any(data[: len(basis)]):
            raise ArithmeticError("invisible coupling")
        for k, bucket in enumerate(seen):
            key = data[: (k + 1) * len(basis)]
            if key in bucket:
                collisions.setdefault(str(k), [known[bucket[key]], pair, key])
            else:
                bucket[key] = weights
    if len(seen[-1]) != len(known):
        raise ArithmeticError("inversion")
    return dict(
        types=types,
        radicands=basis,
        rows=rows,
        ranks=ranks,
        pairs=comb(len(profiles) + 1, 2),
        weight_vectors=len(known),
        observations=[len(b) for b in seen],
        collisions=collisions,
    )


def recover(nodes, moments):
    # Apply each Lagrange basis polynomial to a signed moment sequence.
    out = []
    for e in nodes:
        poly = [Q(1)]
        for h in nodes:
            if h != e:
                poly = [(a - h * b) / (e - h) for a, b in zip([0] + poly, poly + [0])]
        out.append(sum(v * m for v, m in zip(poly, moments, strict=True)))
    return out


def mixture(inputs):
    data = json.loads((inputs / "union.json").read_text())["levels"]["3085553"]
    if any(any(r["diagonal"]) for r in data[:2]):
        raise ArithmeticError("early level")
    c = data[2]["diagonal"]
    nodes = range(2, len(c) + 2)
    moments = [sum(a * e**n for e, a in zip(nodes, c)) for n in range(len(c))]
    poles = [
        sum(a * x.leading(e)[n] for e, a in zip(nodes, c)) * (-1) ** n * factorial(n)
        for n in range(len(c))
    ]
    restored = recover(nodes, [v / x.RATE**n for n, v in enumerate(poles)])
    if poles != [m * x.RATE**n for n, m in enumerate(moments)] or c != restored:
        raise ArithmeticError("signed moments")
    half = Counter()
    for e, a in zip(nodes, c):
        r, d = radical(e)
        half[r] -= d * a
    samples = []
    for q in (Q(1, 3), Q(1, 2), Q(2, 3), Q(1)):
        exact = sum(
            v * q ** m.bit_count() * (1 - q) ** (6 - m.bit_count())
            for m, v in enumerate(data[2]["overcount"])
        )
        if q * q * exact != sum(a * q**e for e, a in zip(nodes, c)):
            raise ArithmeticError("geometric")
        samples.append([str(q), str(exact), str(q * q * exact)])
    return dict(
        coefficients=c,
        moments=moments,
        poles=list(map(str, poles)),
        samples=samples,
        shared_half={r: v for r, v in half.items() if v},
        independent_cubic=-moments[3] // factorial(3),
    )


def jets(times):
    cases = [c + (x.BRANCH,) for c in x.CASES]
    freq = Counter(c[:i] for c in cases for i in range(2, len(c) + 1))
    candidates = [c for c, n in freq.items() if n > 1]
    inputs = {(a,): x.regular((a,)) for a in (x.G, x.M, x.R, x.BRANCH)}
    reference = {k: x.regular(k) for k in freq}
    sizes = {k: x.slots(v) for k, v in (inputs | reference).items()}
    unit = {}
    for key, v in reference.items():
        w = Counter()
        z = x.convolve((inputs | reference)[key[:-1]], inputs[key[-1:]], w)
        if v != z:
            raise ArithmeticError("input jet")
        unit[key] = w

    def schedule(order, keep, evict=True):
        # Visit the longest already computed prefix. Evict at its last actual read.
        ready = set(inputs)
        steps = []
        for i in order:
            c = cases[i]
            k = max(j for j in range(1, len(c)) if c[:j] in ready)
            steps.extend(c[:j] for j in range(k + 1, len(c) + 1))
            ready.update(c[:j] for j in range(k + 1, len(c)) if c[:j] in keep)
        last = {c[:-1]: j for j, c in enumerate(steps)}
        prices = Counter()
        peak = sum(sizes[k] for k in inputs)
        held = set(inputs)
        release = []
        for i, c in enumerate(steps):
            if c[:-1] not in held or c in held:
                raise ArithmeticError("liveness")
            held.add(c)
            peak = max(peak, sum(sizes[k] for k in held))
            prices.update(unit[c])
            drop = [
                k
                for k in held
                if k not in inputs
                and (
                    (k not in keep and (k != c or k[-1] == x.BRANCH))
                    or (evict and last.get(k, -1) <= i)
                )
            ]
            held.difference_update(drop)
            release.append(drop)
        if evict and held != set(inputs):
            raise ArithmeticError("unused prefix")
        return (
            dict(
                **prices,
                work=sum(prices.values()),
                peak_slots=peak,
                convolutions=len(steps),
                order=order,
                keep=[k for k in freq if k in keep],
            ),
            list(zip(steps, release)),
        )

    orders = [list(range(len(cases))), sorted(range(len(cases)), key=lambda i: repr(cases[i]))]
    trials = [
        schedule(o, {c for j, c in enumerate(candidates) if m >> j & 1})
        for o in orders
        for m in range(1 << len(candidates))
    ]
    choices = {
        "direct": trials[0],
        "retain": schedule(orders[0], {c for c in freq if c[-1] != x.BRANCH}, False),
        "last_use": schedule(orders[0], set(candidates)),
    }
    for cap in (202, 256, 320):
        choices[str(cap)] = min(
            (v for v in trials if v[0]["peak_slots"] <= cap),
            key=lambda v: (v[0]["work"], v[0]["peak_slots"]),
        )
    records = {k: [] for k in choices}
    for i in range(16):
        for name in list(choices) if i % 2 else reversed(choices):
            bill, plan = choices[name]
            start = perf_counter()
            buf = inputs.copy()
            w = Counter()
            sink = {}
            for c, drop in plan:
                buf[c] = x.convolve(buf[c[:-1]], buf[c[-1:]], w)
                if c[-1] == x.BRANCH:
                    sink[c] = buf[c]
                for k in drop:
                    del buf[k]
            elapsed = perf_counter() - start
            if sink != {c: reference[c] for c in cases} or any(bill[k] != v for k, v in w.items()):
                raise ArithmeticError("jet ledger")
            if i:
                records[name].append(elapsed)
    times["jets"] = {k: median(v) for k, v in records.items()}
    return dict(trials=len(trials), plans={k: v[0] for k, v in choices.items()})


def run(times, inputs):
    start = perf_counter()
    p = partial()
    times["partial"] = perf_counter() - start
    return dict(partial=p, mixture=mixture(inputs), jets=jets(times))
