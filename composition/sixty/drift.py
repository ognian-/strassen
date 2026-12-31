"""LX. Sharp optional calibration tariff on the four-reply chain."""

import argparse
import itertools
import json
from fractions import Fraction as Q
from functools import cache
from pathlib import Path

P, H = Q(1, 5), Q(1, 2)
KNOTS = (Q(0), P, Q(1, 4), Q(1, 3), H, Q(1))
V = (5, 4, 3, 2, 1)
U = (1,) * 5
A = (1, -1, 0, 0, 0)
B = (0, 0, 1, -2, 1)
RENEW = Q(81, 100)


def transition(s):
    return tuple(
        tuple(4 + s * (A[i] * B[j] + B[i] * A[j]) for i in range(5)) for j in range(5)
    )


PLUS, MINUS = transition(1), transition(-1)


def reply(w, t, x, d=1):
    """Both observations with next-state mass, scaled by 20d."""
    hit = [wi * min(d, v * x) for wi, v in zip(w, V, strict=True)]
    return tuple(
        tuple(sum(u * k for u, k in zip(r, col, strict=True)) for col in t)
        for r in ([wi * d - yi for wi, yi in zip(w, hit, strict=True)], hit)
    )


def success(s, case, e=0, first=H):
    """Independent forward path probabilities of the proposed trees."""
    t = transition(s)
    root = tuple(Q(1, 5) for _ in range(5))

    def paths(w, x):
        return [tuple(k / 20 for k in row) for row in reply(w, t, x)]

    def good(w, rule, x, y):
        return sum(
            sum(v)
            for i, z in enumerate(paths(w, x))
            for j, v in enumerate(paths(z, y))
            if rule(i, j) == (s == 1)
        )

    a, b = paths(root, first)
    c, d = paths(a, P)
    f, g = paths(b, H)
    val = sum(c) * (s == -1) + good(d, max, P, H) + sum(paths(f, P)[int(s == 1)])
    if case == "B":
        tail = good(g, lambda i, j: i != j, P, H)
    elif case == "C":
        tail = good(g, max, H, P)
    else:
        tail = sum(g) * good(root, max, P * (1 + e), H * (1 + e))
    return val + tail


def tree(case, xp=0, xm=0):
    return success(1, case, xp), success(-1, case, xm)


def prior(a, b):
    return (b[1] - a[1]) / (a[0] - b[0] + b[1] - a[1])


def mix(a, b):
    return (b[1] - b[0]) / (a[0] - a[1] + b[1] - b[0])


def ev(p, r):
    return p * r[0] + (1 - p) * r[1]


def upper(rows):
    """Only vertices exposed by a nonnegative weighting can contribute."""
    hull = []
    z = -1
    for a, b in sorted(set(rows), reverse=True):
        if b > z:
            while len(hull) > 1:
                (i, j), (k, l) = hull[-2:]
                if (k - i) * (b - l) > (l - j) * (a - k):
                    break
                hull.pop()
            hull.append((a, b))
            z = b
    yield from hull


def two(w, z, d, actions):
    """Two commands, second allowed to read the first bit."""

    def last(l, r):
        a, b = sum(l) * 20 * d, sum(r) * 20 * d
        yield a, 0
        yield 0, b
        for u, v in actions:
            x = 20 * sum(wi * min(d, j * u) for wi, j in zip(l, V, strict=True))
            y = 20 * sum(wi * min(d, j * v) for wi, j in zip(r, V, strict=True))
            yield x, b - y
            yield a - x, y

    def choices():
        for u, v in actions:
            a = reply(w, PLUS, u, d)
            b = reply(z, MINUS, v, d)
            f, g = [list(upper(last(i, j))) for i, j in zip(a, b, strict=True)]
            for x, y in f:
                for p, q in g:
                    yield x + p, y + q

    return tuple(upper(choices()))


IDEAL = tuple((int(60 * x), int(60 * x)) for x in KNOTS)


@cache
def regular(w, z):
    return two(w, z, 60, IDEAL)


@cache
def renewed(delta):
    """One legal adversary after restart. Knots from both signs."""
    a, b = 1 - delta, 1 + delta
    seeds = sorted({Q(0), Q(1)} | {x / r for r in (a, b) for x in KNOTS if x <= r})
    d = 60 * a.numerator * b.numerator * delta.denominator
    pairs = tuple((int(x * a * d), int(x * b * d)) for x in seeds)
    assert all(
        x * a * d == u and x * b * d == v
        for x, (u, v) in zip(seeds, pairs, strict=True)
    )
    return seeds, tuple(
        (Q(x, 5 * (20 * d) ** 2), Q(y, 5 * (20 * d) ** 2))
        for x, y in two(U, U, d, pairs)
    )


@cache
def children(w, z):
    return tuple(
        tuple(zip(reply(w, PLUS, r, 60), reply(z, MINUS, r, 60), strict=True))
        for r, _ in IDEAL
    )


def dual(p, delta, fee=0, charge_prior=None, mode="both"):
    """Max paid score against one admissible setting law over all trees."""
    r = p if charge_prior is None else charge_prior
    free = renewed(delta)[1]
    paid = renewed(Q(0))[1]
    scale = 5 * (20 * 60) ** 2

    @cache
    def vertex(w, z, hit):
        x, y = sum(w), sum(z)
        nas = max(ev(p, v) for v in regular(w, z)) / ((20 * 60) ** 2)

        def new(front):
            return max(ev(p, (x * a, y * b)) for a, b in front)

        if isinstance(mode, tuple):
            if not hit or not x:
                return max(nas, new(paid))
            if x == y:
                return max(nas, new(paid) - fee * x)
            assert 541 * x == 539 * y
            return max(nas, new(mode))
        if mode == "none":
            return nas
        if mode == "forced":
            return new(free)
        if mode == "all":
            return max(nas, new(free), new(paid))
        if mode == "raw":
            return max(nas, new(free))
        return max(nas, new(free if hit else paid), new(paid) - fee * ev(r, (x, y)))

    def step(w, z, n, hit=True):
        if n == 2:
            return vertex(w, z, hit)
        return max(
            sum(step(i, j, n + 1, hit and k == 1) for k, (i, j) in enumerate(row))
            for row in children(w, z)
        )

    return step(U, U, 0) / scale


def summary(ppm):
    delta = Q(ppm, 10**6)
    a, b, c = (tree(s) for s in "ABC")
    p0, p1 = prior(a, b), prior(c, b)
    v0, v1 = ev(p0, b), ev(p1, b)
    e = 2 * delta / (1 - delta)
    raw = tree("A", Q(0), e)
    loss = (a[1] - raw[1]) / RENEW
    assert raw[0] == a[0] and loss == Q(85, 1000) * e - Q(44, 1000) * e * e
    old = tree("A", -delta, delta)
    old_mix = mix(a, b)
    fixed_margin = (
        min(old_mix * x + (1 - old_mix) * y for x, y in zip(old, b, strict=True)) - v1
    )
    p2 = min(p1, prior(raw, b))
    end = ev(p2, b)
    price = (ev(p2, a) - end) / RENEW
    target = c if p2 == p1 else raw
    seed = mix(target, b)
    assert seed * target[0] + (1 - seed) * b[0] == end
    p_mid = (p0 + p2) / 2
    checks = [
        dual(p0, delta),
        dual(p_mid, delta, price / 2, p0),
        dual(p2, delta, price),
    ]
    assert checks == [v0, (v0 + end) / 2, end], (ppm, checks, [v0, (v0 + end) / 2, end])
    return {
        "ppm": ppm,
        "commands": renewed(delta)[0],
        "old": old,
        "original_margin": fixed_margin,
        "biased": raw,
        "conditional_minus_loss": loss,
        "critical_fee": price,
        "upper_checks": checks,
        "uncalibrated": end,
        "unpaid_policy": ("C" if target == c else "biased"),
        "unpaid_prior": p2,
        "mix": seed,
        "expected_bits": 2 * RENEW
        if seed.denominator & (seed.denominator - 1)
        else "dyadic",
        "advantage": end - v1,
    }


def coefficients():
    """Positive weighted columns of the common-denominator degree-six polynomial."""
    from math import comb

    scale = 10**4
    den = 180 * scale**3
    # Substitute delta=t/scale. The control directions use 1 +/- delta.
    choices = [(x, s) for s in (-1, 1) for x in KNOTS if s == 1 or x < 1] + [(Q(1), 0)]

    def cell(x, s, t):
        row = []
        for i in range(4):
            # recover normalized Bernstein vector from its values at 0,1/3,2/3,1
            r = Q(i, 3 * scale)
            d = den * (1 - r * r)
            row.append([min(d, d * v * x * (1 + t * r) / (1 + s * r)) for v in V])

        def bez(vals):
            a, b, c, d = vals
            # 27f(1/3) = 8a+12b'+6c'+d
            # 27f(2/3) = a+6b'+12c'+8d
            u, v = 27 * b - 8 * a - d, 27 * c - a - 8 * d
            return a, (2 * u - v) / 18, (2 * v - u) / 18, d

        return tuple(
            tuple(bez(col)[i] for col in zip(*row, strict=True)) for i in range(4)
        )

    mass = [den, den, den - 60 * scale, den - 180 * scale]
    assert den * (1 - Q(1, 3 * scale**2)) == mass[2]
    series = {}
    for s, t in [(1, PLUS), (-1, MINUS)]:

        def make(x, r, sign=s, trans=t):
            m = cell(x, r, -sign)
            assert all(y.denominator == 1 for row in m for y in row)
            return tuple(
                reply_data(tuple(int(y) for y in row), d, trans)
                for row, d in zip(m, mass, strict=True)
            )

        series[s] = [make(x, r) for x, r in choices]
    result = []
    repaired = choices.index((P, -1)), choices.index((H, -1))
    for k in range(7):
        pairs = [
            (i, k - i, comb(3, i) * comb(3, k - i)) for i in range(4) if 0 <= k - i <= 3
        ]
        normal = 100 * sum(c * mass[i] * mass[j] for i, j, c in pairs)

        def events(sign, r, hit, h, pairs=pairs):
            vec = series[sign]
            first = vec[r]
            last = vec[h]

            def prob(i, j):
                return sum(
                    a * b for a, b in zip(first[i][1][hit], last[j][0], strict=True)
                )

            x = sum(c * prob(i, j) for i, j, c in pairs)
            n = sum(c * sum(first[i][1][hit]) * mass[j] for i, j, c in pairs)
            return n - x, x

        def nodes(r, hit):
            for h in range(len(choices)):
                x, y = events(1, r, hit, h)
                a, b = events(-1, r, hit, h)
                yield x + y, 0
                yield 0, a + b
                yield x, b
                yield y, a

        def hull():
            for r in range(len(choices)):
                m, h = [list(upper(nodes(r, bit))) for bit in (0, 1)]
                for a, b in m:
                    for x, y in h:
                        yield a + x, b + y

        ro, ho = repaired
        plus = normal - events(1, ro, 0, ho)[0]
        minus = events(-1, ro, 0, ho)[0]
        approx = Q(plus, normal), Q(minus, normal)
        extremes = tuple((Q(x, normal), Q(y, normal)) for x, y in upper(hull()))
        result.append((normal, approx, extremes))
    return result


def reply_data(row, d, t):
    return row, tuple(
        tuple(sum(u * k for u, k in zip(r, col, strict=True)) for col in t)
        for r in (tuple(d - y for y in row), row)
    )


def certificate():
    a, b, c = (tree(s) for s in "ABC")
    p0, p1 = prior(a, b), prior(c, b)
    tab = coefficients()
    alt = tuple(upper(pt for _, _, ext in tab for pt in ext))
    checks = []
    for p in (p0, p1):
        for _, pt, ext in tab:
            assert pt[0] == Q(961, 1000)
            assert ev(p, pt) == max(ev(p, q) for q in ext)
        price = (ev(p, a) - ev(p, b)) / RENEW
        v = dual(p, Q(0), price, mode=alt)
        assert v == ev(p, b), (v, ev(p, b), float(v - ev(p, b)))
        checks.append((p, price, v))
    return {"tab": tab, "exposed": alt, "checks": checks}


def controls():
    """Recover the fixed and compulsory-renewal faces independently."""
    from itertools import product

    priors = Q(778181, 1555120), Q(194219, 388798)

    def fixed():
        p = priors[0]
        a = p.numerator
        b = p.denominator - a
        d = 5 * 1200**4

        def payoff(w, z):
            i, j = sum(w), sum(z)
            if a * i > b * j:
                return i, 0, i, 0
            if a * i == b * j:
                return i, 0, 0, j
            return 0, j, 0, j

        @cache
        def leaves(w, z, t):
            if not t:
                return payoff(w, z)
            r = children(w, z)[t[0]]
            y, h = [leaves(v, u, t[1:]) for v, u in r]
            return tuple(i + j for i, j in zip(y, h, strict=True))

        for seq in product(range(len(KNOTS)), repeat=4):
            i, j, u, v = leaves(U, U, seq)
            yield Q(i, d), Q(j, d)
            yield Q(u, d), Q(v, d)
        leaves.cache_clear()
        children.cache_clear()

    def planned():
        @cache
        def next_pair(w, z, n):
            if n == 2:
                return tuple((a * sum(w), b * sum(z)) for a, b in renewed(Q(0))[1])
            rows = []
            for ls in children(w, z):
                f, g = [next_pair(i, j, n + 1) for i, j in ls]
                rows.extend((x + a, y + b) for x, y in f for a, b in g)
            return tuple(upper(rows))

        return [(x / (5 * 1200**2), y / (5 * 1200**2)) for x, y in next_pair(U, U, 0)]

    def face(p, poly):
        rows = list(poly)
        v = max(ev(p, r) for r in rows)
        edges = sorted({r for r in rows if ev(p, r) == v})
        lo, hi = edges[0], edges[-1]
        assert lo[0] <= lo[1] and hi[0] >= hi[1]
        return {"score": v, "prior": p, "edges": [lo, hi]}

    return [face(priors[0], fixed()), face(priors[1], planned())]


def compressed(groups, optional, hold=False, collect=None):
    """Expose a partition of the precommitted first pair of replies."""
    pilots = {}
    for i, first in enumerate(children(U, U)):
        for j in range(len(IDEAL)):
            if hold and (KNOTS[i] != H or KNOTS[j] != H):
                continue
            second = [r for w, z in first for r in children(w, z)[j]]
            merged = []
            for g in groups:
                pieces = [second[b] for b in g]
                rows = [
                    tuple(map(sum, zip(*t, strict=True)))
                    for t in zip(*pieces, strict=True)
                ]
                merged.append(rows)
            score = {(0, 0): ()}
            for w, z in merged:
                ext = {(x, y): False for x, y in regular(w, z)}
                if optional:
                    assert sum(w) % 5 == sum(z) % 5 == 0
                    ext.update(
                        {
                            (x * sum(w) // 5, y * sum(z) // 5): True
                            for x, y in regular(U, U)
                        }
                    )
                top = {
                    (a + x, b + y): (*path, ext[(x, y)])
                    for (a, b), path in score.items()
                    for x, y in upper(ext)
                }
                score = {v: top[v] for v in upper(top)}
            for pt, used in score.items():
                pilots[pt] = (KNOTS[i], KNOTS[j], used)
    if collect is not None:
        collect.update({k: (groups, v) for k, v in pilots.items()})
    return crossing(pilots)


def crossing(pilots):
    hull = list(upper(pilots))
    for t, v in itertools.pairwise(hull):
        if t[0] >= t[1] and v[0] <= v[1]:
            x, y = [tuple(Q(i, 5 * 1200**4) for i in pt) for pt in (t, v)]
            p = prior(x, y)
            return {
                "score": ev(p, x),
                "prior": p,
                "mix": mix(x, y),
                "commands": [pilots[t], pilots[v]],
            }
    raise ValueError("missing face")


def prefixes():
    parts = {"none": ((0, 1, 2, 3),), "named": ((0,), (1,), (2,), (3,))}
    for v in range(1, 8):
        g = tuple(tuple(i for i in range(4) if (v >> i) & 1 == bit) for bit in (1, 0))
        parts["".join(str(i) for i in g[0])] = g
    from itertools import combinations

    for v in combinations(range(4), 2):
        parts["merge" + "".join(str(i) for i in v)] = (v,) + tuple(
            (j,) for j in range(4) if j not in v
        )
    result = {k: [] for k in parts}
    for size in (2, 3):
        result["menu" + str(size)] = []
    for hold in (False, True):
        for optional in (False, True):
            together = {2: {}, 3: {}}
            for key, g in parts.items():
                result[key].append(compressed(g, optional, hold, together.get(len(g))))
            for size, v in together.items():
                result["menu" + str(size)].append(crossing(v))
    return result


def weighted_flags(a):
    """Expand Boolean trigger probabilities in q=j^(-1/6) for six groups."""
    from collections import Counter
    from itertools import product
    from math import prod

    ex = (3, 3, 2, 2, 2, 8)

    def report(gate):
        poly = Counter()
        patterns = []
        for w in product((False, True), repeat=len(ex)):
            if not gate(w):
                continue
            weight = sum(i for i, b in zip(ex, w, strict=True) if b)
            patterns.append((weight, w))
            p = Counter({weight: 1})
            for i, b in zip(ex, w, strict=True):
                if not b:
                    p.subtract({k + i: v for k, v in p.items()})
            poly.update(p)
        least = min(i for i, _ in patterns)
        assert least == 6
        top = max(
            y
            for i, w in patterns
            if i == least
            for y, b in zip(ex, w, strict=True)
            if b
        )
        return {
            "polynomial": [(i, j) for i, j in sorted(poly.items()) if j],
            "leading": [
                [i + 1 for i, b in enumerate(w) if b] for k, w in patterns if k == least
            ],
            "largest": Q(top, 6),
            "exponent": max(a, Q(top, 6) * (1 + a)),
        }

    mix = report(lambda w: all(w[:2]) or all(w[2:5]) or w[-1])
    triple = report(lambda w: all(w[2:5]) and not any(w[:2]) and not w[-1])
    equal = [Q(1, 27)] * 27
    uneven = [Q(1, 2)] + [Q(1, 52)] * 26
    rows = []
    for f in (equal, uneven):
        assert sum(f) == 1
        # Exact probabilities at j=2^1404 for both designs.
        assert all((1404 * r).denominator == 1 for r in f)
        factors = [Q(1, 2 ** int(1404 * r)) for r in f]
        assert prod(factors) == Q(1, 2**1404)
        rows.append(
            {
                "power": max(a, max(f) * (1 + a)),
                "binary_logs": [int(r * 1404) for r in f],
            }
        )
    return {"mixed": mix, "exact_three": triple, "matched": rows}


def gates():
    """Finite occupancies and exact exponents, no gradient simulation."""
    from math import expm1, log1p, sqrt

    u = Q(20545, 4272)
    a = 5 / u - 1
    k = Q(1, 2)
    assert a < k * (1 + a) < a + 1
    out = []
    for j in (16, 64, 256, 1024, 4096):
        # Matched probabilities of the gate firing. Each test has n sites.
        n = 4096
        p = 4 / j

        def threshold(mass, n=n):
            r = -expm1(log1p(-mass) / n)
            return r ** float(1 / u)

        t1 = threshold(p)
        t2 = threshold(sqrt(p))
        out.append([j, p, t1, t2, (t2 / t1) ** 5])
    powers = {str(i): max(a, (1 + a) / i) for i in (1, 2, 3, 13, 26, 27, 64)}
    assert powers["26"] > a == powers["27"] and (1 + a) % a
    return {
        "u": u,
        "hidden": a,
        "weighted": weighted_flags(a),
        "single": 1 + a,
        "conjunction": (1 + a) / 2,
        "rows": out,
        "powers": powers,
    }


def exposed(interior):
    a, b, c = (tree(s) for s in "ABC")
    p = (prior(a, b) + prior(c, b)) / 2
    fee = (ev(p, a) - ev(p, b)) / RENEW
    alt = interior["exposed"]
    raw = renewed(Q(0))[1]

    def leaves(w, z, hit):
        x, y = sum(w), sum(z)
        v = [(Q(u, 1200**2), Q(r, 1200**2), "continue") for u, r in regular(w, z)]
        fee0 = fee if hit and x == y else 0
        for u, r in alt if hit and x != y else raw:
            v.append((x * (u - fee0), y * (r - fee0), "renew"))
        val = max(ev(p, s) for s in v)
        selected = [s for s in v if ev(p, s) == val]
        return val, selected

    def step(w, z, n, h):
        if not n:
            val, a = leaves(w, z, h == "11")
            return val, (a,)
        opts = []
        for i, k in enumerate(KNOTS):
            f = children(w, z)[i]
            l, m = step(*f[0], n - 1, h + "0")
            r, t = step(*f[1], n - 1, h + "1")
            opts.append((l + r, (k, m, t)))
        best = max(o[0] for o in opts)
        return best, [y for x, y in opts if x == best]

    v, t = step(U, U, 2, "")
    assert v / (5 * 1200**2) == ev(p, b)
    for _, pt, poly in interior["tab"]:
        assert [x for x in poly if ev(p, x) == ev(p, pt)] == [pt]
    assert len(t) == 1
    root, l, r = t[0]
    assert root == H and len(l) == len(r) == 1 and l[0][0] == P and r[0][0] == H
    for cell in (l[0][1], l[0][2], r[0][1]):
        assert len({(x, y) for x, y, _ in cell[0]}) == 1
    assert [mode for _, _, mode in r[0][2][0]] == ["continue", "renew"]
    normal = 5 * 1200**2
    pts = [l[0][1][0][0], l[0][2][0][0], r[0][1][0][0]]

    def combined(j):
        return tuple(
            (sum(v[k] for v in pts) + r[0][2][0][j][k]) / normal for k in (0, 1)
        )

    assert combined(0) == b
    assert combined(1) == tuple(i - RENEW * fee for i in a)
    return {"p": p, "price": fee, "tree": t, "normalization": normal}


def first_dyadic():
    """Coin for a useful raw renewal with an exact real error specification."""
    a, b, c = (tree(z) for z in "ABC")
    p = prior(c, b)
    loss = (ev(p, a) - ev(p, b)) / (1 - p)
    low = mix((a[0], a[1] - loss), b)
    high = mix(a, b)
    for k in range(1, 40):
        coin = Q(int(low * 2**k) + 1, 2**k)
        if coin < high:
            ell = ((b[1] - b[0]) / coin - a[0] + a[1] - b[1] + b[0]) / RENEW
            assert mix((a[0], a[1] - RENEW * ell), b) == coin

            def price(delta):
                e = 2 * delta / (1 - delta)
                return (85 * e - 44 * e * e) / 1000

            bounds = (Q(23818412, 10**12), Q(23818413, 10**12))
            assert price(bounds[0]) < ell < price(bounds[1])
            return {
                "interval": [low, high],
                "first": k,
                "coin": coin,
                "setting": ell,
                "root_bounds": bounds,
            }
    raise ValueError("unresolved")


def run():
    a, b, c = (tree(s) for s in "ABC")
    p0, p1 = prior(a, b), prior(c, b)
    assert dual(p1, Q(0), mode="none") == ev(p1, b)
    assert dual(Q(1, 2), Q(0), mode="forced") == Q(503, 1000)
    all_rates = certificate()
    return {
        "all_rates": all_rates,
        "interior": exposed(all_rates),
        "dyadic": first_dyadic(),
        "benchmarks": controls(),
        "gates": gates(),
        "prefixes": prefixes(),
        "A": a,
        "B": b,
        "C": c,
        "original_seed": mix(a, b),
        "ideal": ev(p0, b),
        "ideal_prior": p0,
        "uninterrupted": ev(p1, b),
        "uncut_prior": p1,
        "forced_equal_prior": Q(503, 1000),
        "false_upper_at_10": dual(p0, Q(1, 100000), mode="all"),
        "drift": [
            summary(j) for j in (0, 10, 31, Q(31334999, 10**6), Q(31335, 1000), 32, 100)
        ],
    }


def emit(result):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    args.out.write_text(
        json.dumps(result, default=str, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    emit(run())
