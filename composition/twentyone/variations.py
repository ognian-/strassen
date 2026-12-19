"""Refine projected comparison ranks at new Pell scales and seek additional masks."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ..twenty.variations import (
    build,
    catalogue,
    ceiling,
    j,
    large,
    letters,
    mask,
    projected,
    vector,
)


def pell(e, k):
    o, y = 1, 0
    for _ in range(e * k):
        o, y = (e + 1) * o + e * (e + 2) * y, o + (e + 1) * y
    assert y % e == 0
    return y // e - 1, o


def extensions(panel):
    # Re-evaluate the formulae which produced the small-grid representatives.
    powers = {(e, k): pell(e, k) for k in (3, 52) for e in range(1, 10)}
    for f, q in panel.items():
        d = dict(zip(letters, q))
        a, e = d["a"], d["e"]
        if e and e < 10:
            for k in (3, 52):
                A, o = powers[e, k]
                n, l, p = d["n"], d["l"], d["p"]
                y = 2 * A if d["y"] == 2 * a else d["y"]
                for m in sorted({d["m"], A, p + l * (A - n - 1), (l + 2) * (A - 1)}):
                    v = tuple(
                        dict(d, a=A, o=o, m=m, y=y, v=max(0, y - n - l) + (f >> 7 & 1)).values()
                    )
                    if min(v) >= 0 and mask(v) == f:
                        yield f, v
        if e == 32:
            for k in (11, 26):
                v = large(f, k)
                if mask(v) == f:
                    yield f, v
        for key in "abcdghijklmnpqrstuvwxyz":
            for value in (0, 1, 2, 2**119):
                v = tuple(dict(d, **{key: value}).values())
                u = mask(v)
                if not u & 1048 and u != f:
                    yield u, v
        # A family with u=0. At n=0,1,2 use the first three Pell solutions
        # for x when n+4dy is 0,1,2a respectively.
        if a >= 1:
            for n, x, y, dd in [(0, 1, 0, 0), (1, a, 1, 0), (2, 2 * a * a - 1, 1, (a - 1) // 2)]:
                z = e - 2 * n - d["p"] - d["q"]
                if z < 0:
                    continue
                v = tuple(dict(d, u=0, n=n, x=x, y=y, d=dd, z=z).values())
                u = mask(v)
                if not u & 1048:
                    yield u, v


def diagnose(exe, tab, masks, groups):
    data = [str(len(tab))]
    for row in tab.values():
        data.append(" ".join([str(len(row)), *(f"{k} {x}" for k, x in row.items())]))
    from subprocess import check_output

    raw = check_output([exe], input="\n".join(data) + "\n", text=True).splitlines()
    rank, width = map(int, raw[0].split())
    assert len(raw) == 1 + width - rank
    prime = 1000000007
    dual = []
    for line in raw[1:]:
        v = list(map(int, line.split()))
        z = dict(zip(v[::2], v[1::2]))

        def test(row):
            return sum(z.get(i, 0) * x for i, x in row.items()) % prime

        assert not any(test(r) for r in tab.values())
        dual.append(z)
    # Independent pricing permits assigning one charge at (F,U).
    # Record which of those units escape the measured space.
    support = set(i // 16 for z in dual for i in z)
    defects = []
    for f in sorted(masks):
        for u in sorted(groups):
            if f | u not in support:
                continue
            r = vector(f, {u: 1})
            y = [sum(z.get(i, 0) * x for i, x in r.items()) % prime for z in dual]
            if any(y):
                defects.append([f, u, y])
    return dict(rank=rank, active=width, kernel=[list(z.items()) for z in dual], defects=defects)


def targeted():
    # Separate the charges at the square of y from those at ell^2.
    for t in (0, 1):
        for v in (1, 2**120):
            d = dict(a=1, c=1, l=1, o=1, t=t, u=1, v=v, y=1 + v)
            yield tuple(d.get(k, 0) for k in letters)
    # e=1, o=7, a=3. Switching r and h leaves equation 11 exact.
    for r in (0, 1):
        for h in (0, 1):
            d = dict(a=3, e=1, h=h, l=1, m=3, o=7, p=1, r=r, u=1, x=1, y=1)
            yield tuple(d.get(k, 0) for k in letters)


def run(times, inputs):
    more = {}
    panel = catalogue(more)
    original = {f: large(f, 0) for f in range(16384) if not f & 1048 and f & 4128 == 4128}
    panel = {**original, **panel}
    rows = []

    def add(f, q):
        rows.append((f, q))
        for ch in "wgfrvibstmxeluy":
            v = list(q)
            v[letters.index(ch)] += 2**2048
            if mask(v) == f:
                rows.append((f, tuple(v)))

    for f, q in panel.items():
        add(f, q)
        if f in original:
            rows.append((f, large(f, 5)))
    rows.extend((f, q) for (f, e), q in more.items() if q != panel[f])
    before = len(rows)
    new = {}
    buckets = {}
    for f, q in extensions(panel):
        if f not in panel:
            new.setdefault(f, q)
        else:
            key = (f, max(q).bit_length() // 100, q[4] if q[4] < 10 else 10)
            buckets.setdefault(key, q)
    rows.extend((f, q) for (f, k, e), q in sorted(buckets.items()))

    def refine(p):
        for f, q in sorted(p.items()):
            v = list(q)
            for i in range(26):
                t = v.copy()
                t[i] += 2 ** (213 + i * 13)
                if mask(t) == f:
                    v = t
            if tuple(v) != q:
                rows.append((f, tuple(v)))

    refine(panel)
    focus = [(mask(q), q) for q in targeted()]
    rows.extend((f, q) for f, q in focus if f in panel)
    mid = len(rows)
    for f, q in sorted(new.items()):
        add(f, q)
    refine(new)
    rows.extend((f, q) for f, q in extensions(new) if f in new)
    extended = len(rows)
    extra = {f: q for f, q in focus if f not in panel and f not in new}
    for f, q in extra.items():
        add(f, q)
    refine(extra)
    moved = len(rows)
    # The only free directions in the enlarged catalogue involve tests
    # eight and ten. Vary their disjoint controls separately and jointly.
    nearby = {}
    for i, v in ((1, 0), (0, 1), (1, 1)):
        d = dict(zip(letters, extra[8292]))
        q = tuple(dict(d, i=i, v=v).values())
        f = mask(q)
        assert f not in panel | new | extra
        nearby[f] = q
        add(f, q)
    refine(nearby)
    cal = j.calibration()
    tables = [{}, {}]
    for i in range(0, len(rows), 128):
        part = rows[i : i + 128]
        groups, wx, cost = projected(part, cal)
        for tab, charges in zip(tables, (wx, cost)):
            for k, ((f, q), z) in enumerate(zip(part, charges)):
                vec = vector(f, {u: sum(z[h] for h in ids) for u, ids in groups.items()})
                tab[i + k] = {a: b for a, b in vec.items() if not (a // 16) & 1048}
    results = {}
    with TemporaryDirectory() as d:
        exe = build(d, "rank", Path(__file__).parent)
        defects = {}
        for name, tab in zip(("width", "calibrated"), tables):
            defects[name] = [
                diagnose(exe, {k: v for k, v in tab.items() if k < end}, pool, groups)
                for end, pool in [
                    (before, panel),
                    (mid, panel),
                    (extended, panel | new),
                    (moved, panel | new | extra),
                    (len(rows), panel | new | extra | nearby),
                ]
            ]
            results[name] = [[r["rank"], r["active"]] for r in defects[name]]
    return dict(
        masks=[
            len(panel),
            len(panel) + len(new),
            len(panel) + len(new) + len(extra),
            len(panel | new | extra | nearby),
        ],
        rows=[before, mid, extended, moved, len(rows)],
        ranks=results,
        diagnostics=defects,
        upper=[
            ceiling(p, groups)
            for p in (panel, panel | new, panel | new | extra, panel | new | extra | nearby)
        ],
        nearby=[[f, *q] for f, q in sorted(nearby.items())],
        extra=[[f, *q] for f, q in sorted(extra.items())],
        new=[[f, *q] for f, q in sorted(new.items())],
    )
