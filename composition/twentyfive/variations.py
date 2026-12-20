"""Alternate small Jones frames, checked in both localized quotients."""

from functools import cache
from itertools import product
from tempfile import TemporaryDirectory
from collections import Counter
from ..twentyfour.variations import (
    build,
    census,
    extend,
    j,
    mask,
    measure,
    original,
    pell,
    power,
    rank,
    select,
    tiny,
)
from subprocess import check_output, run as command
from ..twentythree.variations import letters, parameters
from ..twentytwo.variations import realize
from .common import get, XXIII, HERE


@cache
def starts():
    table = {}
    for h, j0, w, g in product(range(5), range(9), range(5), range(3)):
        for q, z in product(range(17), range(10)):
            f = (h + j0 + w * z != q) + 2 * ((2 * g + 1) * (h + j0) + h != z)
            table.setdefault((q, z, f), (h, j0, w, g))
    return table


def frames(f):
    def bit(i):
        return f >> (i - 1) & 1

    for p, q, z in sorted(product(range(4), range(17), range(10)), key=sum):
        e = 4 + p + q + z
        if e > 32:
            continue
        if not bit(13) and q != (p + 1) ** 2:
            continue
        if not bit(14) and not bit(9) and z != p * p:
            continue
        if (q, z, f & 3) not in starts():
            continue
        h, j0, w, g = starts()[q, z, f & 3]
        a, o = parameters(e)
        x, y, u = 2 * a * a - 1, 2 * a, 4 * a + 1
        E = a + u * u * (u * u - a)
        c, d = (2 * E * E - 1 - x) // u, (E - 1) // (4 * a)
        for ell in (1, 0):
            if not ell and not bit(10):
                continue
            for b in sorted({0, 1, (a - 2) // 2}):
                m = (
                    p + ell * (a - 3) + b * (6 * a - 10)
                    if bit(9)
                    else (a if ell else 1)
                )
                if m < 0:
                    continue
                t, rem = divmod(p * m - z - p * ell * (a - p), 2 * a * p - p * p - 1)
                if bit(14):
                    t = int(t == 0)
                elif rem or t < 0:
                    continue
                v = (
                    a,
                    b + bit(12),
                    c,
                    d,
                    e,
                    17 + bit(3),
                    g,
                    h,
                    bit(10) if ell else 0,
                    j0,
                    0,
                    ell,
                    m,
                    2,
                    o,
                    p,
                    q,
                    0,
                    1 + bit(13),
                    t,
                    u,
                    y - 2 - ell + bit(8),
                    w,
                    x,
                    y,
                    z,
                )
                if mask(v) == f | 64:
                    yield v
                    break


def candidates(f):
    seen = set()
    for v in frames(f):
        if v[4] in seen:
            continue
        seen.add(v[4])
        for k in [-1, *map(letters.index, "wjhfgivbst")]:
            for n in [0] if k < 0 else [16, 256]:
                w = list(v)
                if k >= 0:
                    w[k] += 1 << n
                if mask(w) == f | 64:
                    yield [f, v[4], k, n], tuple(w)
        if len(seen) >= 2:
            break


def actual(e):
    # Compute each shared pair only once. The norm and the Q11
    # square are checked on full integers, never decimal proxies.
    a, _ = pell(e, 1)
    x, y = 1, 0
    p, q = a, 1
    k = 16 * a
    while k:
        if k & 1:
            x, y = x * p + (a * a - 1) * y * q, x * q + y * p
        p, q = 2 * p * p - 1, 2 * p * q
        k >>= 1
    assert (
        y % (16 * a * a) == 0
        and (x - 1) % (4 * a) == 0
        and x * x - (a * a - 1) * y * y == 1
    )
    E = a + x * x * (x * x - a)
    c = (2 * E * E - 2 * a * a) // x
    d = (E - 1) // (4 * a)
    assert c * x + 2 * a * a - 1 == 2 * E * E - 1 and d * 4 * a == E - 1
    return list(map(int.bit_length, (c, d, y // (16 * a * a), x)))


def run(times, inputs):
    priced, _ = get("variations", XXIII)
    prev = get("variations")
    _, groups, tables, _ = census()

    def ordinary(a):
        f, i, k, n = a
        q = list(realize(f, i))
        if k >= 0:
            q[k] += 1 << n
        assert mask(q) == f
        return a, q

    qs = [ordinary(t) for t in priced["rows"]]
    ordinary_rows = measure(
        qs,
        groups,
        {
            f: extend(tables, f, groups, False)
            for f in sorted({z[0] for z in priced["rows"]})
        },
        False,
    )
    from ..campaign22 import ARCHIVE as earlier

    assert (
        sum(
            len(extend(tables, f, groups)) for f in get("variations", earlier)["priced"]
        )
        == 1592
    )
    masks = sorted({r[0] for r in prev["selected"]})
    tab = {f: extend(tables, f, groups, False) for f in masks}
    g, roots, _ = j.p.graph()
    loads = sum(
        1 << i
        for i, (op, *args) in enumerate(g.nodes)
        if op == "load" and args[0] in list("cdru")
    )
    assert all(
        not u & 96 and all(not g.support[roots[i]] & loads for i in j.indices(u))
        for t in tab.values()
        for u in t
    )
    old = [original(a) for a in prev["selected"] if a[1] < 0]
    literals = [t for f in (128, 129, 130) for t in tiny(f) if t[0] in prev["selected"]]
    extra = [v for f in masks for v in candidates(f)]
    pool = literals + old + extra
    order = sorted(
        range(len(pool)), key=lambda i: (0 if i < len(literals) else pool[i][1][4], i)
    )
    a = measure(literals, groups, tab, False)
    b = measure(old + extra, groups, tab, True)
    data = [x + y for x, y in zip(a, b)]
    ids, n, work = select([[t[i] for i in order] for t in data])
    chosen = [order[i] for i in ids]
    assert len(chosen) == n == 360
    names = [pool[i][0] for i in chosen]
    hist = Counter(pool[i][1][4] if i >= len(literals) else 0 for i in chosen)
    with TemporaryDirectory() as d:
        exe = build(d, "rank", HERE.parent / "twentytwo")
        certs = [rank(exe, [r[i] for i in chosen]) for r in data]
        check = [rank(exe, r[:360])["increment"] for r in data]
        controls = [rank(exe, r)["increment"] for r in ordinary_rows]
    assert (
        controls == [1592] * 2
        and check == [360] * 2
        and all(r["increment"] == 360 for r in certs)
    )
    powers = {}
    for e in hist:
        if not e:
            continue
        a, _ = parameters(e)
        powers[e] = [
            k
            for k in range(1, 17)
            if power(a, k * a, 16 * a * a)[1] == 0
            and (power(a, k * a, 16 * a * a)[0] - 1) % (4 * a) == 0
        ]
    with TemporaryDirectory() as d:
        exe = d + "/expand"
        command(
            ["g++", "-O3", HERE / "pell.cpp", "-lgmpxx", "-lgmp", "-o", exe], check=True
        )
        es = sorted(e for e in hist if 0 < e <= 6)
        raw = check_output(
            [exe], input=" ".join(str(pell(e, 1)[0]) for e in es), text=True
        )
        expanded = {
            e: list(map(int, t.split()))
            for e, t in zip(es, raw.splitlines(), strict=True)
        }
        for e in es:
            if e <= 5:
                assert actual(e) == expanded[e]
    return dict(
        selected=names,
        exponents=hist,
        literals=literals,
        powers=powers,
        expanded=expanded,
        work=work,
        ordinary=controls,
        old=check,
        certs=certs,
        extra=len(extra),
        instructions=len(pool) * len(g.nodes),
    )
