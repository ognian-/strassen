"""Strip forest attachments, locate the first collapse and construct a common projection."""

import json
from collections import Counter, defaultdict
from math import isqrt

from ..campaign22 import ARCHIVE
from ..twentytwo.transport import b, instance


def cycle(edges, m):
    left = {i: e for i, e in enumerate(edges) if m >> i & 1}
    while True:
        counts = Counter(x for e in left.values() for x in e)
        leaf = next((x for x, v in counts.items() if v == 1), None)
        if leaf is None:
            break
        left = {j: e for j, e in left.items() if leaf not in e}
    assert counts and set(counts.values()) == {2}
    return sum(1 << j for j in left)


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
        for restart in range(32):
            rows = [[v] for v in readings]
            index = []
            for j in range(1, 18):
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
                    break
            else:
                frames = []
                for a, p in zip(w, rows):
                    inv = b.t.mapper([b.dot(1 << i, p) for i in range(18)], a)
                    frames.append([inv(1 << j) for j in range(18)])
                b.verify(w, edges, r, section, frames)
                return dict(ranks=dims, trials=index, work=tested)
        raise ArithmeticError("exhausted deterministic row list")

    return ids, project


def run(times, inputs):
    panel = json.loads((ARCHIVE / "transport.json").read_text())
    out = {}
    for k, data in panel.items():
        d = instance(k)
        stats = defaultdict(Counter)
        cases = defaultdict(dict)
        for nodes, mask, dim, *codes in data["rows"]:
            if nodes.bit_count() != 8 or mask.bit_count() != 8:
                continue
            c = cycle(d[1], mask)
            positive = sum(x > 0 for x in codes)
            tag = (
                "mixed"
                if 0 < positive < len(codes)
                else "frame"
                if positive
                else "collapse"
                if codes
                else "empty"
            )
            stats[c][tag] += 1
            if tag != "mixed":
                continue
            for z in codes:
                cases[c].setdefault(z, mask)
        rows = []
        for c, examples in sorted(cases.items()):
            ids, check = quotient(d, c)
            bits = sum(15 << (4 * i) for i in ids)
            tests = {}
            for z, m in examples.items():
                v = ((abs(z) - 1) & bits) + 1
                if v not in tests:
                    tests[v] = dict(example=[m, z], **check(v))
                assert (z > 0) == ("trials" in tests[v])
            assert any("trials" in z for z in tests.values()) and any(
                "trials" not in z for z in tests.values()
            )
            rows.append(
                dict(edges=c, vertices=ids, sections=tests, extensions=stats[c])
            )
        out[k] = dict(census=sorted(stats.items()), cores=rows)
    return out
