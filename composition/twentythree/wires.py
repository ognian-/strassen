"""An essential four-position star and mixed-nullity tests in five directions."""

from collections import Counter
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentytwo import wires as old

x = old.x


def directed(seeds):
    types = [(c, c) for c in range(2, 27)] + [(c, 26) for c in range(29, 37)]
    assert all((*v, 0) in seeds for v in types)
    masks = [sum(1 << j for j in ideal) for ideal, k in x.ideals(4) if k]
    with TemporaryDirectory(prefix="xxiii-math-") as tmp:
        exe = old.build(tmp, "wires", Path(__file__).parent)
        data = (
            f"{len(types)} 15 {len(masks)}\n"
            + "".join(f"{c} {d}\n" for c, d in types)
            + " ".join(map(str, masks))
            + "\n"
        )
        rows = check_output([exe], input=data, text=True).splitlines()
    records = []
    winner = []
    for row in rows:
        rec = list(map(int, row.split()))
        n, count, leaves, passing, hits, *idx = rec
        assert count == comb(len(types) + n - 5, n - 4)
        records.append(rec)
        if hits:
            bg = tuple((*types[i], 0) for i in idx[4:])
            free = tuple((18, 17, v) for v in idx[:4])
            v = x.certify(bg, free, seeds)
            assert all(p <= 2 for shape, k, p, *_ in v["ideals"] if k)
            assert v["flow"]["price"] > 2
            winner.append(v)
    return dict(types=types, masks=masks, records=records, winner=winner)


def factors(v, i):
    res = []
    for bits in product((False, True), repeat=4):
        q = [1, -v[i][0]]
        for (d, u), coloop in zip(v[:i] + v[i + 1 :], bits):
            q = x.w.multiply(q, [0, 1, 0] if coloop else [1, u, d])
        res.append(q)
    return res


def certificate(v, maximum):
    low = factors(v, 0)[1:]
    high = factors(v, 4)[:-1]
    assert all(min(q[:4]) >= 0 and max(q[5:]) <= 0 for q in low + high), v
    s = 64
    left = [
        (C, D * s, E * s**2, F * s**3, G * s**4, H * s**5, next_term * s**6, J * s**7)
        for _, _, C, D, E, F, G, H, next_term, J in low
    ]
    right = [
        (A, B * s, C * s**2, D * s**3, E * s**4, F * s**5)
        for A, B, C, D, E, F, *_ in high
    ]
    mass = []
    for j in range(15):
        p = 1
        for i in range(4):
            if j >> (3 - i) & 1:
                p *= maximum[v[i]]
        mass.append(p)

    def positive(t, x, y, z):
        for C, D, E, F, G, H, next_term, J in left:
            q = (C * y + D) * x + E
            if ((((q * t + F) * t + G) * t + H) * t + next_term) * t + J < 0:
                return False
        return True

    def negative(t, x, y, z):
        u = 0
        for i, (A, B, C, D, E, F) in enumerate(right):
            # [z^4] is the central coefficient, x, y, z are consecutive
            # ratios towards higher degrees, and the last ratio <= z.
            q = ((((A * z + B) * z + C) * y + D) * x + E) * t + F
            if i == 0 or q > 0:
                u += mass[i] * q
            if u > 0:
                return False
        return True

    assert positive(s * 64, 0, 0, 0)
    steps = [0, 0]

    def recur(t, x, y, z, h):
        if t and positive(t, x, y, z):
            steps[0] += 1
            return
        if negative(t + h, x + h, y + h, z + h):
            steps[1] += 1
            return
        if h == 1:
            return [t, x, y, z]
        d = h // 2
        for a, b, c, e in product((0, d), repeat=4):
            if t + a >= x + b >= y + c >= z + e:
                fail = recur(t + a, x + b, y + c, z + e, d)
                if fail:
                    return fail

    fail = recur(0, 0, 0, 0, 64 * s)
    return [*steps, fail]


def signs(seeds):
    maximum = Counter()
    for c, r, k in seeds:
        if k:
            maximum[c - r, r - 1] = max(k, maximum[c - r, r - 1])
    table = []
    for v in combinations_with_replacement(sorted(maximum), 5):
        if v[0][0] == v[-1][0]:
            continue
        table.append([v, *certificate(v, maximum)])
    return table


def run(times, inputs):
    seeds = x.menu()
    t = perf_counter()
    mixed = signs(seeds)
    times["inequalities"] = perf_counter() - t
    assert len(mixed) == 4282 and not any(r[-1] for r in mixed)
    t = perf_counter()
    search = directed(seeds)
    times["star"] = perf_counter() - t
    bg = tuple((c, min(c, 26), 0) for c in (7, 9, 10, 11, 11, 24, 29, 36, 36, 36, 36))
    ctrl = x.certify(bg, ((18, 17, 1), (18, 17, 1), (18, 17, 7)), seeds)
    assert ctrl["flow"]["price"] == 3 and ctrl["flow"]["box"] == 2
    return dict(search=search, mixed=mixed, control=ctrl)
