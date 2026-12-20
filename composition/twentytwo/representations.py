"""Cross-check every adjacent contrast on a real Jones edit."""

import json
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import factorial
from time import perf_counter

from .. import chiral_pilot as ch
from ..seventeen import comparisons as prefix
from .comparisons import batch, direct, intervene, j, population, rows


def walsh(a):
    out = []
    for row in a:
        v = row.copy()
        for bit in (1 << i for i in range(len(a))):
            for base in range(0, len(row), bit * 2):
                for k in range(base, base + bit):
                    x, y = v[k], v[k + bit]
                    v[k], v[k + bit] = x + y, y - x
        # The unnormalized Walsh transform used 2t-1. Expand every product
        # of the t's by summing all subcharacters and dividing by 2^degree.
        w = j.e.zeta(v)
        assert all(y % (1 << k.bit_count()) == 0 for k, y in enumerate(w))
        out.append([y >> k.bit_count() for k, y in enumerate(w)])
    return out


def pascal(a):
    # Coefficients in ordinary powers, discarding repeated slot monomials.
    n = len(a)
    powers = [0] * (1 << n)
    powers[0] = 1
    for d in range(1, len(powers)):
        powers[d] = sum(powers[d ^ (1 << i)] for i in j.indices(d))
        assert powers[d] == factorial(d.bit_count())
    out = [[0] * (1 << n) for _ in range(n)]
    for i, row in enumerate(a):
        for t, x in enumerate(row):
            if x:
                d = t
                while True:
                    out[i][d] += powers[d] * x
                    if not d:
                        break
                    d = (d - 1) & t
        out[i] = [x // powers[d] for d, x in enumerate(out[i])]
    return out


def poles(n, records):
    # Store the actual first bracket per support. Tensoring with each
    # further label on the right multiplies its N coefficient by t_k.
    data = {}
    for i, k in combinations(range(n), 2):
        v = Counter()
        for f, u, c in records:
            a = ch.bracket(ch.matrix(f, u, i), ch.matrix(f, u, k))
            assert a[0] == a[2] == 0
            if a[1]:
                v[f | u] += a[1] * c
        for x in (0, 1):
            assert ch.bracket((0, 1, 0), (1 - x, 0, 1)) == (0, x, 0)
        # Only D with i,k consecutive in D are requested.
        h = (1 << i) | (1 << k)
        optional = ((1 << n) - 1) ^ ((2 << k) - (1 << i))
        z = Counter()
        for t, x in v.items():
            m = optional & t
            s = m
            while True:
                z[h | s] += x
                if not s:
                    break
                s = (s - 1) & m
        data[i, k] = z
    out = []
    for d in range(1, 1 << n):
        ids = list(j.indices(d))
        out.extend(data[i, k][d] for i, k in zip(ids, ids[1:]))
    return out


def incompatible():
    r = json.loads((ch.ARCHIVE / "campaign18/schedules.json").read_text())
    masks = r["reference"]["masks"]
    opts = []
    currents = []
    for weights in [*r["multiplicities"], list(map(sum, zip(*r["multiplicities"])))]:
        hist = [0] * 16384
        for f, w in zip(masks, weights):
            hist[f] += w
        survive = j.e.zeta(hist)[::-1]
        answer = j.exact(14, [survive] * 14)
        opts.append(answer)
        currents.append(j.e.zeta(hist[::-1])[::-1])
    diffs = [(k, x - y) for k, (x, y) in enumerate(zip(*currents[:2])) if x != y]
    assert opts[2][0] > opts[0][0] + opts[1][0]
    return dict(
        optima=opts,
        excess=opts[2][0] - opts[0][0] - opts[1][0],
        moments=diffs,
        trade=ch.trade(batch(population(22022, 0)[0])[1]),
    )


def run(times, inputs):
    q, v = population(22182, 16)
    data = batch(q + v)
    results = {}
    for mode in [2, 3]:
        times[mode] = {}

        def sample(k, fn):
            start = perf_counter()
            x = fn()
            times[mode][k] = perf_counter() - start
            return x

        t = intervene(data, mode, 2)
        before = intervene(data, mode, 0)
        groups, r = rows(t)

        def stack(x, sign):
            gs, rs = rows(x)
            for f, z in rs:
                for u, ids in gs:
                    yield f, u, sign * sum(z[k] for k in ids)

        old = ch.coefficients(14, stack(before, 1))
        delta = Counter()
        for f, u, c in [*stack(before, -1), *stack(t, 1)]:
            delta[f, u] += c
        records = [(f, u, c) for (f, u), c in delta.items() if c]
        a = ch.coefficients(14, records)
        actual = ch.coefficients(14, stack(t, 1))
        assert all(x + y == z for l, m, n in zip(old, a, actual) for x, y, z in zip(l, m, n))
        u = sample("intersections", lambda: ch.upper(a))
        assert sample("walsh", lambda: walsh(a)) == u
        assert sample("pascal", lambda: pascal(a)) == u
        diffs = list(ch.differences(u))
        assert sample("poles", lambda: poles(14, records)) == diffs
        lifted = sample("invert", lambda: ch.reconstruct(14, diffs, True))
        assert list(ch.differences(lifted)) == list(ch.differences(a))
        recovered = [[x + y for x, y in zip(l, m)] for l, m in zip(old, lifted)]
        anchor = direct(t, list(reversed(range(14))))
        assert anchor == ch.reference_cost(actual)
        answer = sample("solve", lambda: ch.solve(recovered, anchor - ch.reference_cost(old)))
        prices = sample("prefix", lambda: prefix.prices_from_groups(t))
        check = sample("cold", lambda: j.exact(14, prices))
        assert (answer["cost"], tuple(answer["order"]), answer["ties"]) == check
        assert direct(t, answer["order"]) == answer["cost"]
        # Match all legal transitions modulo the potential from changing the anchor.
        a0 = prefix.encode(prices)
        b0 = prefix.encode([j.e.zeta(row)[::-1] for row in recovered])
        assert a0[1] == b0[1] and a0[0] - b0[0] == anchor - ch.reference_cost(old)
        results[mode] = dict(
            decision=answer,
            anchor=anchor,
            records=len(records),
            negative=sum(c < 0 for f, u, c in records),
            digest=sha256(str(diffs).encode()).hexdigest(),
            nonzero=sum(map(bool, diffs)),
            centred=sum(map(bool, ch.differences(a))),
            counts=len(diffs),
        )
    return dict(edited=results, collision=incompatible())
