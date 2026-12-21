"""A quotient upper bound survives arbitrary exchanges with ordinary rows."""

from collections import Counter
from math import isqrt
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE as XXII
from ..twentysix.variations import local, v
from ..twentythree.variations import candidates
from .common import HERE, XXIII, XXV, get


def bits(a):
    # Outward dyadic intervals, no transcendental approximations.
    b = 512
    den = 1 << b

    def times(f, g):
        x, y, h = f
        u, v, j = g
        k = max(0, (y * v).bit_length() - b)
        return x * u >> k, (y * v + (1 << k) - 1) >> k, h + j + k

    t = isqrt((a * a - 1) * den * den) + a * den
    r = (1, 1, 0)
    base = (t, t + 1, -b)
    n = 16 * a
    while n:
        if n & 1:
            r = times(r, base)
        base = times(base, base)
        n >>= 1
    # U=(r+r^{-1})/2. For a>=100, r>2^512, c/2U^7
    # lies between 1-2^-256 and 1.
    assert r[0].bit_length() + r[2] > 512 and a >= 100
    one = 1 << 256
    u = times(r, (one, one + 1, -257))
    q = (one - 1, one, 1 - 256)
    for _ in range(7):
        q = times(q, u)
    assert q[0].bit_length() == q[1].bit_length()
    return [q[0].bit_length() + q[2], *q]


def rank_q(rows):
    # Exact upper certificate in the cheaper quotient, independent of
    # modular drop. Normalize by leading entry.
    from ..twentytwo.variations import reduce_row

    pivots = {}
    for row in rows:
        t = reduce_row(pivots, row)
        if t:
            i = min(t)
            pivots[i] = {k: x / t[i] for k, x in t.items()}
    return sorted(pivots)


def systems_for_exchange(times):
    started = perf_counter()
    priced, _ = get("variations", XXIII)
    from .common import XXVI

    previous = get("variations", XXVI)
    _, groups, tables, _ = v.census()
    panel = get("variations", XXII)
    ordinary = get("variations", XXV)["ordinary"]

    def literal(addr):
        f, i, k, n = addr
        t = list(v.realize(f, i))
        if k >= 0:
            t[k] += 1 << n
        assert v.mask(t) == f
        return addr, t

    regular = [literal(a) for a in priced["rows"]]
    tab = {f: v.extend(tables, f, groups, False) for f in panel["priced"]}
    data = v.measure(regular, groups, tab, False)
    with TemporaryDirectory() as d:
        exe = v.build(d, "rank", HERE.parent / "twentytwo")
        assert [v.rank(exe, t)["increment"] for t in data] == ordinary == [1592, 1592]
    assert sum(len(v.extend(tables, f, groups)) for f in panel["priced"]) == 1592
    assert all(not v.extend(tables, f, groups, False) for f in tab)
    times["ordinary"] = perf_counter() - started
    started = perf_counter()
    masks = sorted({a[0] for a in previous["chosen"]})
    tab = {f: v.extend(tables, f, groups, False) for f in masks}
    g, roots, _ = v.j.p.graph()
    loads = sum(
        1 << i
        for i, (op, *args) in enumerate(g.nodes)
        if op == "load" and args[0] in list("cdru")
    )
    assert all(
        not u & 96 and all(not g.support[roots[i]] & loads for i in v.j.indices(u))
        for t in tab.values()
        for u in t
    )
    tiny = [t for f in (128, 129, 130) for t in v.tiny(f)]
    pool = (
        tiny
        + [t for f in masks for gen in (local, v.candidates) for t in gen(f)]
        + [t for f in masks for t in candidates(f, True) if t[0][1] < 0]
    )
    seen = {tuple(a): q for a, q in pool}
    assert all(tuple(t) in seen for t in previous["chosen"])

    def exponent(t):
        return t[1][4] if t[0][1] != 1 else 0

    # Extra short frames with alternative small literal perturbations.
    for f in masks:
        for a, q in v.candidates(f):
            if a[-1] != 16 or a[1] > 10:
                continue
            for b in (3, 7):
                t = list(q)
                t[a[2]] += (1 << b) - (1 << 16)
                if v.mask(t) == f | 64:
                    seen[tuple(a[:-1] + [b])] = t
    pool = sorted(
        seen.items(), key=lambda t: (exponent(t), max(map(int.bit_length, t[1])), t[0])
    )
    assert len(tiny) == sum(not exponent(t) for t in pool)
    systems = [
        x + y
        for x, y in zip(
            v.measure(pool[: len(tiny)], groups, tab, False),
            v.measure(pool[len(tiny) :], groups, tab, True),
        )
    ]
    times["evaluate"] = perf_counter() - started
    # Check every cheaper row in the projected system, allowing all
    # ordinary directions freely. A support rank cut holds in characteristic zero.
    cheaper = [i for i, t in enumerate(pool) if exponent(t) < 32]
    return pool, systems, cheaper, exponent, regular, previous, ordinary


def run(times, inputs):
    pool, systems, cheaper, exponent, regular, previous, ordinary = systems_for_exchange(
        times
    )
    old = [i for i, (a, q) in enumerate(pool) if list(a) in previous["chosen"]]
    ids, n, work = v.select(systems)
    with TemporaryDirectory() as d:
        exe = v.build(d, "rank", HERE.parent / "twentytwo")

        def verify(ids):
            return [v.rank(exe, [r[i] for i in ids]) for r in systems]

        ranks = verify(old)
        assert [z["increment"] for z in ranks] == [360, 360]
        cut = verify(cheaper)
        if n < 360:
            ids = old
        certs = verify(ids)
        assert all(t["increment"] == 360 for t in certs)
        prog = d + "/power"
        v.command(
            [
                "g++",
                "-O3",
                HERE.parent / "twentysix/power.cpp",
                "-lgmpxx",
                "-lgmp",
                "-o",
                prog,
            ],
            check=True,
        )
        assert [
            list(map(int, line.split()))
            for line in check_output(
                [prog],
                input=" ".join(str(v.parameters(e)[0]) for e in (4, 5, 6)),
                text=True,
            ).splitlines()
        ] == previous["powers"]
    prior = get("variations")
    assert prior["selected"] == [list(pool[i][0]) for i in ids]
    from ..twentytwo.variations import reduce_row

    def flag(rows):
        pivots = {}
        hist = Counter()
        chosen = []
        for i, row in enumerate(rows):
            t = reduce_row(pivots, row)
            if t:
                j = min(t)
                pivots[j] = {k: x / t[j] for k, x in t.items()}
                hist[exponent(pool[i])] += 1
                chosen.append(i)
        return sorted(hist.items()), chosen

    flags = list(map(flag, systems))
    with TemporaryDirectory() as d:
        exe = v.build(d, "rank", HERE.parent / "twentytwo")
        crossed = [verify(t) for h, t in flags]

    exact = [rank_q([r[i] for i in cheaper]) for r in systems]
    heights = {e: bits(v.parameters(e)[0]) for e in set(exponent(t) for t in pool) if e}
    assert [heights[e][0] for e in (4, 5, 6)] == [z[0] for z in previous["powers"]]
    return dict(
        exact=exact,
        flags=flags,
        crossed=crossed,
        heights=heights,
        ordinary=ordinary,
        ordinary_bits=max(x.bit_length() for a, q in regular for x in q),
        count=len(pool),
        cheaper=len(cheaper),
        cut=cut,
        control=previous["powers"],
        common=n,
        work=work,
        selected=[pool[i][0] for i in ids],
        costs=Counter(exponent(pool[i]) for i in ids),
        ranks=certs,
        top=v.parameters(32)[0],
    )
