"""Shorter Pell frames and a common row basis for the last two Jones increments."""

import json
from collections import Counter
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..twentytwo.saturation import power
from ..twentytwo.variations import (
    build,
    census,
    extend,
    j,
    letters,
    mask,
    pell,
    projected,
    rank,
    realize,
)


@cache
def parameters(e):
    a, o = pell(e, 1)
    u, y = power(a, 16 * a, 16 * a * a)
    assert y == 0 and (u - 1) % (4 * a) == 0
    return a, o


def small(f, p):
    # Q6 and Q7 both true. Work on the exact proxy with Q7 made false.
    assert not f & 96 and p in (0, 1, 3)

    def bit(i):
        return f >> (i - 1) & 1

    q, z = (p + 1) ** 2, p * p
    e = 4 + p + q + z
    a, o = parameters(e)
    h, j0, w, g = {
        0: (0, 1 - bit(1), 0, 0),
        1: (0, 1, 3 + bit(1), bit(2)),
        3: (2, 5, 1 + bit(1), bit(2)),
    }[p]
    if p == 0 and bit(1) and bit(2):
        j0 = 2
    ell = 0 if p == 1 and bit(10) and not bit(9) else 1
    b = t = 0
    if bit(9):
        if p == 0:
            b = 1
        elif p == 1:
            b = (a - 2) // 2
        else:
            b = 1
        m = p + a - 3 + b * (6 * a - 10)
    else:
        m = a if ell else 1
    if p:
        t, rem = divmod(p * m - z - p * ell * (a - p), 2 * a * p - p * p - 1)
        if rem or t < 0:
            if not bit(14):
                return
            t = 0
    if bit(12):
        b += 1
    y = 2 * a
    x = 2 * a * a - 1
    u = 4 * a + 1
    E = a + u * u * (u * u - a)
    c = (2 * E * E - 1 - x) // u
    d = (E - 1) // (4 * a)
    vals = dict(
        a=a,
        b=b,
        c=c,
        d=d,
        e=e,
        f=17 + bit(3),
        g=g,
        h=h,
        i=bit(10) if ell else 0,
        j=j0,
        l=ell,
        m=m,
        n=2,
        o=o,
        p=p,
        q=q,
        r=0,
        s=1 + bit(13),
        t=t + bit(14),
        u=u,
        v=y - 2 - ell + bit(8),
        w=w,
        x=x,
        y=y,
        z=z,
    )
    v = tuple(vals.get(k, 0) for k in letters)
    if min(v) >= 0 and mask(v) == f | 64:
        return v


def samples(f, symbolic):
    if symbolic:
        for p in (0, 1, 3):
            q = small(f, p)
            if q:
                yield -p - 2, q
    for i in [0, 3, 1, 4, 2, 5]:
        yield i, realize(f | 64 if symbolic else f, i)


def candidates(f, symbolic):
    expected = f | 64 if symbolic else f
    seen = set()
    for i, q in samples(f, symbolic):
        if q in seen:
            continue
        seen.add(q)
        yield [f, i, -1, 0], q
        if i > 0:
            continue
        for ch in "wfgivbst" if symbolic else "wfgirvbst":
            k = letters.index(ch)
            for bit in (256,):
                v = list(q)
                v[k] += 1 << bit
                if mask(v) == expected:
                    yield [f, i, k, bit], tuple(v)


def measure(qs, groups, tab, symbolic):
    cal = j.calibration()
    out = [[], []]
    for i in range(0, len(qs), 96):
        part = qs[i : i + 96]
        g, *cost = projected(
            [(a[0] | (64 if symbolic else 0), q) for a, q in part], cal
        )
        assert g == groups
        for table, values in zip(out, cost):
            for (addr, _), row in zip(part, values, strict=True):
                z = Counter()
                for u, v in tab[addr[0]].items():
                    c = sum(row[k] for k in groups[u])
                    for l, w in v.items():
                        z[l] += w * c
                assert all(x.denominator == 1 for x in z.values())
                table.append({k: int(v) for k, v in z.items() if v})
    return out


def select(tables):
    from subprocess import check_output

    with TemporaryDirectory() as d:
        exe = build(d, "common", Path(__file__).parent)
        text = (
            str(len(tables[0]))
            + "\n"
            + "".join(
                str(len(v)) + " " + " ".join(f"{k} {x}" for k, x in v.items()) + "\n"
                for tab in tables
                for v in tab
            )
        )
        common, x, y, *ids = map(
            int, check_output([exe], input=text, text=True).split()
        )
        return ids, common, [x, y]


def weight(item, symbolic):
    adr, q = item
    return (16 * q[0] if symbolic else 0, max(map(int.bit_length, q)), adr)


def run(times, inputs):
    v = json.loads((ARCHIVE / "variations.json").read_text())
    _, groups, tables, remaining = census()
    g, roots, _ = j.p.graph()
    out = []
    with TemporaryDirectory() as d:
        exe = build(d, "rank", Path(__file__).parents[1] / "twentytwo")
        for sym, want in [(False, 1592), (True, 360)]:
            start = perf_counter()
            masks = v["remaining" if sym else "priced"]
            tab = {f: extend(tables, f, groups, False) for f in masks}
            if sym:
                touched = sum(
                    1 << i
                    for i, (op, *args) in enumerate(g.nodes)
                    if op == "load" and args[0] in list("cdru")
                )
                assert touched.bit_count() == 4
                for u in {x for z in tab.values() for x in z}:
                    assert not u & 96 and all(
                        not g.support[roots[k]] & touched for k in j.indices(u)
                    )
            qs = sorted(
                [row for f in masks for row in candidates(f, sym)],
                key=lambda x: weight(x, sym),
            )
            times[f"frame{sym}"] = perf_counter() - start
            start = perf_counter()
            rows = measure(qs, groups, tab, sym)
            times[f"compile{sym}"] = perf_counter() - start
            start = perf_counter()
            ids, common, work = select(rows)
            certs = [rank(exe, [r[i] for i in ids]) for r in rows]
            assert all(c["increment"] == want for c in certs), [
                c["increment"] for c in certs
            ]
            times[f"selection{sym}"] = perf_counter() - start
            hist = Counter()
            for i in ids:
                a, q = qs[i]
                hist[16 * q[0] if sym else 0] += 1
            width = [list(map(int.bit_length, qs[i][1])) for i in ids]
            out.append(
                dict(
                    symbolic=sym,
                    candidates=len(qs),
                    common=common,
                    work=work,
                    exponents=sorted(hist.items()),
                    instructions=len(g.nodes) * len(qs),
                    widths=list(map(max, zip(*width))),
                    input_bits=sum(map(sum, width)),
                    rows=[qs[i][0] for i in ids],
                    minors=certs,
                )
            )
            assert sum(len(extend(tables, f, groups)) for f in masks) == want
    return out
