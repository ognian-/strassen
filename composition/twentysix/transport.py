"""Common sparse replacements in the fixed transported coordinates."""

from collections import defaultdict
from math import isqrt
from ..twentyfive.transport import b, instance, reduce_sum, outside
from .common import get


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

        def drop(d):
            p = [a[:d] + a[d + 1 :] for a in rows]
            ds = defect(p)

            def verify(ex):
                assert all(not (v & anchor).bit_count() % 2 for v in ex)
                frames = []
                for a, c, space in zip(p, cols, w):
                    z = a + [b.dot(v, c) for v in ex]
                    inv = b.t.mapper([b.dot(1 << i, z) for i in range(18)], space)
                    frames.append([inv(1 << i) for i in range(18)])
                b.verify(w, edges, r, section, frames)

            return anchor, ds, verify

        return n, trials, drop

    return project


def sparse(n, rows):
    anchors = {a for a, _, _ in rows}
    defects = sorted({tuple(sorted(pair)) for _, ds, _ in rows for pair in ds})
    # One bit per value of a functional. A column step costs one.
    vec = [x for pair in defects for x in pair] + sorted(anchors)
    sig = {}
    for i in range(n):
        a = sum((v >> i & 1) << j for j, v in enumerate(vec))
        if a:
            sig.setdefault(a, 1 << i)
    two = 2 * len(defects)
    low = ((1 << two) - 1) // 3
    levels = [{}]
    seen = {0: 0}
    front = {0: 0}
    limit = 1 << 20

    def layer():
        nonlocal front
        new = {}
        for x, m in front.items():
            for y, v in sig.items():
                z = x ^ y
                if z not in seen:
                    seen[z] = new[z] = m ^ v
                    if len(seen) > limit:
                        raise OverflowError
        front = new
        levels.append(
            {
                x: m
                for x, m in front.items()
                if not x >> two and (x | (x >> 1)) & low == low
            }
        )

    work = 0
    for cost in range(2, 2 * n + 1):
        try:
            if front:
                layer()
        except OverflowError:
            return dict(limit=cost, visited=len(seen))
        for i in range(1, cost // 2 + 1):
            j = cost - i
            if j >= len(levels):
                continue
            for x, r in levels[i].items():
                for y, s in levels[j].items():
                    work += 1
                    if work > 100000000:
                        return dict(limit=cost, visited=len(seen))
                    if ((x ^ (y)) | ((x ^ y) >> 1)) & low == low:
                        assert cost == r.bit_count() + s.bit_count()
                        for _, _, verify in rows:
                            verify([r, s])
                        return dict(
                            cost=cost, pair=[r, s], visited=len(seen), work=work
                        )
        if not front and cost >= 2 * len(levels) - 2:
            break
    return dict(impossible=True, visited=len(seen))


def run(times, inputs):
    panel = get("transport")
    out = []
    joined = defaultdict(list)
    cases = {}
    places = [i + 1 for i in range(16) if panel["common"] >> i & 1]
    assert places == [6, 13, 14]
    valid = 0
    for k, kind, m, c, ok, row in panel["records"]:
        if k not in cases:
            cases[k] = instance(k)
        n, t, drop = quotient(cases[k], m)(c)
        assert t == row["trials"] and n == row["dimension"]
        valid += ok.bit_count()
        for d in places:
            item = drop(d)
            ans = sparse(n, [item])
            out.append([k, kind, m, c, d, ans])
            joined[k, m, d, n].append(item)
    assert valid == 1675
    together = [
        [key, len(rows), sparse(key[-1], rows)]
        for key, rows in joined.items()
        if len(rows) > 1
    ]
    return dict(individual=out, joint=together, control=valid)
