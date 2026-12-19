"""Jones masks with simultaneous success at equations four, five and eleven."""

from itertools import product
from pathlib import Path
from string import ascii_lowercase as letters
from tempfile import TemporaryDirectory

from ..nineteen.variations import boundary, build, j, large, old, projected, vector


def mask(q):
    return sum(1 << i for i, x in enumerate(j.p.constraints(q)) if x)


def catalogue(more=None):
    # Keep one representative for each of the first two failure bits
    # at fixed p,q,z,n. Other residuals are independent of h,j,w,g (k=0).
    out = dict(boundary())
    if more is None:
        more = {}
    for e in range(10):
        o, Y = 1, 0
        for _ in range(e):
            o, Y = (e + 1) * o + e * (e + 2) * Y, o + (e + 1) * Y
        for a in [0, 1, 2, 3] if e == 0 else [Y // e - 1]:
            for n in (0, 2):
                for p in range(e - 2 * n + 1):
                    for z in range(e - 2 * n - p + 1):
                        q = e - 2 * n - p - z
                        front = {}
                        for h, w in product([0, 1], repeat=2):
                            for k in (0, 1, z, q):
                                front.setdefault((w * z + h + k != q, 2 * h + k != z), (h, w, k))
                        # Solve Q11 by x=1,c=d=0,u=1 or x=0,c=u=1.
                        for x, y, ell in product(range(2), [0, 1, 2, 2 * a, n + 1], [0, 1, 2]):
                            ms = {0, 1, a, p + ell * (a - n - 1)}
                            if n == 0:
                                ms.add(ell * (a - 1) + 2 * (a - 1))
                            for m in sorted(ms):
                                if m < 0:
                                    continue
                                v = max(0, y - n - ell)
                                d = dict(
                                    a=a,
                                    c=1 - x,
                                    e=e,
                                    f=17,
                                    l=ell,
                                    m=m,
                                    n=n,
                                    o=o,
                                    p=p,
                                    q=q,
                                    u=1,
                                    v=v,
                                    x=x,
                                    y=y,
                                    z=z,
                                )
                                vals = [(v, v + 1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1)]
                                base = tuple(d.get(k, 0) for k in letters)
                                f0 = mask(base)
                                # Each switch below controls a single residual.
                                parts = [(f0, d)]
                                for (var, i), opts in zip(
                                    zip("virbstf", [8, 10, 7, 12, 13, 14, 3]), vals
                                ):
                                    bit = 1 << (i - 1)
                                    r = list(base)
                                    r[letters.index(var)] = opts[1]
                                    if (mask(r) ^ f0) & bit:
                                        parts += [
                                            (u ^ bit, dict(c, **{var: opts[1]})) for u, c in parts
                                        ]
                                for (s1, s2), (h, w, k) in front.items():
                                    for u, c in parts:
                                        f = (u & ~3) + int(s1) + 2 * s2
                                        if (f, e) in more or f & 4128 == 4128:
                                            continue
                                        obj = dict(c, h=h, w=w, j=k)
                                        row = tuple(obj.get(i, 0) for i in letters)
                                        if mask(row) != f or f & 1048:
                                            raise ArithmeticError("tuple")
                                        out.setdefault(f, row)
                                        more[f, e] = row
    return out


def ceiling(masks, consumers):
    from collections import defaultdict

    from ..nineteen.fox import rank

    sets = defaultdict(set)
    for u in consumers:
        if u & 1048:
            continue
        for f in masks:
            if f | u != u:
                sets[f | u].add(u)
    total = 0
    for t, S in sets.items():
        a = list(j.indices(t))
        total += rank([[(u >> i & 1) - (u >> a[-1] & 1) for i in a[:-1]] for u in S])
    return total


def run(times, inputs):
    more = {}
    panel = catalogue(more)
    small = set(dict(boundary()))
    original = {f: large(f, 0) for f in range(16384) if not f & 1048 and f & 4128 == 4128}
    rows = []
    for f, q in {**original, **panel}.items():
        rows.append((f, q))
        if f in original:
            rows.append((f, large(f, 5)))
        for ch in "wgfrvibstmxeluy":
            v = list(q)
            v[letters.index(ch)] += 2**2048
            if mask(v) == f:
                rows.append((f, tuple(v)))
    start = len(rows)
    for (f, e), q in more.items():
        if q != panel[f]:
            rows.append((f, q))
    cal = j.calibration()
    tables = [{}, {}]
    for i in range(0, len(rows), 128):
        part = rows[i : i + 128]
        groups, wx, cost = projected(part, cal)
        for tab, charges in zip(tables, (wx, cost)):
            for k, ((f, q), z) in enumerate(zip(part, charges)):
                vec = vector(f, {u: sum(z[h] for h in ids) for u, ids in groups.items()})
                tab[i + k] = {a: b for a, b in vec.items() if not (a // 16) & 1048}
    report = {}
    with TemporaryDirectory() as d:
        exe = build(d, "rank", Path(old.__file__).parent)
        for name, tab in zip(("width", "calibrated"), tables):
            baseline = old.elimination(
                exe, {k: v for k, v in tab.items() if rows[k][0] in original or rows[k][0] in small}
            )
            first = old.elimination(exe, {k: v for k, v in tab.items() if k < start})
            rank, cols = old.elimination(exe, tab)
            report[name] = dict(
                baseline=baseline, first=first, rank=rank, active=cols, lower=89088 + rank
            )
    return dict(
        upper=ceiling(set(panel) | set(original), groups),
        initial=start,
        new=[[f, *panel[f]] for f in sorted(set(panel) - small)],
        masks=len(panel) + len(original),
        rows=len(rows),
        prices=report,
    )
