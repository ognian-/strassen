"""Additional Jones charges modulo the exact XXI projected space."""

import json
from collections import Counter
from fractions import Fraction

from ..campaign21 import ARCHIVE
from ..twentyone.variations import (
    catalogue,
    j,
    large,
    letters,
    mask,
    pell,
    projected,
    vector,
)


def previous():
    v = json.loads((ARCHIVE / "variations.json").read_text())
    panel = {f: large(f, 0) for f in range(16384) if not f & 1048 and f & 4128 == 4128}
    panel.update(catalogue())
    for name in ["new", "extra", "nearby"]:
        for f, *q in v[name]:
            panel[f] = tuple(q)
    assert len(panel) == 1415 and all(mask(q) == f for f, q in panel.items())
    return panel


def reduce_row(tab, row):
    row = {i: Fraction(v) for i, v in row.items()}
    for i in sorted(set(row) | tab.keys()):
        if i not in row or i not in tab:
            continue
        c = row[i]
        for k, v in tab[i].items():
            x = row.get(k, 0) - c * v
            if x:
                row[k] = x
            elif k in row:
                del row[k]
    return row


def extend(bases, f, groups, insert=True):
    extra = {}
    for u in groups:
        t = f | u
        if t == u or t & 1048:
            continue
        tab = bases.setdefault(t, {})
        v = reduce_row(tab, vector(f, {u: 1}))
        if not v:
            continue
        extra[u] = v
        if insert:
            i = min(v)
            tab[i] = {k: x / v[i] for k, x in v.items()}
    return extra


def census():
    panel = previous()
    groups, *_ = projected([(f, q) for f, q in list(panel.items())[:2]], j.calibration())
    tables = {}
    assert sum(len(extend(tables, f, groups)) for f in panel) == 7265
    missing = {
        f: extend(tables, f, groups, False) for f in range(16384) if not f & 1048 and f not in panel
    }
    return panel, groups, tables, missing


from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build


@cache
def frame(fail7, scale):
    a, o = pell(32, 1 + (scale % 3 if fail7 else 0))
    if fail7:
        u = (scale // 3 + 1) * 4 * a + 1
        y = 2 * a
        r = scale % 2
        s = 1 + u
    else:
        y = [4, 5, 3][scale % 3]
        u, Y = 1, 0
        for _ in range(500):
            u, Y = u * a + Y * (a * a - 1), u + Y * a
            if Y % (4 * y * y) == 0 and (u - 1) % (2 * y) == 0:
                break
        else:
            raise ArithmeticError("Pell")
        r = Y // (4 * y * y)
        s = ((2 * a * a - 1 - 16 - y * (a - 4)) * pow(8 * a - 17, -1, u)) % u + (scale // 3) * u
    return a, o, u, y, r, s


def realize(f, scale=0):
    assert f & 96 and not f & 1048
    a, o, u, y, r, s = frame(bool(f & 64), scale)
    if not f & 32:
        s = 1
    x = 16 + y * (a - 4) + s * (8 * a - 17)
    if f & 4096:
        s += 1
    E = a + u * u * (u * u - a)
    c, rem = divmod(2 * E * E - 1 - x, u)
    d, rem2 = divmod(E - 1, 2 * y)
    assert not rem and not rem2
    b = int(bool(f & 256))
    m = a + b * (6 * a - 10)
    if f & 2048:
        b += 1
    # z + 3(a-3) + t(6a-10) = 3m with z=9.
    t = 3 * int(bool(f & 256)) + int(bool(f & 8192))
    v = y - 3 + int(bool(f & 128))
    row = dict(
        a=a,
        b=b,
        c=c,
        d=d,
        e=32,
        f=17 + (f >> 2 & 1),
        g=(f >> 1 & 1),
        h=2,
        i=(f >> 9 & 1),
        j=5,
        l=1,
        m=m,
        n=2,
        o=o,
        p=3,
        q=16,
        r=r,
        s=s,
        t=t,
        u=u,
        v=v,
        w=1 + (f & 1),
        x=x,
        y=y,
        z=9,
    )
    q = tuple(row.get(k, 0) for k in letters)
    assert min(q) >= 0 and mask(q) == f
    return q


def trials(missing):
    for f in sorted(missing, key=lambda f: (-len(missing[f]), f)):
        if not f & 96:
            continue
        for scale in range(6):
            q = realize(f, scale)
            yield f, scale, -1, q
            if scale:
                continue
            for ch in "wfgirvbst":
                k = letters.index(ch)
                v = list(q)
                v[k] += 1 << 3056
                if mask(v) == f:
                    yield f, scale, k, tuple(v)


def rank(exe, tab):
    raw = (
        str(len(tab))
        + "\n"
        + "".join(
            str(len(v)) + " " + " ".join(f"{k} {x}" for k, x in v.items()) + "\n" for v in tab
        )
    )
    lines = check_output([exe], input=raw, text=True).splitlines()
    n, width = map(int, lines[0].split())
    pivots = [list(map(int, l.split())) for l in lines[1 : n + 1]]
    assert len({p[1] for p in pivots}) == n == len({p[0] for p in pivots})
    p = 1000000007
    kernel = []
    for line in lines[1 + n :]:
        it = iter(map(int, line.split()))
        z = {i: (v if v <= p // 2 else v - p) for i, v in zip(it, it)}
        assert all(sum(x * z.get(i, 0) for i, x in row.items()) % p == 0 for row in tab)
        kernel.append(
            [list(z.items()), all(sum(x * z.get(i, 0) for i, x in row.items()) == 0 for row in tab)]
        )
    assert len(kernel) == width - n
    return dict(increment=n, width=width, pivots=pivots, kernel=kernel)


def run(times, inputs):
    _, groups, tab, missing = census()
    # Answer the unit-charge question for every mask before generating tuples.
    scan = {}
    for f, extra in missing.items():
        copy = {k: v.copy() for k, v in tab.items() if k in {f | u for u in extra}}
        scan[f] = [len(extra), len(extend(copy, f, groups))]
    samples = list(trials(missing))
    present = {f for f, *_ in samples}
    retained = 7265 + sum(len(extend(tab, f, groups)) for f in sorted(present))
    total = retained + sum(len(extend(tab, f, groups)) for f in missing if f not in present)
    tables = [[], []]
    cal = j.calibration()
    for start in range(0, len(samples), 96):
        rows = [(f, q) for f, _, _, q in samples[start : start + 96]]
        g, width, cost = projected(rows, cal)
        assert g == groups
        for result, charges in zip(tables, [width, cost]):
            for (f, q), vs in zip(rows, charges, strict=True):
                row = Counter()
                for u, vec in missing[f].items():
                    c = sum(vs[h] for h in g[u])
                    for k, v in vec.items():
                        row[k] += c * v
                assert all(x.denominator == 1 for x in row.values())
                result.append({k: int(v) for k, v in row.items() if v})
    with TemporaryDirectory() as d:
        exe = build(d, "rank", Path(__file__).parent)
        stats = {key: rank(exe, t) for key, t in zip(["width", "calibrated"], tables)}
    return dict(
        scan=scan,
        rows=[r[:3] for r in samples],
        priced=sorted(present),
        remaining=sorted(set(missing) - present),
        ceiling=retained,
        all_ceiling=total,
        results=stats,
    )
