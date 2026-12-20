"""Replace selected locality rows with actual zero-level Jones solutions."""

from collections import Counter
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentythree.variations import (
    build,
    census,
    extend,
    j,
    mask,
    measure,
    pell,
    power,
    rank,
    select,
    small,
)
from .common import HERE, get


def tiny(f):
    # Q8 is free. At y=0 all three square conditions allow x=u=1.
    assert f in (128, 129, 130)
    for e in [17]:
        a, o = pell(e, 1)
        for v in (0, 1, 1 << 256):
            for d in (0, 1):
                q = (
                    a,
                    0,
                    0,
                    d,
                    e,
                    17,
                    0 if f & 2 else 4,
                    0,
                    0,
                    1,
                    0,
                    1,
                    a,
                    2,
                    o,
                    3,
                    1,
                    0,
                    0,
                    0,
                    1,
                    v,
                    int(bool(f & 1)),
                    1,
                    0,
                    9,
                )
                assert mask(q) == f
                yield [f, 1, v.bit_length(), d], q


def original(addr):
    f, i, k, n = addr
    q = list(small(f, -2 - i))
    if k >= 0:
        q[k] += 1 << n
    assert mask(q) == f | 64
    return addr, tuple(q)


def run(times, inputs):
    priced, old = get("variations")
    _, groups, tables, _ = census()
    from ..campaign22 import ARCHIVE as earlier

    ordinary = sum(
        len(extend(tables, f, groups)) for f in get("variations", earlier)["priced"]
    )
    assert ordinary == 1592
    masks = sorted({r[0] for r in old["rows"]})
    tab = {f: extend(tables, f, groups, False) for f in masks}
    g, roots, _ = j.p.graph()
    loads = sum(
        1 << i
        for i, (op, *args) in enumerate(g.nodes)
        if op == "load" and args[0] in list("cdru")
    )
    for f in masks:
        for u in tab[f]:
            assert not u & 96 and all(
                not g.support[roots[i]] & loads for i in j.indices(u)
            )
    oldq = [original(addr) for addr in old["rows"]]
    extra = [p for f in [128, 129, 130] for p in tiny(f)]
    start = perf_counter()
    x = measure(extra, groups, tab, False)
    y = measure(oldq, groups, tab, True)
    times["evaluate"] = perf_counter() - start
    # Prefer retaining every expanded row, then the new literal candidates.
    n = sum(v[0][1] == -2 for v in oldq)
    pool = oldq[:n] + extra + oldq[n:]
    systems = [r[:n] + s + r[n:] for r, s in zip(y, x)]
    ids, common, work = select(systems)
    with TemporaryDirectory() as d:
        exe = build(d, "rank", HERE.parent / "twentytwo")
        certs = [rank(exe, [r[i] for i in ids]) for r in systems]
        for r, z in zip(y, old["minors"]):
            assert rank(exe, r)["increment"] == z["increment"] == 360
    assert all(r["increment"] == 360 for r in certs)
    # Search all even multiples through the old exponent by congruence.
    # Y_2h = 2h a (-1)^(h-1) mod a^2, so h must be a multiple of a/gcd(2,a).
    powers = []
    for p in (0, 1, 3):
        e = 4 + p + (p + 1) ** 2 + p**2
        a, _ = pell(e, 1)
        ok = []
        for k in range(a, 16 * a + 1, a):
            u, v = power(a, k, 16 * a * a)
            if not v and (u - 1) % (4 * a) == 0:
                ok.append(k)
        assert 16 * a in ok
        powers.append([p, a, ok])
    names = [pool[i][0] for i in ids]
    counts = Counter(a[1] for a in names)
    bits = sum(
        sum(x.bit_length() for x in q)
        for i, (a, q) in enumerate(pool)
        if i in ids and a[1] == 1
    )
    return dict(
        minors=certs,
        selected=names,
        by_kind=counts,
        work=work,
        common=common,
        powers=powers,
        literal=[q for i, (a, q) in enumerate(pool) if i in ids and a[1] == 1],
        bits=bits,
        tuples=len(pool),
        instructions=len(g.nodes) * len(pool),
        ordinary=len(priced["rows"]),
        repeated=[n + counts[1], len(ids) - n - counts[1]],
    )
