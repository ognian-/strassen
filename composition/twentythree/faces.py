"""A localized carry defect and a complete search for hidden fourth moments."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import comb, isqrt
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..eleven import digits as xi
from ..nine import geometry as ix
from ..nine.matrix import build
from ..twelve import digits as route
from ..twelve import union as u
from ..twentytwo import faces as old

N = 4259863
Z = 4262743
F = (4260183, 4262423)


def localized(loops):
    rows = {(b, j): r for b in u.BASES for j, r in enumerate(u.observe(loops, b))}
    flags, proofs = u.layers(list(rows.values()), len(loops), 3)

    def detects(keys):
        v = u.flags(u.reduce_flags([rows[k] for k in keys]))[-1]
        return len(u.basis(flags[1] + v)) > len(flags[1])

    def prune(keys):
        live = list(keys)
        for k in keys:
            small = [x for x in live if x != k]
            if detects(small):
                live = small
        return live

    keys = min((prune(keys) for keys in (list(rows), list(rows)[::-1])), key=len)
    if not detects(keys) or any(detects([z for z in keys if z != v]) for v in keys):
        raise ArithmeticError("support")
    _, short = u.layers([rows[k] for k in keys], len(loops), 3)
    witness = next(
        w
        for w in short
        if w["k"] == 3 and len(u.basis(flags[1] + [w["functional"]])) > len(flags[1])
    )
    f = witness["functional"]
    h = next(w["direction"] for w in proofs if w["k"] == 3 and (w["direction"] & f).bit_count() % 2)
    if any((v & h).bit_count() % 2 for v in flags[1]):
        raise ArithmeticError("separator")
    return dict(
        rows=keys, dual=witness["dual"], functional=f, separating=h, levels=list(map(len, flags))
    )


def candidates():
    # For b>sqrt(Z), two-digit numerals require a quotient change. The
    # floor quotients change only at the enumerated event boundaries.
    b = 2
    while b <= isqrt(Z):
        a, c = ix.digits(N, b), ix.digits(Z, b)
        if len(a) == len(c):
            steps = [(y - x) * b**j for j, (x, y) in enumerate(zip(a, c)) if x != y]
            if len(steps) == 2:
                yield b, tuple(sorted(N + s for s in steps))
        b += 1
    while b <= N:
        h, t = N // b, Z // b
        last = min(N // h, Z // t)
        if h != t:
            for k in range(b, last + 1):
                step = (t - h) * k
                if step != Z - N:
                    yield k, tuple(sorted((N + step, Z - step)))
        b = last + 1


def graph():
    primes = ix.sieve(12000)
    charts = [ix.chart(N, b, primes) for b in u.BASES]
    g = old.x.extract(charts)[N]
    items = route.routes(N, g)
    base = next(
        q for q in json.loads((ARCHIVE / "faces.json").read_text())["complexes"] if q["centre"] == N
    )
    assert F in g[Z]
    idx = items.index((Z, *F))
    after = route.rebase(N, items, [idx])
    original = route.rebase(N, items, [])
    if sorted(original) != sorted(base["loops"]):
        raise ArithmeticError("endpoints")
    direct = xi.summary(route.columns(original))
    summary = xi.summary(route.columns(after))
    compare = []
    for j, item in enumerate(items):
        v = xi.summary(route.columns(route.rebase(N, items, [j])))
        compare.append([*item, *v])
    if compare != base["edits"]:
        raise ArithmeticError("deletion control")
    fixed = route.columns(after)
    root = min(a for a, b in g[Z] if (a, b) != F)
    for x in F:
        if xi.summary(fixed + xi.columns(N, Z, [root, x])) != direct:
            raise ArithmeticError("single partner")
    arbitrary = defaultdict(list)
    rejected = 0
    for b, (a, c) in candidates():
        if ix.small_divisor(a, primes) and ix.small_divisor(c, primes):
            arbitrary[a, c].append(b)
        else:
            rejected += 1

    @cache
    def report(col):
        n, rank, s = xi.summary(fixed + [col])
        return (n, rank, *s)

    classes = {}
    hits = Counter()
    records = []
    for (a, c), sources in sorted(arbitrary.items()):
        if a + c != N + Z or xi.carry(N, a, Z) != xi.carry(N, c, Z):
            raise ArithmeticError("replacement")
        if (a, c) in g[Z] and (a, c) != F:
            kind = tuple([*summary[:2], *summary[2]])
        else:
            kind = report(xi.columns(N, Z, [root, a])[0])
        hits[kind] += 1
        classes.setdefault(kind, len(classes))
        # a determines its partner. Group repeated source bases by representative.
        records.append([a, classes[kind], sources])
        if (a, c) == F and kind != tuple([*direct[:2], *direct[2]]):
            raise ArithmeticError("undo")
    return dict(
        centre=N,
        endpoint=Z,
        original=[[*k, sorted(v)] for k, v in sorted(g[Z].items())],
        pair=F,
        before=direct,
        after=summary,
        deletions=compare,
        after_loops=after,
        proof=localized(after),
        rejected=rejected,
        classes=[[*c, hits[c]] for c in classes],
        equivalent_columns=report.cache_info().currsize,
        replacements=records,
    )


def spectrum(values, sel, a, b, z, degree):
    slots = [i for i in range(16) if sel >> i & 1]
    sub = [
        values[sum(1 << slots[j] for j in range(len(slots)) if m >> j & 1)]
        for m in range(1 << len(slots))
    ]

    def local(q):
        return sum(((q >> i) & 1) << j for j, i in enumerate(slots))

    m, h, ext = map(local, (a, b, z))
    v, w = [ix.walsh([sub[x | s] for s in range(len(sub))]) for x in (m, h)]
    diff = [[i, v[i], w[i]] for i in range(len(v)) if v[i] != w[i]]
    if (
        sub[m] != sub[h]
        or sub[m | ext] == sub[h | ext]
        or min(i.bit_count() for i, _, _ in diff) <= degree
    ):
        raise ArithmeticError("collision")
    return dict(
        slots=slots, mask=[m, h, ext], values=[sub[m], sub[m | ext], sub[h | ext]], modes=diff
    )


def harmonic():
    oldmenu = json.loads((ARCHIVE / "faces.json").read_text())["menu"]
    bases = oldmenu["control"]["bases"]
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 1282529)
    rows = [u.observe(loops, b)[0] for b in bases]
    v = [[], []]
    for m in range(65536):
        stack = [rows[i] for i in old.fp.indices(m)]
        sep = 1 << (37 - len(u.basis(u.parity(row) for row in stack)))
        cuts = u.flags(u.reduce_flags(stack))
        for d in (1, 2):
            v[d - 1].append(sep - (1 << (37 - len(cuts[d]))))
    values = [u.zeta(u.coefficients(a)) for a in v]
    full = 0x3FFF
    demo = spectrum(values[0], full, 0x1EEE, 0x2EEE, 0x1000, 3)
    oldfail = 0
    for i in range(4):
        for j in range(i):
            fixed = (14 << (4 * i)) | (14 << (4 * j))
            pair = (1 << (4 * i)) | (1 << (4 * j))
            for a, b in combinations([t for t in range(16) if t // 4 not in (i, j)], 2):
                fields = spectrum(
                    values[0],
                    fixed | pair | (1 << a) | (1 << b),
                    fixed | 1 << a,
                    fixed | 1 << b,
                    1 << a,
                    2,
                )
                if len(fields["modes"]) != 2:
                    raise ArithmeticError("cubic")
                oldfail += 1
    tests = []
    with TemporaryDirectory(prefix="xxiii-digits-") as tmp:
        exe = build(tmp, "faces", Path(__file__).parent)
        for d, table in enumerate(values, 2):
            result = check_output([exe], input=" ".join(map(str, table)), text=True)
            cover = [list(map(int, t.split())) for t in result.splitlines()]
            if any(comb(16, n) != total for n, total, *_ in cover):
                raise ArithmeticError("coverage")
            witness = spectrum(table, *cover[-1][3:], 3) if cover[-1][2] else None
            tests.append(dict(depth=d, cover=cover, witness=witness))
    return dict(bases=bases, control=oldfail, demo=demo, tests=tests)


def run(times, inputs):
    begin = perf_counter()
    routes = graph()
    times["routes"] = perf_counter() - begin
    begin = perf_counter()
    test = harmonic()
    times["harmonics"] = perf_counter() - begin
    return dict(routes=routes, harmonic=test)
