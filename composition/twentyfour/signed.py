"""Signed dyadic planes for the actual four-leg assisted CZ degeneration."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product

from .square import poly, replay, source, table


def planes(a, h, shift):
    z = defaultdict(list)
    for i, row in enumerate(a):
        for j, entry in enumerate(row):
            u, v = poly(entry)
            for x, t in ((u, 0), (v, -h)):
                for p in range(abs(x).bit_length()):
                    if abs(x) >> p & 1:
                        z[t + p + shift - 1].append((i, j, 1 if x > 0 else -1))
    for k, v in z.items():
        assert len({(i, j) for i, j, s in v}) == len(v)
    return dict(sorted(z.items()))


def tensor(x, y):
    return {i * 144 + j: a * b for i, a in x.items() for j, b in y.items() if a and b}


def contract(c, inputs, total, cost, cap=6):
    # Scalar issue order. One coefficient stays live alongside the partial sum.
    slots = {"acc": total, "term": c}
    for i, x in enumerate(inputs):
        assert len(slots) < cap and abs(x) == 1
        slots[i] = x
        cost["loads"] += 1
    cost["peak"] = max(len(slots), cost["peak"])
    for i in range(4):
        slots["term"] *= slots.pop(i)
        cost["signs"] += 1
    slots["acc"] += slots.pop("term")
    cost["adds"] += 1
    assert list(slots) == ["acc"]
    return slots.pop("acc")


def bill(h):
    mats = [planes(a, h, h if i == 0 else 0) for i, a in enumerate(table())]
    seeds = []
    cost = Counter()
    zero = 0
    for ds in product(*(a.keys() for a in mats)):
        v = Counter()
        for indices, c in source():
            xs = [
                [(i, t) for i, j, t in a[d] if j == leg_index]
                for a, d, leg_index in zip(mats, ds, indices)
            ]
            for (i, p), (j, q), (k, r), (leg_index, s) in product(*xs):
                idx = 48 * i + 16 * j + 4 * k + leg_index
                v[idx] = contract(c, [p, q, r, s], v[idx], cost)
        y = {i: u for i, u in v.items() if u}
        seeds.append([ds, y])
        zero += not y
    # Compare every output to the independently multiplied polynomial.
    target = {}
    main = Counter()
    for r, level in enumerate(replay(-1)):
        for (i, j, k, leg_index), x in level:
            idx = 48 * i + 16 * j + 4 * k + leg_index
            main[idx] += Q(x, 16) * Q(2) ** ((1 - r) * h)
            if r == 1:
                target[idx] = 1
    assert target == {48 * i + 16 * i + 5 * j: 1 for i in range(3) for j in range(4)}
    actual = Counter()
    for ds, v in seeds:
        for i, x in v.items():
            actual[i] += x * Q(2) ** sum(ds)
    assert actual == main
    return mats, seeds, zero, main, target, cost


def norm(v):
    return max(map(abs, v.values()), default=0)


def execute(n, c):
    e = n * c
    h = e + 8
    mats, seeds, zeros, main, target, cost = bill(h)
    assert n in (1, 2)
    if n == 2:
        main = tensor(main, main)
        target = tensor(target, target)
    main = Counter(main)
    peak = cost["peak"]
    # Label 1 selects the zero input word on every site and emits a spike.
    # Label 0 is the product of n copies of the displayed four matrices.
    main[0] += 2**e
    high = {0: -(2**e)}
    low = {
        i: target.get(i, 0) - main[i] - high.get(i, 0)
        for i in target.keys() | main.keys()
    }
    assert norm(low) <= Q(1, 2**e)
    active = [j for j, (_, v) in enumerate(seeds) if v]
    signs = []
    for ids in product(active, repeat=n):
        d, v = seeds[ids[0]]
        if n > 1:
            t, w = seeds[ids[1]]
            v = tensor(v, w)
            d = d + t
        signs.append([sum(d), v])
    signs.append([e, {0: 1}])
    H = n * (h + 2)
    assert len(signs) <= 2 * (2 * H + 1) ** 4
    records = []
    for theta in [Q(5, 3), Q(1, 2**e)]:
        k = int((theta - int(theta)) * 2**e)
        levels = [j - e for j in range(e) if k >> j & 1]
        paid = Counter()
        owners = Counter()
        integer = Counter()
        signed = Counter()
        dropped = Counter()
        staging = defaultdict(list)
        for d in levels:
            for t, v in signs:
                exponent = t + d
                paid["terms"] += 1
                paid["high" if exponent >= 0 else "discount"] += 1
                for i, x in v.items():
                    staging[i].append((exponent, x))
                    owners[i, exponent] += x
                    paid["emits"] += 1
        # Replay the unmerged stream in output/exponent order. On each
        # run keep one input, one partial sum, and one accumulator per channel.
        # The sort and immutable output addresses are off-line compilation.
        for i, window in staging.items():
            total = Q(0)
            z = 0
            keys = sorted(window)
            for h0, (power, term) in enumerate(keys):
                z += term
                paid["accumulate"] += 1
                if h0 + 1 == len(keys) or keys[h0 + 1][0] != power:
                    assert owners[i, power] == z
                    total += z * Q(2) ** power
                    z = 0
            assert total == Q(k, 2**e) * main[i]
        # A local coefficient accumulator consumes each emitted term once.
        # Negative exponents use repeated halves. Nonnegative terms are integral.
        for (i, p), x in sorted(owners.items()):
            if not x:
                continue
            paid["merged"] += 1
            paid["shifts"] += abs(p)
            dst = integer if p >= 0 else signed
            dst[i] += x * Q(2) ** p
            if p + e < -h - 2:
                dropped[i] += x * Q(2) ** (p + e)
        assert all(x.denominator == 1 for x in integer.values())
        assert paid["terms"] <= 2 * e * (2 * H + 1) ** 4
        err = Counter()
        reverse = Counter()
        for i in range(144**n):
            v = target.get(i, 0)
            z = int(theta) * v + Q(k, 2**e) * high.get(i, 0) + integer[i]
            assert z.denominator == 1
            err[i] = theta * v - z - signed[i]
            assert (
                err[i]
                == Q(k, 2**e) * low.get(i, 0) + (theta - int(theta) - Q(k, 2**e)) * v
            )
            if k == 1:
                reverse[i] = v - 2**e * z - (signed[i] * 2**e - dropped[i])
                assert reverse[i] == low.get(i, 0) + dropped[i]
        assert norm(err) <= Q(2, 2**e) and norm(reverse) <= Q(1, 2**e)
        records.append(
            dict(
                theta=str(theta),
                levels=levels,
                bill=paid,
                error=str(norm(err)),
                reverse=str(norm(reverse)),
                dropped=str(norm(dropped)) if k == 1 else None,
            )
        )
    return dict(
        n=n,
        c=c,
        h=h,
        height_bound=H,
        labels=2,
        planes=mats,
        seeds=seeds,
        zero=zeros,
        peak=peak,
        local_block=cost,
        block_count=n,
        signs=len(signs),
        nonzero=active,
        records=records,
        high=high,
        low=[[i, str(x)] for i, x in sorted(low.items()) if x],
        norm=str(norm(low)),
    )


def run(times, inputs):
    # For T=1/2 reject the transfer of a nonnegative plane exponent to Z.
    scalar = []
    for n in (3, 6, 9, 12):
        amplitude = Q(1, 2**n)
        assert 2**n * amplitude == 1 and amplitude.denominator != 1
        scalar.append([n, str(amplitude), str(Q(1, 2) - n // 3 * amplitude)])
    return dict(
        cases=[execute(n, c) for n, c in [(1, 4), (1, 8), (2, 4)]], scalar=scalar
    )
