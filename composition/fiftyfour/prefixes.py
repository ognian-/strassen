"""Exact sender prefix prices on each measurement quotient and prior orbit."""

import itertools
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from . import _sender as se


def count(row):
    return len(row) // 2 - 2


def reduce_rows(rows):
    # Descriptions of the same (U,C) need only the least worst length.
    attrs = {}
    for x in rows:
        key = x[1:3]
        if key not in attrs or x < attrs[key]:
            attrs[key] = x
    return tuple(sorted(attrs.values()))


def front(rows):
    group = reduce_rows(rows)
    out = {}
    last = None
    for h in sorted({r[0] for r in group}):
        possible = [x for x in group if x[0] <= h]
        # Include every line exposed on a nonempty interval.
        lines = []
        for x in possible:
            lo, hi = Q(0), Q(1)
            _, u, c = x[:3]
            for y in possible:
                v, b = y[1:3]
                if c == b:
                    if u > v:
                        hi = -1
                elif c > b:
                    lo = max(lo, Q(u - v, c - b))
                else:
                    hi = min(hi, Q(u - v, c - b))
            if lo < hi:
                lines.append((lo, hi, x))
        lines.sort()
        assert (
            lines[0][0] == 0
            and lines[-1][1] == 1
            and all(a[1] == b[0] for a, b in itertools.pairwise(lines))
        )
        z = tuple((str(t), r) for t, _, r in lines)
        if z != last:
            out[h] = z
            last = z
    return out


def compact(f):
    return [[h, [[t, *x[1:3]] for t, x in lines]] for h, lines in f.items()]


def read(cases, txt):
    result = []
    hist = Counter()
    shapes = Counter()
    values = []
    for line in txt.splitlines():
        if line.startswith("G"):
            _, visits, *counts = line.split()
            idx = len(result)
            graph = cases[idx]
            k = next(i for i, t in enumerate(counts, 1) if int(t))
            hist.update({i: int(t) for i, t in enumerate(counts, 1) if int(t)})
            shapes[k] += 1
            values = []
            result.append((k, int(visits), values))
        else:
            row = tuple(map(int, line.split()))
            assert count(row) >= k
            se.check(graph, row)
            values.append(row)
    assert len(result) == len(cases)
    return result, hist, shapes


def receipt(s, m, r):
    h, u, c, t, *a = r
    v = se.labelled(s, t)
    code = se.expand_code(list(zip(a[::2], a[1::2], strict=True)))
    p = se.relabel()[t]
    actual = {
        sum(1 << p[j] for j in range(6) if w >> j & 1): x for w, x in code.items()
    }
    w, rows, _ = se.channel(v)
    # Reconstruct each of the 1100 deletion histories in the new labelling.
    if m:
        assert len({(w[i] % m, actual[i]) for i in actual}) == len(
            {m0 % m for m0 in w.values()}
        )
    assert all(len({actual[u] for u in row}) == len(row) for row in rows.values())
    A = se.trade(se.PROBE)
    assert sum(map(len, actual.values())) == u and max(map(len, actual.values())) == h
    assert sum(x * len(actual[j]) for j, x in zip(se.MESSAGES, A, strict=True)) == -c
    return [s, v, [actual[i] for i in se.MESSAGES]]


def summarize(cases, indices, txt):
    records, hist, shapes = read(list(cases), txt)
    names = [None] * len(cases)
    for s, variants in indices.items():
        for m, j in variants.items():
            if names[j] is None:
                names[j] = (s, m)
    details = []
    strict = []
    for j, (k, _, rows) in enumerate(records):
        allcodes = front(rows)
        minimum = front(x for x in rows if count(x) == k)
        details.append([k, compact(allcodes), compact(minimum)])
        for h in sorted(allcodes):
            for ix, t in enumerate((0, Q(1, 2), Q(9, 10))):

                def best(cap, t=t, h=h, rows=rows):
                    return min(
                        (u - t * c, x)
                        for x in rows
                        for w, u, c in [x[:3]]
                        if w <= h and count(x) <= cap
                    )

                b, x = best(k)
                a, y = best(20)
                if a < b:
                    strict.append((b - a, j, h, ix, x, y))
    cost = Counter(v[3] for v in strict)
    exhibit = []
    for j, t0 in enumerate([0, "1/2", "9/10"]):
        group = [q for q in strict if q[3] == j]
        if group:
            gain, i, h, _, x, y = max(group)
            s, m = names[i]
            exhibit.append(
                {
                    "amplitude": t0,
                    "modulus": m,
                    "cap": h,
                    "gain": str(gain / 20 if isinstance(gain, Q) else Q(gain, 20)),
                    "minimum": [*x[:3], receipt(s, m, x)],
                    "free": [*y[:3], receipt(s, m, y)],
                }
            )
    menu = {}
    witness = []
    codes = {}
    graph_by_seq = {s: se.graph(s)[1] for s in indices}
    for m in [0, *se.FEATURES]:
        options = {s: d[m] for s, d in indices.items() if m in d}
        if not options:
            menu[m] = [0, None, []]
            continue
        xs = front((*row, s) for s, j in options.items() for row in records[j][2])
        some = min(records[j][0] for j in options.values())
        menu[m] = [len(options), some, compact(xs)]
        for h, lines in xs.items():
            for t, (*x, s) in lines:
                key = tuple(x)
                s2 = se.labelled(s, x[3])
                ident = (s2, key)
                if ident not in codes:
                    codes[ident] = len(codes)
                    witness.append(receipt(s, m, x))
                else:
                    # Same physical transmission and same code. Check compatibility
                    # with this measurement separately.
                    w, _ = se.graph(s)
                    assert (
                        se.contract(
                            graph_by_seq[s], [u % m for u in w] if m else se.MESSAGES
                        )
                        in cases
                    )
                    se.check(list(cases)[indices[s][m]], x)
                menu[m].append([h, t, codes[ident]])
    profiles = {}
    assignment = []
    for row in details:
        profile = profiles.setdefault(str(row), len(profiles))
        assignment.append(profile)
    unique = [None] * len(profiles)
    for k, j in enumerate(assignment):
        unique[j] = details[k]
    return {
        "graph_count": len(records),
        "subgraphs": sum(v for _, v, _ in records),
        "ordered_colourings": dict(sorted(hist.items())),
        "minimum_colours": dict(sorted(shapes.items())),
        "strict_counts": dict(sorted(cost.items())),
        "strict": exhibit,
        "menu": menu,
        "witnesses": witness,
        "profiles": unique,
        "by_schedule": {
            s: [assignment[d[m]] if m in d else -1 for m in [0, *se.FEATURES]]
            for s, d in indices.items()
        },
    }


def run(times, inputs):
    cases, indices, edges = se.family()
    with TemporaryDirectory() as d:
        path = Path(d) / "prefixes"
        st = perf_counter()
        check_output(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", path]
        )
        data = se.native_input(cases)
        times["build_and_serialize"] = perf_counter() - st
        st = perf_counter()
        txt = check_output([path], input=data)
        times["optimize"] = perf_counter() - st
    records = summarize(cases, indices, txt.decode())
    return {
        "widths": se.WIDTHS,
        "moduli": [0, *se.FEATURES],
        "schedule_count": len(indices),
        "edge_count": dict(sorted(edges.items())),
        "labels": {k: "".join(map(str, v)) for k, v in sorted(se.relabel().items())},
        "input": sha256(data).hexdigest(),
        "solutions": sha256(txt).hexdigest(),
        **records,
    }
