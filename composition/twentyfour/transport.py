"""Exact obstruction to continuing a partial common projection."""

from collections import Counter
from itertools import combinations
from math import isqrt

from ..twentythree.transport import b, instance
from .common import get


def reduce_sum(col, u):
    v = 0
    for j, x in enumerate(col):
        if u >> j & 1:
            v ^= x
    return v


def outside(n, anchor, defects):
    # A bad event annihilates the entire local defect. Count complements.
    basis = b.t.basis

    def visit(a, start):
        return (1 << (n - len(a))) - sum(
            visit(basis(a + defects[i]), i + 1) for i in range(start, len(defects))
        )

    return visit([anchor], 0)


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
        # Deterministic enumeration by odd multiplication modulo 2^N,
        # clearing the leading section pairing. Never infer impossibility from a timeout.
        n = 18 * len(ids)
        stride = isqrt(2 << 384) | 1
        tested = 0
        blocked = []
        for restart in range(32):
            rows = [[v] for v in readings]
            index = []
            for j in range(1, 18):
                if j >= 15:
                    defects = []
                    for col, a in zip(cols, rows):
                        local = [u for u in b.t.kernel(a) if u < 1 << 18]
                        assert len(local) == 18 - j
                        defects.append([reduce_sum(col, u) for u in local])
                    choices = outside(n, anchor, defects)
                    assert choices >= 0
                    if not choices:
                        blocked.append([restart, j, 0])
                        break
                for i in range(1, 2049):
                    trial = restart * 65536 + j * 2048 + i
                    val = trial * stride % (1 << n)
                    if (val & anchor).bit_count() % 2:
                        val ^= anchor & -anchor
                    tested += 1
                    extra = []
                    for col, a in zip(cols, rows):
                        u = b.dot(val, col)
                        if len(basis(a + [u])) <= j:
                            break
                        extra.append(u)
                    else:
                        index.append(trial)
                        for a, x in zip(rows, extra):
                            a.append(x)
                        break
                else:
                    blocked.append([restart, j, choices if j >= 15 else -1])
                    break
            else:
                frames = []
                for a, p in zip(w, rows):
                    inv = b.t.mapper([b.dot(1 << i, p) for i in range(18)], a)
                    frames.append([inv(1 << j) for j in range(18)])
                b.verify(w, edges, r, section, frames)
                return dict(
                    ranks=dims,
                    trials=index,
                    work=tested,
                    blocked=blocked,
                    choices=choices,
                )
        return dict(ranks=dims, blocked=blocked, work=tested)

    return ids, project


def joins(d, cores):
    edges = list(d[1])
    seen = set()
    for c in cores:
        for h in combinations(range(len(edges)), 3):
            vertices = Counter(x for i in h for x in edges[i])
            if set(vertices.values()) != {2}:
                continue
            add = sum(1 << j for j in h)
            key = (
                len(vertices.keys() & set(c["vertices"])),
                (add & c["edges"]).bit_count(),
            )
            mask = add | c["edges"]
            if key not in [(1, 0), (2, 1)] or mask in seen:
                continue
            seen.add(mask)
            yield c["edges"], add, key[1], mask


def run(times, inputs):
    result = {}
    for k, data in get("transport").items():
        d = instance(k)
        stats = Counter()
        first = []
        for c in data["cores"]:
            ids, check = quotient(d, c["edges"])
            for code, old in c["sections"].items():
                v = check(int(code))
                assert v["ranks"] == old["ranks"] and v.get("trials") == old.get(
                    "trials"
                )
                stats[tag(v)] += 1
                if v.get("blocked"):
                    first.append([c["edges"], int(code), v["blocked"]])
        rows = []
        for c, add, share, mask in joins(d, data["cores"]):
            ids, check = quotient(d, mask)
            opts = [d[3][i] for i in ids]
            edges = {
                (ids.index(i), ids.index(j)): v
                for e, ((i, j), v) in enumerate(d[1].items())
                if mask >> e & 1
            }
            cases = []
            for sec in b.sections(opts, edges):
                code = 1 + sum(g.index(x) << (4 * i) for i, g, x in zip(ids, opts, sec))
                v = check(code)
                cases.append([code, tag(v), v])
            rows.append(dict(core=c, extra=add, shared=share, cases=cases))
        result[k] = dict(previous=stats, restarts=first, joined=rows)
    return result


def tag(v):
    if min(v["ranks"]) < 18:
        return "collapse"
    if "trials" not in v:
        return "unresolved"
    if not v["blocked"]:
        return "direct"
    return "forced" if not v["blocked"][0][2] else "quota"
