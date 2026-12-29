"""Parametric total price of an ordered bank with one optional installation change."""

from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fiftyfive._motionbill import local, price
from ..fiftyfive._motionmenus import demands
from ..fiftyfour._walkmenus import blockers, mask, pack
from ..fortyseven.common import past
from ..liv_pilot.punctures import cells, conjugacy, ray_reader, reduce_word, spatial


def data():
    R, I, _, _ = pack(3)
    read = ray_reader(3, [p for p, *_ in cells(3)])
    W = [read(spatial(r["word"])) for r in R]
    return R, mask(I), W


def bill(rays, subset, free):
    k = subset.bit_count()
    if not k:
        return 0, 0
    f = conjugacy if free else reduce_word
    fees = [
        7 * k + price(k, len(f(y for y in w if subset >> (abs(y) - 1) & 1)))
        for w in rays
    ]
    return sum(fees), max(fees)


def service(R, inner, W, free):
    d = past(55, "motionsummary")["free" if free else "based"]
    panels = d["menus"]
    groups = [[] for row in panels]
    for _, _, L, q, _ in demands(R, W, False, free):
        if not q:
            continue
        j = next(j for j, U in enumerate(panels) if all(mask(U) & a for a in q))
        rays = [W[i] for i in L]
        late = min(
            (*bill(rays, z, free), z)
            for z in blockers(tuple(a & inner for a in q))
            if z.bit_count() <= 12
        )
        groups[j].append((rays, q, late))
    return panels, groups, d["tariff"]["peak_total_orders"]


def feed(panels, groups, free, peaks=(-1,)):
    lines = [str(len(panels))]
    for U, rows in zip(panels, groups, strict=True):
        addr = {x: j for j, x in enumerate(U, 1)}
        lines.append(f"{len(U)} {int(free)} {len(rows)}")
        for rays, q, (g, p, z) in rows:
            lines.append(
                " ".join(map(str, [len(rays), g, len(q), *[local(a, U) for a in q]]))
            )
            for w in rays:
                sub = [(1 if v > 0 else -1) * addr[abs(v)] for v in w if abs(v) in addr]
                lines.append(" ".join(map(str, [len(sub), *sub])))
        lines.append(" ".join(map(str, [len(peaks), *peaks])))
    return "\n".join(lines) + "\n"


def evaluate(order, rows, free):
    result = []
    for rays, q, (g, p, z) in rows:
        use = 0
        for site in order:
            use |= 1 << (site - 1)
            if all(x & use for x in q):
                break
        else:
            raise AssertionError
        e, h = bill(rays, use, free)
        assert e >= g
        result.append((len(rays), e, h, g, p))
    return result


def line(table, fee):
    u, v, l, r = 0, 0, 0, 0
    for z, e, h, g, p in table:
        if e <= g + z * fee:
            u += e
            l = max(l, h)
        else:
            u += g
            v += z
            r = max(r, p)
    return u, v, l, r


def hull(lines):
    # (intercept, slope, policy) at cheapest value with the lower slope
    # selected on a tie. Costs for the installation change are nonnegative.
    H = []
    for a, b, w in sorted(lines, key=lambda t: (-t[1], t[0], t[2])):
        if H and H[-1][2] == b:
            continue
        while H:
            q, c, d, _ = H[-1]
            t = Q(a - c, d - b)
            if t > q:
                break
            H.pop()
        H.append((t if H else Q(0), a, b, w))
    assert H and H[-1][2] == 0
    return H


def piece(H, t):
    return next(z for z in reversed(H) if z[0] <= t)


def value(H, t):
    _, a, b, _ = piece(H, t)
    return a + t * b


def limits(H, late, vol, fixed):
    lo = min(Q(a - late, vol - b) for _, a, b, _ in H if b < vol)
    hi = max(Q(fixed - a, b) for _, a, b, _ in H if b)
    assert value(H, lo) == late + lo * vol and value(H, hi) == fixed and hi > lo
    return [lo, hi]


def direct(U, rows, free, orders):
    tables = [evaluate(w, rows, free) for w in orders]
    labels = []
    for j, T in enumerate(tables):
        assert sorted(U) == sorted(orders[j])
        switches = Counter()
        fixed = sum(e for z, e, h, g, p in T)
        for z, e, h, g, p in T:
            if e > g:
                switches[Q(e - g, z)] += z
        a, b = fixed - sum(s * w for s, w in switches.items()), sum(switches.values())
        assert a.denominator == 1
        labels.append((int(a), b, j))
        for t, w in sorted(switches.items()):
            a += t * w
            b -= w
            labels.append((int(a), b, j))
    return hull(labels), tables


def detail(free, panels, groups, earlier, raw):
    lines = iter(raw.splitlines())
    maps = []
    histories = []
    for j, (U, rows) in enumerate(zip(panels, groups, strict=True)):
        options = []
        for _ in range(int(next(lines))):
            a, b, *perm = map(int, next(lines).split())
            options.append((a, b, [U[k] for k in perm]))
        H = hull(options)
        orders = [w for _, _, w in earlier]
        old = [w[j] for w in orders]
        all_orders = old + [w for t, a, b, w in H]
        control, tables = direct(U, rows, free, all_orders)
        assert [(a, b, c) for a, b, c, w in H] == [(a, b, c) for a, b, c, w in control]
        maps.append([(t, a, b, all_orders.index(w)) for t, a, b, w in H])
        histories.append((all_orders, tables))
    assert next(lines, None) is None
    base = 18 * 1680
    volume = sum(len(r) for G in groups for r, q, t in G)
    late = 16 * 1680 + sum(g for G in groups for r, q, (g, h, z) in G)
    prior = []
    for j, (peak, total, ws) in enumerate(earlier):
        T = [v for orders, tabs in histories for v in tabs[j]]
        fixed = sum(e for z, e, h, g, p in T)
        assert fixed + base == total and max(h for z, e, h, g, p in T) + 18 == peak
        for t in {Q(0)} | {Q(e - g, z) for z, e, h, g, p in T}:
            a, b, _, _ = line(T, t)
            prior.append((base + a, b, j))
    old = hull(prior)
    times = sorted({t for H in maps for t, *_ in H})
    combined = []
    for t in times:
        indices = [piece(H, t)[-1] for H in maps]
        T = [
            v for k, (_, tabs) in zip(indices, histories, strict=True) for v in tabs[k]
        ]
        a, b, l, r = line(T, t)
        assert a == sum(piece(H, t)[1] for H in maps)
        assert b == sum(piece(H, t)[2] for H in maps)
        combined.append((t, base + a, b, [indices, l + 18, r + 18 if r else None]))
    fixed = earlier[-1][1]
    assert combined[-1][1] == fixed and not combined[-1][2]
    all_times = sorted(
        {t for t, *_ in old + combined} | {Q(t) for t in (16, 24, 32, 48, 64, 96, 128)}
    )
    gaps = []
    for t in all_times:
        u, v = value(old, t), value(combined, t)
        assert u >= v
        gaps.append([u - v, t, u, v])
    rows = []
    for t in (0, 8, 16, 24, 32, 48, 64, 96, 128, 256):
        _, a, b, (indices, l, r) = piece(combined, t)
        rows.append(
            [
                t,
                a + b * t,
                b,
                max(l, r + t if r else 0),
                value(old, t),
                late + t * volume,
                indices,
            ]
        )
    return {
        "late": [late, volume],
        "fixed": fixed,
        "joint": combined,
        "earlier": old,
        "improvement": max(gaps),
        "interval": limits(combined, late, volume, fixed),
        "previous": limits(old, late, volume, fixed),
        "policies": [U for U, T in histories],
        "grid": rows,
    }


def run(times, inputs):
    R, I, W = data()
    out = {}
    with TemporaryDirectory() as h:
        f = Path(h) / "orders"
        source = Path(__file__).with_name("_jointorders.cpp")
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(source),
                "-o",
                str(f),
            ],
            check=True,
        )
        for free in (False, True):
            U, G, old = service(R, I, W, free)
            raw = check_output([str(f)], input=feed(U, G, free), text=True)
            out["free" if free else "based"] = detail(free, U, G, old, raw)
    return out
