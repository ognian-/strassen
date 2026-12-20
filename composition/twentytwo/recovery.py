"""Exact integer decoders before and after fusing the two labelled sites."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb

from .. import wire_powers as w
from ..fifteen.wires import colour
from ..seventeen.wires import price
from ..twentyone.wires import menu

LEVELS = list(product(range(6), repeat=2))
# Lex first six local points of degree <=2, with a consecutive final pair
# available on the second axis at the exceptional level 5.
TRI = ((0, 0), (0, 1), (1, 0), (0, 2), (1, 1), (2, 0))


def blocks(size):
    result = []
    for x, y in product((1, 4), repeat=2):
        result.extend(
            [
                [(x + i, y + j) for i, j in TRI[:size]],
                [(x + 2 - i, y + 2 - j) for i, j in TRI[:3]],
            ]
        )
        result.extend([[(x + i, y + j)] for i, j in TRI[size:]])
    assert sorted(k for b in result for k in b) == list(product(range(1, 7), repeat=2))
    return result


def weight(r, h):
    return (sum(r) + h + 5) // 6


def evalrow(a, b):
    return comb(b[0], a[0]) * comb(b[1], a[1])


def verify_charts(groups):
    # Translate (or reverse) separately inside each known X block by
    # taking finite differences of the desired local polynomial.
    inverse = w.transform(6, 2)
    raw = [(x - 1, y - 1) for x, y in product(range(1, 7), repeat=2)]

    def choose(a, r):
        return comb(a, r) if a >= 0 else (-1) ** r * comb(r - a - 1, r)

    checks = 0
    for group in groups:
        x, y = group[0]
        s = -1 if len(group) == 3 else 1
        for i, j in TRI[: len(group)]:
            v = [
                choose(s * (a + 1 - x), i) * choose(s * (b + 1 - y), j) for a, b in raw
            ]
            coeff = [sum(a * b for a, b in zip(row, v)) for row in inverse]
            for (p, q), value in zip(raw, coeff):
                assert not value or p <= i and q <= j
            for a, b in group:
                actual = sum(z * evalrow(r, (a - 1, b - 1)) for z, r in zip(coeff, raw))
                assert actual == evalrow((i, j), (s * (a - x), s * (b - y)))
                checks += 1
    return checks


def letters(m, n):
    return list(product(range(m), range(n)))


def sep_schedule(m, n):
    # Model the degree-one rows by one constant and all singleton indicators.
    # This is the unsigned incidence representation of the bipartite graph.
    cols = [
        [1] + [int(i == h) for h in range(1, m)] + [int(j == h) for h in range(1, n)]
        for i, j in letters(m, n)
    ]
    return colour(cols, w.ceil_ratio(m * n, m + n - 1))["colours"]


def fused_schedule(m, n):
    # State 0 emits the all-zero target, using only a single first-axis
    # letter at any one input level. State 1 emits the other 35 levels.
    direct = {}
    for i, j in letters(m, n):
        if i < 4:
            h = (0, i + 1)
        elif j < 2:
            h = (0, 5)
        else:
            h = (j - 1, 0)
        direct[i, j] = h
    demand = sorted(LEVELS[1:], key=lambda h: sum(bool(u) for u in h))
    source = sorted(LEVELS[:-1], key=lambda h: sum(u == 5 for u in h))
    return direct, dict(zip(demand, source, strict=True))


@cache
def interpolate(m, n, subset, h, exponent):
    # Extract the selected words at exactly the allowed power. The returned
    # decoder acts at X only. Verify integer coefficients on every input word.
    labels = letters(m, n)
    deg = [weight(TRI[i], h[0]) + weight(TRI[j], h[1]) for i, j in labels]
    rows = [
        [evalrow(TRI[i], TRI[a]) * evalrow(TRI[j], TRI[b]) for a, b in subset]
        for i, j in labels
    ]
    size = len(subset)
    active = [
        r + e for r, e, d in zip(rows, w.identity(len(rows)), deg) if d <= exponent
    ]
    assert len(active) >= size
    order = []
    for k in range(size):
        i, j = next(
            (i, j)
            for i in range(k, len(active))
            for j in range(size)
            if j not in order and abs(active[i][j]) == 1
        )
        order.append(j)
        active[k], active[i] = active[i], active[k]
        head = active[k] = [x * active[k][j] for x in active[k]]
        for i, v in enumerate(active):
            if k != i and v[j]:
                active[i] = [x - v[j] * y for x, y in zip(v, head)]
    maps = []
    for i in range(size):
        coeff = active[order.index(i)][size:]
        assert all(not x or d <= exponent for x, d in zip(coeff, deg))
        left = [x * 7 ** (exponent - d) if x else 0 for x, d in zip(coeff, deg)]
        for j in range(size):
            assert sum(
                r[j] * x * 7**d for r, x, d in zip(rows, left, deg)
            ) == 7**exponent * (i == j)
        maps.append([[j, z] for j, z in enumerate(left) if z])
    return maps


def replay(m, n, b, fused):
    keys = letters(m, n)
    colours = sep_schedule(m, n)
    direct, rest = fused_schedule(m, n)
    slots = defaultdict(list)
    for k, key in enumerate(keys):
        for H in LEVELS:
            if b == 1 and fused:
                ell, h = (0, direct[key]) if H == (0, 0) else (1, rest[H])
            else:
                ell, h = [k, colours[k], 0][b], H
            slots[ell, h, H].append(key)
    assert len({(ell, h) for ell, h, H in slots}) == len(slots)
    high = total = coeff = 0
    for (ell, h, H), subset in slots.items():
        decoder = interpolate(m, n, tuple(subset), h, b + sum(v != 0 for v in H))
        high = max(high, max(abs(z) for r in decoder for j, z in r))
        total += len(decoder)
        coeff += sum(map(len, decoder))
    s = max(ell for ell, h, H in slots) + 1
    assert (
        total == 36 * m * n
        and s == [m * n, 2 if fused and m * n > 1 else max(colours) + 1, 1][b]
    )
    return [s, total, coeff, high]


def packet(groups):
    return [weight(r, h) for g in groups for r in TRI[: len(g)] for h in range(6)]


def pooled(left, right):
    # Adapt each block by the unitriangular Newton matrix at Y.
    # For separate maps the adaptation is independent of the level.
    A, B = map(packet, (left, right))
    zero = [a + b for a in A[::6] for b in B[::6]]
    full = [a + b for a in A for b in B]
    demands = [sum(v > 0 for v in h) for _ in range(36**2) for h in LEVELS]
    gp, ap, bp = map(w.hist, (zero, full, demands))
    result = []
    for b in range(3):
        data = w.costs(gp, ap, bp, b)
        sep, fus = data["separate"], data["fused"]
        cap = [j for j, t in enumerate(zero) if t <= b]
        assert len(cap) * (sep - 1) < len(zero) <= len(cap) * sep
        for j in range(len(zero)):
            i = cap[j % len(cap)]
            for h in LEVELS:
                old = A[6 * (i // 36) + h[0]] + B[6 * (i % 36) + h[1]]
                new = b + sum(v > 0 for v in h)
                assert old <= new and 7**old * 7 ** (new - old) == 7**new
        source = sorted(full)
        for j, goal in enumerate(sorted(demands)):
            old = source[j // fus]
            assert old <= b + goal and 7**old * 7 ** (b + goal - old) == 7 ** (b + goal)
        cut = next(
            j for j in range(3) if sum(bp[: j + 1]) > (fus - 1) * sum(ap[: b + j + 1])
        )
        data["cut"] = [cut, sum(ap[: b + cut + 1]), sum(bp[: cut + 1])]
        result.append(data)

    def slope(p):
        return sum(j * v for j, v in enumerate(p))

    return dict(
        zero=gp,
        full=ap,
        target=bp,
        slope=[slope(gp), slope(ap) - slope(bp)],
        costs=result,
    )


def panel(a):
    x, y = blocks(a), blocks(6)
    multiples = Counter((len(v), len(u)) for v, u in product(x, y))
    cost = []
    for b, fused in product(range(3), (False, True)):
        rows = []
        for (m, n), count in sorted(multiples.items()):
            # A singleton-by-singleton block fits in a state even after fusion.
            mode = fused and m * n > 1
            r = replay(m, n, b, mode)
            rows.append([m, n, count, *r])
        s = max(r[3] for r in rows)
        assert sum(r[2] * r[4] for r in rows) == 216**2
        if not fused:
            assert price([x, y], b) == s
        cost.append(dict(b=b, fused=fused, wire=s, groups=rows))
    direct, rest = fused_schedule(a, 6)
    return dict(
        left=x,
        right=y,
        checks=verify_charts(x) + verify_charts(y),
        record=cost,
        pooled=pooled(x, y),
        colours=sep_schedule(a, 6),
        state0=list(direct.values()),
        state1=list(rest.items()),
    )


def grafts():
    # Keep labelled layers. Appending a free coordinate creates new cells
    # even when the total packet has the same first derivative.
    v = sorted(t for t in menu() if t[2])

    def local(q):
        c, r, k = q
        return ([1, r - 1, c - r], [0, k])

    def join(a, b, B):
        return [w.convolution(p, q)[: B + 1] for p in a for q in b]

    def data(qs, B):
        cells = [[1]]
        for q in qs:
            cells = join(cells, local(q), B)
        return cells

    for_data = []
    for a, b in combinations_with_replacement(v, 2):
        cells = data((a, b), 4)
        demand = tuple(map(sum, cells))
        slopes = tuple(sum(i * z for i, z in enumerate(p)) for p in cells)
        for_data.append((a, b, cells, demand, slopes))
    from ..twentyone.wires import ideals

    order3 = list(ideals(3))

    def fee(d, cap):
        return max(
            w.ceil_ratio(sum(d[i] for i in ideal), sum(cap[i] for i in ideal))
            for ideal, k in order3
        )

    records = []
    for limit in (0, 1, 2, 3):
        by_slope, by_prefix, by_price = (
            defaultdict(set),
            defaultdict(set),
            defaultdict(set),
        )
        example = slope_example = None
        owner = {}
        for a, b, cells, d, slopes in for_data:
            prefix = [p[: limit + 1] for p in cells]
            future = []
            for g in v:
                full = data((a, b, g), 6)
                suffix = data((b, g), limit)
                truncated = join(prefix, local(g), limit)
                assert (
                    truncated
                    == join(local(a), suffix, limit)
                    == [p[: limit + 1] for p in full]
                )
                demand = tuple(map(sum, full))
                assert demand == tuple(x * sum(y) for x in d for y in local(g))
                future.append(
                    tuple(
                        fee(demand, list(map(sum, (p[: j + 1] for p in full))))
                        for j in range(limit + 1)
                    )
                )
            future = tuple(future)
            key = (d, tuple(map(tuple, prefix)))
            by_prefix[key].add(future)
            slope = (sum(d), sum(slopes))

            def contrast(key):
                first, second, other = owner[key]
                i = next(
                    i for i, (index, r) in enumerate(zip(other, future)) if index != r
                )
                return [key[1], first, second, a, b, v[i], other[i], future[i]]

            if by_slope[slope] and future not in by_slope[slope] and not slope_example:
                slope_example = contrast(("slope", slope))
            by_slope[slope].add(future)
            owner.setdefault(("slope", slope), (a, b, future))
            current = tuple(
                max(
                    w.ceil_ratio(
                        sum(d[i] for i in ideal),
                        sum(sum(cells[i][: j + 1]) for i in ideal),
                    )
                    for ideal, k in ideals(2)
                )
                for j in range(limit + 1)
            )
            if by_price[current] and future not in by_price[current] and not example:
                example = contrast(("price", current))
            owner.setdefault(("price", current), (a, b, future))
            by_price[current].add(future)

        def totals(store):
            return [len(store), sum(len(s) > 1 for s in store.values())]

        assert totals(by_prefix)[1] == 0
        records.append(
            dict(
                b=limit,
                price=totals(by_price),
                slope=totals(by_slope),
                prefix=totals(by_prefix),
                futures=len({k for t in by_price.values() for k in t}),
                example=example,
                slope_example=slope_example,
            )
        )
    return records


def run(times, inputs):
    result = dict(
        normalization=w.grid(7, 2), panels=[panel(a) for a in (4, 5)], grafts=grafts()
    )
    return result
