"""Physical three-mark gates and strict price regions."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations, product

import z3 as z

from ..fiftyfour._marks import eliminate
from ._thirdmark import engine


def features(request, trace):
    words, z, _, slots, _ = trace
    wrong = [
        sum(j != 9 and i != j for i, j in zip(a, b, strict=True))
        for a, b in zip(request, words, strict=True)
    ]
    pads = [p.count(9) for p in words]
    used = set()
    for j, d, mask in slots:
        flag = sum(1 << i for i in range(3) if (mask >> i) & 1 and request[i][d] != j)
        if flag.bit_count() > 1:
            used.add(flag)
    return (z, *wrong, sum(wrong), *pads), tuple(sorted(used))


def signature(request, traces):
    V = [features(request, t) for t in traces]
    # Remove the constant mismatch vector, retaining old costs.
    v = V[0][0]
    return tuple(
        ((z[0], *(j - i for i, j in zip(v[1:], z[1:], strict=True))), f) for z, f in V
    )


def allowed(V):
    return all(any(m in f and 7 not in f for _, f in V) for m in (3, 5, 6))


def cone(V, equal):
    # No pads in the original-input cases. Use strict cones after shrinking
    # h at fixed gross to turn possible equalities at the triple into slack.
    assert not any(any(v[5:]) for v, f in V)
    dims = 1 if equal else 4

    def line(v):
        return (v[0], v[4]) if equal else v[:5]

    def row(u, v, h):
        w = [x - y for x, y in zip(u, v, strict=True)]
        w[-1] += h
        return (*w, 0)

    all_ = [line(v) for v, _ in V]
    pairs = [[line(v) for v, f in V if m in f and 7 not in f] for m in (3, 5, 6)]
    bad = [line(v) for v, f in V if 7 in f]
    if not all(pairs):
        return None
    tariff = (
        [(0, -1, 1)]
        if equal
        else [(0, -1, 0, 0, -1, 1), (0, 0, -1, 0, -1, 1), (0, 0, 0, -1, -1, 1)]
    )
    best = None
    for A, B, C in product(*pairs):
        if not bad:
            refs = [A]
        else:
            refs = all_
        for v in refs:
            H = (
                tariff
                + [row(x, y, 1) for x in all_ for y in (A, B, C)]
                + [row(z, v, -2) for z in bad]
            )
            # Each selected witness minus h is cheaper than every base.
            L, _ = eliminate(H, True, dims)
            if L is None:
                continue
            cut = max([Q(0)] + [Q(-u[0], u[-1]) for u in L])
            if best is None or cut < best:
                best = cut
    return best


def menu(w):
    # All request words, grouped by the first root, whether the 8 at
    # depth two mismatches, and the final symbol where the old mark splits.
    H = defaultdict(Counter)
    for r in permutations(range(9), len(w)):
        d = sum(i != j for i, j in zip(r, w, strict=True))
        key = (r[0] if r[0] in (1, 2, 6) else 0, r[1] if r[1] in (1, 2, 5, 6, 8) else 0)
        H[key][d] += 1
    return H


def old_classes(traces):
    request = ((0, 8, 7), (0, 8), (0, 8))
    groups = {}
    for (a, A), (b, B), (c, C) in product(*(menu(w).items() for w in request)):
        if a[0] == b[0] or c[0] in (a[0], b[0]):
            continue
        r = (a + (7,), b, c)
        V = signature(r, traces)
        if not allowed(V):
            continue
        counts = groups.setdefault(V, Counter())
        for (i, p), (j, q), (k, u) in product(A.items(), B.items(), C.items()):
            counts[i + j + k] += p * q * u
    return groups


def onset(V, ray=False):
    a, b, c, h, p, q, r, T, y = z.Reals("a b c h p q r T y")
    fees = [a, b, c, h, p, q, r]
    costs = [
        v[0] + sum(k * x for k, x in zip(v[1:], fees, strict=True) if k) for v, _ in V
    ]
    H = [x >= 0 for x in fees] + [x + h <= T for x in (a, b, c)]
    if ray:
        H += [a == 0, b == 0, c == 0]
    H += [y <= x for x in costs] + [z.Or([y == x for x in costs])]
    H += [
        z.Or(
            [
                w - h < y
                for w, (_, f) in zip(costs, V, strict=True)
                if m in f and 7 not in f
            ]
        )
        for m in (3, 5, 6)
    ]
    H += [w - 2 * h >= y for w, (_, f) in zip(costs, V, strict=True) if 7 in f]
    U = z.Optimize()
    U.add(H)
    target = U.minimize(T)
    if U.check() == z.unsat:
        return None
    infinite, cut, _epsilon = target.lower_values()
    assert str(infinite) == "0"
    S = z.Solver()
    S.add(H)
    assert S.check(T < cut) == z.unsat
    assert S.check(T < cut + z.RealVal("1/1000")) == z.sat
    return Q(str(cut))


def controls(traces, start):
    rows = Counter()
    for r in product(
        *[
            [
                u
                for u in permutations(range(9), len(w))
                if sum(x != y for x, y in zip(u, w, strict=True)) <= 2
            ]
            for w in start
        ]
    ):
        d = sum(
            i != j
            for u, w in zip(r, start, strict=True)
            for i, j in zip(u, w, strict=True)
        )
        if d > 2:
            continue
        V = signature(r, traces)
        if allowed(V):
            rows[d, str(onset(V))] += 1
    return sorted(rows.items())


def score(request, traces, use, h, pad):
    values = []
    for t in traces:
        v, f = features(request, t)
        cost = v[0] + sum(i * j for i, j in zip(v[1:], (*use, h, *pad), strict=True))
        values.append(
            [
                cost,
                *[cost - h * int(m in f or 7 in f) for m in (3, 5, 6)],
                cost - 2 * h * int(7 in f),
            ]
        )
    winners = [
        [min(row), [i for i, j in enumerate(row) if j == min(row)]]
        for row in zip(*values, strict=True)
    ]
    return [request, use, h, pad, values, winners]


def run(times, inputs):
    S, get = engine()
    initial = [
        ((0, 7), (0, 8), (0, 8)),
        ((8, 7), (8,), (8,)),
        ((0, 8, 7), (0, 8), (0, 8)),
    ]
    shape = []
    old = []
    repeats = []
    for start in initial:
        k, l = map(len, start[:2])
        for x in S:
            menu_ = get(x, k, l)
            if not menu_:
                continue
            shape.append([x, k, l, len(menu_)])
            if x in (128, 257):
                repeats.append([x, k, l, controls(menu_, start)])
                continue
            assert k == 3 and l == 2
            assert all(
                p == (r, 8, 7)
                and b == (r, 8)
                and q == (r, s)
                and F == [[r, 0, 7], [8, 1, 3], [7, 2, 1], [s, 1, 4]]
                for (p, b, q), z, c, F, _ in menu_
                for r, s in (q,)
            )
            groups = old_classes(menu_)
            hist = Counter()
            for V, c in groups.items():
                cut = cone(V, False)
                assert cut == onset(V)
                ray = onset(V, True)
                for d, n in c.items():
                    hist[d, str(cut), str(ray)] += n
            old.append(
                [
                    x,
                    [[p, z, c] for p, z, c, *_ in menu_],
                    len(groups),
                    sorted(hist.items()),
                ]
            )
    samples = []
    for x, w in [(70, ((1, 8, 7), (2, 8), (6, 8))), (66, ((1, 0, 7), (6, 0), (0, 1)))]:
        traces = get(x, 3, 2)
        samples.append(
            [x, [score(w, traces, [0] * 3, h, [0] * 3) for h in (11, 12, 47, 48)]]
        )
    assert len(shape) == 9
    return {"possible": shape, "distinct": old, "repeat": repeats, "tests": samples}
