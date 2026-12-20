"""What is the least change to a stalled prefix? Count every ordered pair of replacement readings."""

from collections import Counter
from math import isqrt
from ..twentyfour.transport import b, instance, reduce_sum, outside
from .common import get


def solve(eqs):
    # Canonical solution with all free coordinates zero.
    piv = {}
    for x, v in eqs:
        while x:
            k = x.bit_length() - 1
            if k not in piv:
                piv[k] = x, v
                break
            u, t = piv[k]
            x ^= u
            v ^= t
        if not x and v:
            return None
    y = 0
    for k in sorted(piv):
        x, v = piv[k]
        if (x & y).bit_count() % 2 != v:
            y |= 1 << k
    return y, len(piv)


def pairs(defects, anchor, n):
    # GL(2,2) acts freely on ordered solutions. Fix the two readings on
    # the first plane and restore the factor of six after counting.
    a, b0 = defects[0]
    basis = [anchor, a, b0]
    assert len(b.t.basis(basis)) == 3
    for pair in defects:
        for v in pair:
            if len(b.t.basis(basis + [v])) > len(basis):
                basis.append(v)
    d = len(basis)
    label = b.t.mapper(basis, [1 << i for i in range(d)])
    masks = [(label(u), label(v)) for u, v in defects]
    count = 0
    example = None
    for x in range(2, 1 << d, 8):
        eq = [(1, 0), (2, 0), (4, 1)]
        for u, v in masks[1:]:
            w = (v if (u & x).bit_count() % 2 else 0) ^ (
                u if (v & x).bit_count() % 2 else 0
            )
            if not w:
                break
            eq.append((w, 1))
        else:
            ans = solve(eq)
            if ans is None:
                continue
            y, r = ans
            count += 1 << (d - r)
            if example is None:
                example = [
                    solve((v, w >> i & 1) for i, v in enumerate(basis))[0]
                    for w in (x, y)
                ]
    return 6 * count << (2 * (n - d)), example, d


def quotient(data, mask):
    spaces, h, r, opts = data
    edges = {e: v for j, (e, v) in enumerate(h.items()) if mask >> j & 1}
    ids = sorted({x for e in edges for x in e})
    basis = b.t.basis
    w = [spaces[i] for i in ids]
    edges = {(ids.index(i), ids.index(j)): v for (i, j), v in edges.items()}
    coords = [
        b.t.mapper(a, [1 << (i * 18 + j) for j in range(18)]) for i, a in enumerate(w)
    ]
    links = [coords[i](x) ^ coords[j](x) for (i, j), vs in edges.items() for x in vs]

    def normal(cols):
        piv = {x.bit_length(): x for x in basis(cols)}

        def reduce(x):
            while x:
                k = x.bit_length()
                if k not in piv:
                    return (1 << (k - 1)) | reduce(x ^ (1 << (k - 1)))
                x ^= piv[k]
            return 0

        return reduce

    first = normal(links)
    raw = [list(map(first, map(f, a))) for a, f in zip(w, coords)]
    assert all(len(basis(x)) == 18 for x in raw)
    readings = [b.dot(r, a) for a in w]

    def project(code):
        section = [opts[i][(code - 1) >> (4 * i) & 15] for i in ids]
        q = [first(f(x)) for f, x in zip(coords, section)]
        reduce = normal([x ^ q[0] for x in q[1:]])
        cols = [list(map(reduce, k)) for k in raw]
        dims = [len(basis(k)) for k in cols]
        if min(dims) < 18:
            return dict(ranks=dims)
        anchor = reduce(q[0])
        assert anchor
        n = 18 * len(ids)
        stride = isqrt(2 << 384) | 1
        rows = [[v] for v in readings]
        trials = []
        for j in range(1, 17):
            for h in range(1, 2049):
                num = 2048 * j + h
                val = (num * stride) % (1 << n)
                if (val & anchor).bit_count() % 2:
                    val ^= anchor & -anchor
                extra = [b.dot(val, col) for col in cols]
                if all(len(basis(a + [v])) > j for a, v in zip(rows, extra)):
                    trials.append(num)
                    for a, v in zip(rows, extra):
                        a.append(v)
                    break
            else:
                raise ArithmeticError("different prefix")

        def defect(prefix):
            return [
                [reduce_sum(c, v) for v in b.t.kernel(a) if v < 1 << 18]
                for c, a in zip(cols, prefix)
            ]

        assert outside(n, anchor, defect(rows)) == 0
        table = []
        for drop in range(1, 17):
            p = [a[:drop] + a[drop + 1 :] for a in rows]
            ds = defect(p)
            count, ex, d = pairs(ds, anchor, n)
            if ex:
                assert all(not (v & anchor).bit_count() % 2 for v in ex)
                frames = []
                for a, c, space in zip(p, cols, w):
                    z = a + [b.dot(v, c) for v in ex]
                    inv = b.t.mapper([b.dot(1 << i, z) for i in range(18)], space)
                    frames.append([inv(1 << i) for i in range(18)])
                b.verify(w, edges, r, section, frames)
            table.append([count, d, ex])
        assert any(z[0] for z in table)
        return dict(trials=trials, repairs=table, dimension=n)

    return project


def run(times, inputs):
    result = []
    hist = Counter()
    for k, data in get("transport").items():
        inst = instance(k)
        cases = [(m, c, "single") for m, c, _ in data["restarts"]]
        for x in data["joined"]:
            for c, label, h in x["cases"]:
                if label == "forced":
                    cases.append(
                        (x["core"] | x["extra"], c, "edge" if x["shared"] else "vertex")
                    )
        for m, c, kind in cases:
            row = quotient(inst, m)(c)
            ok = sum(1 << i for i, t in enumerate(row["repairs"]) if t[0])
            hist[ok] += 1
            result.append([k, kind, m, c, ok, row])
    from functools import reduce
    from operator import and_

    return dict(records=result, hist=hist, common=reduce(and_, hist))
