"""LXI. Four classes of deterministic four-bit controllers and three sharp budgets."""

import itertools
from fractions import Fraction as Q
from functools import cache

from ..sixty.drift import (
    IDEAL,
    KNOTS,
    MINUS,
    PLUS,
    H,
    P,
    U,
    V,
    children,
    emit,
    ev,
    prior,
    reply,
    tree,
    upper,
)

A, B, C = (tree(s) for s in "ABC")
V1 = ev(prior(C, B), B)


def mink(*lists):
    return tuple(
        upper(
            tuple(sum(x) for x in zip(*p, strict=True))
            for p in itertools.product(*lists)
        )
    )


def two(w, z, actions, d, first=None, kind=2):
    """Last two commands. Scores scaled up by 20 d² times incoming mass."""

    def last(l, r, sel):
        a, b = sum(l) * d, sum(r) * d
        if sel != 0:
            yield a, 0
            yield 0, b
        for u, v in actions:
            x = sum(wi * min(d, j * u) for wi, j in zip(l, V, strict=True))
            y = sum(wi * min(d, j * v) for wi, j in zip(r, V, strict=True))
            if sel != 0:
                yield x, b - y
            # At 111, split the miss-plus / hit-minus rule at 1/5.
            if sel == 2 or sel == 0 and u >= 12 or sel == 1 and u <= 12:
                yield a - x, y

    def choices():
        for u, v in actions if first is None else first:
            rows = zip(reply(w, PLUS, u, d), reply(z, MINUS, v, d), strict=True)
            yield from mink(
                *(
                    tuple(upper(last(i, j, kind if h == 1 and u < 20 else 2)))
                    for h, (i, j) in enumerate(rows)
                )
            )

    return tuple(upper(choices()))


@cache
def cont(w, z, kind):
    return two(w, z, IDEAL, 60, [a for a in IDEAL if kind != 0 or a[0] <= 20], kind)


def controls(delta, k=None):
    """Exact breakpoints or both neighboring grid points."""
    a, b = 1 - delta, 1 + delta
    seeds = sorted({Q(0), Q(1)} | {x / r for r in (a, b) for x in KNOTS if x <= r})
    if k is None:
        d = 60 * a.numerator * b.numerator * delta.denominator
    else:
        n = 2**k
        seeds = sorted(
            {Q(y, n) for x in seeds for y in (int(x * n), int(x * n) + 1) if y <= n}
        )
        d = n * delta.denominator
    acts = tuple((int(x * a * d), int(x * b * d)) for x in seeds)
    assert all(
        x * a * d == u and x * b * d == v for x, (u, v) in zip(seeds, acts, strict=True)
    )
    return seeds, d, acts


def boxes(delta, k):
    """Outer paired-score hulls, with all off-11 arms free of uncertainty."""
    _, d, acts = controls(delta, k)
    raw = two(U, U, acts, d)
    exact = two(U, U, IDEAL, 60)
    norm = 5 * 20 * d * d
    n = 20 * 60**2

    @cache
    def step(w, z, h, kind, choice):
        if h == 2:
            rows = tuple((x * norm, y * norm) for x, y in cont(w, z, kind))
            if kind == 1:
                return tuple(
                    upper(
                        rows + tuple((x * n * sum(w), y * n * sum(z)) for x, y in raw)
                    )
                )
            if kind == 2:
                return tuple(
                    upper(
                        rows
                        + tuple(
                            (x * sum(w) * norm // 5, y * sum(z) * norm // 5)
                            for x, y in exact
                        )
                    )
                )
            return rows

        def include(i):
            if kind == 2 or i == 3:
                return True
            if choice == 0:
                return h == 1 or i < 3
            if choice == 1:
                return i > 3 if h == 0 else i < 3
            return i > 3

        def options():
            for i0, row in enumerate(children(w, z)):
                if include(i0):
                    yield from mink(
                        *(
                            step(i, j, h + 1, kind if bit else 2, choice)
                            for bit, (i, j) in enumerate(row)
                        )
                    )

        return tuple(upper(options()))

    def face(choice, kinds):
        scale = 5 * 1200**2 * n * norm
        return tuple(
            (Q(x, scale), Q(y, scale))
            for x, y in upper(v for tag in kinds for v in step(U, U, 0, tag, choice))
        )

    return (face(0, (0, 1)), face(1, (0, 1)), face(2, (0,)), face(2, (1,)))


def exact_raw():
    """At the endpoint of LX's Bernstein interpolation, only two first commands."""
    delta = Q(1, 10**4)
    t = (prior(A, B) + prior(C, B)) / 2
    xs, d, acts = controls(delta)
    candidates = [
        max(ev(t, p) for p in two(U, U, acts, d, (a,))) / (5 * 20 * d * d) for a in acts
    ]
    top = max(candidates)
    winners = [x for x, v in zip(xs, candidates, strict=True) if v == top]
    assert winners == [P / (1 - delta), H / (1 - delta)]
    return {"prior": t, "winners": winners, "gaps": [top - z for z in candidates]}


def exposed(ppm, k, coin=None):
    hs = boxes(Q(ppm, 10**6), k)
    h = tuple(upper(sum(hs, ())))
    z = h[h.index(B) - 1]
    q = prior(z, B)
    M = ev(q, B)
    out = {
        "ppm": ppm,
        "precision": k,
        "prior": q,
        "advantage": M - V1,
        "upper_partner": z,
    }
    if coin is None:
        assert M == V1 and z == C
        return out
    n = 2**coin
    gap = n * (M - V1)
    assert gap > 0
    data = []
    for g in hs:
        r = max(g, key=lambda a: ev(q, a))
        j = g.index(r)
        assert 0 < j < len(g) - 1
        data.append(
            (r[0] - r[1], M - ev(q, r), prior(r, g[j - 1]) - q, q - prior(r, g[j + 1]))
        )
    x, y, a, d = data
    assert a[1] == d[1] == 0 and x[1] > 0 and y[1] > 0 and a[0] < 0 < d[0]
    assert all(0 < u < 1 - q and 0 < v < q for _, _, u, v in data)
    cases = []
    for i in range(min(n, int(gap / x[1])) + 1):
        for j in range(min(n - i, int((gap - i * x[1]) / y[1])) + 1):
            loss = i * x[1] + j * y[1]
            z0 = -(i * x[0] + j * y[0] + (n - i - j) * a[0]) / (d[0] - a[0])
            # Check both endpoints separately because a class can disappear.
            for k0 in sorted({0, 1, n - i - j - 1, n - i - j, int(z0), int(z0) + 1}):
                if not 0 <= k0 <= n - i - j:
                    continue
                counts = (i, j, n - i - j - k0, k0)
                drift = (k0 - z0) * (d[0] - a[0])
                slope = min(
                    g[3 if drift > 0 else 2]
                    for g, vv in zip(data, counts, strict=True)
                    if vv
                )
                val = loss + slope * abs(drift)
                cases.append((val - gap, counts, drift))
    assert min(cases)[0] > 0
    out.update(
        coin=coin, gap=gap, classes=data, tests=len(cases), nearest=sorted(cases)[:3]
    )
    return out


def difference(a):
    return a[0] - a[1]


def walk(case, u=Q(0), v=Q(0), change=Q(0)):
    """Actual deterministic decision trees on one private seed."""

    def sign(s):
        def branch(w, x):
            return tuple(
                tuple(z / 20 for z in new)
                for new in reply(w, PLUS if s == 1 else MINUS, x)
            )

        def point(w, logic):
            return sum(w) * (logic == (s == 1))

        def pair(w, x, y, f):
            return sum(
                point(m, f(i, j))
                for i, l in enumerate(branch(w, x))
                for j, m in enumerate(branch(l, y))
            )

        root = tuple(Q(1, 5) for _ in range(5))
        xcase = case == "X"
        a, b = branch(root, P if xcase else H)
        e, f = branch(a, H if xcase else P)
        g, h = branch(b, H)
        val = (
            pair(e, P, H, lambda i, j: bool(i and not j)) if xcase else point(e, False)
        )
        val += pair(f, H if xcase else P, P if xcase else H, max)
        val += sum(point(m, i) for i, m in enumerate(branch(g, P)))
        if case == "D":
            return val + sum(h) * pair(root, u, v, max)
        if case == "C":
            zero, one = branch(h, H)
            return (
                val
                + sum(point(m, i) for i, m in enumerate(branch(zero, P)))
                + sum(point(m, 1 - i) for i, m in enumerate(branch(one, P * change)))
            )
        assert case in {"X", "B"}
        return val + pair(h, P * (1 - change), H, lambda i, j: i != j)

    return sign(1), sign(-1)


def install(ppm, k, m, commands, counts, steer):
    n = 2**m
    x, b, c, d = counts
    assert min(counts) >= 0 and x + b + c + d == n
    delta = Q(ppm, 10**6)
    u, v = (Q(t, 2**k) for t in commands)
    fresh = tuple(
        walk("D", u * (1 - s * delta), v * (1 - s * delta))[int(s < 0)] for s in (1, -1)
    )
    assert walk("B") == B and walk("C") == C
    baseline = tuple(
        i * x + j * b + l * c + t * d
        for i, j, l, t in zip(walk("X"), B, C, fresh, strict=True)
    )
    a = walk(steer)
    edge = walk(steer, change=Q(1))
    alpha = -difference(baseline) / (difference(edge) - difference(a))
    assert 0 < alpha < 1 and (b if steer == "B" else c) > 0

    def value(r):
        rpair = walk(steer, change=r)
        return tuple(
            (i + j - l) / n for i, j, l in zip(baseline, rpair, a, strict=True)
        )

    exact = value(alpha)
    assert exact[0] == exact[1] > V1
    # Finite steering interpolation, specified in units of p.
    for bits in range(1, 64):
        ratio = Q(round(alpha * 2**bits), 2**bits)
        pair = value(ratio)
        if min(pair) > V1:
            break
    assert min(pair) > V1
    return {
        "ppm": ppm,
        "precision": k,
        "coin": m,
        "commands": commands,
        "counts_XBCD": counts,
        "steer": steer,
        "alpha": alpha,
        "raw": fresh,
        "advantage": exact[0] - V1,
        "rounded_alpha": ratio,
        "rounded_advantage": min(pair) - V1,
    }


def run():
    return {
        "endpoint": exact_raw(),
        "uninterrupted": V1,
        "exclusions": [
            exposed(*args)
            for args in ((10, 11), (31, 18), (10, None, 8), (31, None, 13), (10, 13, 9))
        ],
        "installations": [
            install(10, 12, 10, (819, 2049), (6, 907, 0, 111), "B"),
            install(10, 14, 9, (3277, 8193), (10, 449, 1, 52), "C"),
            install(31, 19, 14, (104861, 262153), (1, 14572, 214, 1597), "B"),
        ],
    }


if __name__ == "__main__":
    emit(run())
