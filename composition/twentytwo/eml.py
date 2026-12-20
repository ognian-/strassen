"""Reprice exact stateful polynomial and Walsh streams after symbolic EML lowering."""

import json
from collections import Counter
from fractions import Fraction
from statistics import median
from time import perf_counter

from ..eml import Graph, bits
from ..six.walsh import build
from ..six.yields import base


def peak(g, roots):
    """Last-use counts, including constant loads and roots kept until return."""
    live = 0
    for v in roots:
        live |= g.support[v]
    release = Counter()
    for i, (op, *args) in enumerate(g.nodes):
        if live >> i & 1 and op != "load":
            release.update(args)
    release.update(roots)
    high = active = 0
    for i, (op, *args) in enumerate(g.nodes):
        if live >> i & 1:
            active += 1
            high = max(high, active)
            if op != "load":
                for j in args:
                    release[j] -= 1
                    active -= release[j] == 0
    assert active == len(set(roots))
    return high


def exhibit(g, outputs):
    ids = [v.index for v in outputs]
    lower, mapping = g.lower()
    end = [mapping[i] for i in ids]
    def profile(graph, nodes):
        return dict(**graph.measure(nodes), live=peak(graph, nodes))
    return g, ids, dict(source=profile(g, ids), eml=profile(lower, end))


def apply(program, values):
    g, ids, _ = program
    a = g.run({str(i): x for i, x in enumerate(values)})
    return [a[i] for i in ids]


def builder(n):
    g = Graph()
    return g, [g.load(str(i)) for i in range(n)]


def polynomial(d, cs):
    def individual(constants):
        g, (x,) = builder(1)
        return exhibit(g, [base(d, x) + c for c in constants])
    direct = [individual((c,)) for c in cs]
    shared = individual(cs)
    g, initial = builder(d+1)
    values = [base(d, x) for x in initial]
    state = []
    while values:
        state.append(values[0])
        values = [b-a for a, b in zip(values, values[1:])]
    setup = exhibit(g, state)

    def advance(last):
        g, s = builder(d+1)
        rows = [s[0] + c for c in cs]
        if not last:
            rows += [a+b for a, b in zip(s, s[1:])] + [s[-1]]
        return exhibit(g, rows)
    step, final = advance(False), advance(True)
    x = range(1104, 1136)

    def carry():
        s = apply(setup, list(x)[:d+1])
        out = []
        for i in range(len(x)):
            v = apply(final if i+1 == len(x) else step, s)
            out.append(v[:len(cs)])
            s = v[len(cs):]
        return out

    return [dict(name="direct", plans=[(32, p) for p in direct], kept=0,
                 work=lambda: [[apply(p, [i])[0] for p in direct] for i in x]),
            dict(name="shared", plans=[(32, shared)], kept=0,
                 work=lambda: [apply(shared, [i]) for i in x]),
            dict(name="carry", plans=[(1, setup), (31, step), (1, final)],
                 kept=d+1, work=carry)], [[base(d, i)+c for c in cs] for i in x]


def transform():
    p = build([("sussman", 3)])
    g, inputs = builder(8)
    wires = [None] + [(x, 1) for x in inputs]

    def read(j):
        x, sign = wires[abs(j)]
        return x, sign if j > 0 else -sign

    scales = 0
    for i, j, k in p.ops:
        x, a = read(i)
        if k:
            wires.append((x * (Fraction(2)**k), a))
            scales += 1
        else:
            y, b = read(j)
            wires.append((x + y if a == b else x - y, a))
    outputs = [x if a > 0 else 0-x for x, a in map(read, p.outputs)]
    return exhibit(g, outputs), scales


def walsh(width):
    def dot(i, j):
        return (i & j).bit_count() & 1

    def independent(i):
        g, x = builder(8)
        out = x[0]
        for j in range(1, 8):
            out = out-x[j] if dot(i, j) else out+x[j]
        return exhibit(g, [out])

    def patch(changes):
        n = len(changes)
        g, r = builder(8+2*n)
        out = r[:8]
        for i, j in enumerate(changes):
            diff = r[8+n+i] - r[8+i]
            out = [x-diff if dot(k, j) else x+diff for k, x in enumerate(out)]
        return exhibit(g, out)

    direct = [independent(i) for i in range(8)]
    shared, scales = transform()
    rows = [[1-2*(i % 2) for i in range(8)]]
    changes = [tuple((3*i+j) % 8 for j in range(width)) for i in range(31)]
    for i, edit in enumerate(changes):
        r = rows[-1][:]
        for j in edit:
            r[j] += (i+1) * (1-2*(j % 2))
        rows.append(r)
    update = {c: patch(c) for c in set(changes)}
    expected = [[sum((-1)**dot(i, j)*x for j, x in enumerate(row)) for i in range(8)] for row in rows]
    for j in range(8):
        v = [int(i == j) for i in range(8)]
        assert apply(shared, v) == [(-1)**dot(i, j) for i in range(8)]

    def carry():
        out = [apply(shared, rows[0])]
        for i, c in enumerate(changes):
            out.append(apply(update[c], out[-1]+[rows[t][j] for t in (i, i+1) for j in c]))
        return out

    return [dict(name="direct", plans=[(32, p) for p in direct], kept=0,
                 work=lambda: [[apply(p, r)[0] for p in direct] for r in rows]),
            dict(name="shared", plans=[(32, shared)], kept=0, scales=32*scales,
                 work=lambda: [apply(shared, r) for r in rows]),
            dict(name="carry", plans=[(1, shared)] + [(n, update[c]) for c, n in Counter(changes).items()],
                 kept=16, work=carry, scales=scales)], expected


def run(times, inputs):
    results = []
    frozen = json.loads((inputs.parent / "campaign21" / "primes.json").read_text())
    for name in ("degree4", "degree5", "walsh1", "walsh2", "walsh4", "walsh8"):
        param = int(name[-1])
        if name.startswith("degree"):
            cs = next(r["selected"]["frozen"]["constants"] for r in frozen if r["degree"] == param)
            methods, expected = polynomial(param, cs)
        else:
            methods, expected = walsh(param)
        rows = []
        for m in methods:
            trials = []
            for _ in range(5):
                t = perf_counter()
                actual = m["work"]()
                trials.append(perf_counter()-t)
                assert actual == expected
            times[name + "_" + m["name"]] = median(trials)
            row = dict(name=m["name"], registers=m["kept"], scales=m.get("scales", 0))
            for stage in ("source", "eml"):
                row[stage] = dict(
                    ops=sum(n*p[2][stage]["shared"] for n, p in m["plans"]),
                    loads=sum(n*p[2][stage]["loads"] for n, p in m["plans"]),
                    live=max(p[2][stage]["live"] for n, p in m["plans"]),
                    depth=max(p[2][stage]["depth"] for n, p in m["plans"]))
            rows.append(row)
        results.append(dict(name=name, rows=rows, outputs=sum(map(len, expected)),
                            peak_output_bits=max(bits(x) for r in expected for x in r)))
    return results
