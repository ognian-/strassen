"""Audit overlap graphs in original vertex and edge coordinates."""

import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..nineteen.transport import b, subgraphs


def instance(k):
    r = json.loads((b.TEN / "transport.json").read_text())[k]
    _, spaces, h = b.data(r)
    opts = json.loads((b.ARCHIVE / "transport.json").read_text())[k]["options"]
    return spaces, h, r["reading"], opts


def encode(spaces, h, reading, opts):
    t = b.t
    coords = [t.mapper(w, [1 << j for j in range(len(w))]) for w in spaces]
    payload = []
    for w, v, c in zip(spaces, opts, coords):
        assert all(t.pair(reading, x) for x in v)
        payload.append([b.dot(reading, w), len(v), *map(c, v)])
    for (i, j), shared in h.items():
        assert len(shared) == 15
        anchor = next((x for x in shared if t.pair(reading, x)), None)

        def local(a):
            return shared + t.align(t.complement(shared, spaces[a]), reading, anchor)

        f = t.mapper(local(i), local(j))
        assert all(f(x) == x for x in shared)
        assert all(t.pair(reading, x) == t.pair(reading, f(x)) for x in spaces[i])
        assert len(t.basis(list(map(f, spaces[i])))) == 18
        payload.append(
            [
                i,
                j,
                *[coords[l](x) for x in shared for l in (i, j)],
                *[coords[j](f(x)) for x in spaces[i]],
            ]
        )
    return "".join(" ".join(map(str, row)) + "\n" for row in payload)


def panel(spaces, h):
    for limits in [(6, 7, 7), (9, 9, 6)]:
        for ids, mask, _ in subgraphs(spaces, h, *limits):
            yield (sum(1 << i for i in ids), mask)


def audit(data, nodes, mask, dim, *codes):
    spaces, h, reading, opts = data
    ids = [i for i in range(9) if nodes >> i & 1]
    w = [spaces[i] for i in ids]
    o = [opts[i] for i in ids]
    edges = {
        (ids.index(i), ids.index(j)): v for e, ((i, j), v) in enumerate(h.items()) if mask >> e & 1
    }
    names = {
        1 + sum(g.index(x) << (4 * i) for i, g, x in zip(ids, o, s)): s
        for s in b.sections(o, edges)
    }
    assert sorted(names) == sorted(map(abs, codes))
    out = {}
    for c in codes:
        reason = "frame" if c > 0 else "collapse"
        if reason in out:
            continue
        for seed in range(2200, 2250):
            f = b.glue(w, edges, reading, names[abs(c)], seed)
            if f is not None:
                break
        assert f is not None and bool(f) == (c > 0)
        out[reason] = [c, seed, f]
    if not names:
        core = dict(edges)
        for e in edges:
            smaller = {k: v for k, v in core.items() if k != e}
            if not next(b.sections(o, smaller), None):
                core = smaller
        out["core"] = [list(h).index((ids[i], ids[j])) for i, j in core]
    # Replay VIII by transporting one root basis and testing each chord.
    t = b.t
    root = [1 << i for i in range(18)]
    paths = {0: w[0]}
    diffs = []
    for _ in w:
        for (i, j), shared in edges.items():
            if i not in paths and j not in paths:
                continue
            if i not in paths:
                i, j = j, i
            anchor = next((v for v in shared if t.pair(reading, v)), None)

            def local(a):
                return shared + t.align(t.complement(shared, w[a]), reading, anchor)

            f = t.mapper(local(i), local(j))
            carried = list(map(f, paths[i]))
            if j not in paths:
                paths[j] = carried
            inv = t.mapper(paths[j], root)
            diffs.extend(x ^ inv(y) for x, y in zip(root, carried))
    assert len(paths) == len(w) and len(t.basis(diffs)) == 18 - dim
    return out


def run(times, inputs):
    result = {}
    with TemporaryDirectory() as d, ThreadPoolExecutor(4) as pool:
        exe = build(d, "transport", Path(__file__).parent)
        for k in ["107", "364"]:
            data = instance(k)
            payload = encode(*data)
            graphs = list(panel(*data[:2]))
            assert len(set(graphs)) == len(graphs)

            def batch(j):
                text = payload + "".join(f"{n} {m}\n" for n, m in graphs[j : j + 500])
                return [
                    list(map(int, l.split()))
                    for l in check_output([exe], input=text, text=True).splitlines()
                ]

            count = Counter()
            rows = []
            samples = {}
            for block in pool.map(batch, range(0, len(graphs), 500)):
                for row in block:
                    n, m, dim, *codes = row
                    size = n.bit_count()
                    label = f"{size}/{(14 if size == 8 else 18) - m.bit_count()}"
                    tag = (
                        "mixed"
                        if min(codes, default=0) < 0 < max(codes, default=0)
                        else "frame"
                        if any(c > 0 for c in codes)
                        else "collapse"
                        if codes
                        else "empty"
                    )
                    key = f"{label}/{tag}/{int(dim == 18)}"
                    if key not in samples:
                        samples[key] = [len(rows), audit(data, *row)]
                    count[key] += 1
                    count[label + "/positive"] += sum(c > 0 for c in codes)
                    count[label + "/negative"] += sum(c < 0 for c in codes)
                    rows.append(row)
            assert [tuple(row[:2]) for row in rows] == graphs
            result[k] = dict(totals=dict(count), samples=samples, rows=rows)
    return result
