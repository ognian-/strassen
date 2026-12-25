"""Classify all attaining measurements under a signed primitive perturbation."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..liv_pilot.codes import proper_tail
from . import _sender as se


def tail(w, g, m, short):
    cells = {u: (w[u] % m if m else u) for u in w}
    if not proper_tail(g, cells, short):
        return None
    h = {}
    for u in se.MESSAGES:
        if u not in short:
            h.setdefault(cells[u], set()).update(cells[v] for v in g[u] - short)
    colours = {}
    for i in h:
        if i not in colours:
            stack = [i]
            colours[i] = 0
            while stack:
                a = stack.pop()
                for b in sorted(h[a]):
                    if b not in colours:
                        colours[b] = 1 - colours[a]
                        stack.append(b)
                    assert colours[b] != colours[a]
    code = tuple(0 if i in short else colours[cells[i]] + 1 for i in se.MESSAGES)
    assert all(
        code[j] != code[se.MESSAGES.index(v)]
        for j, u in enumerate(se.MESSAGES)
        for v in g[u]
    )
    return "".join(map(str, code))


def verify(txt):
    *lines, last = txt.splitlines()
    num, nines, tens, tri = map(int, last.split())
    assert num == tri == 601492 and tens == 94
    ten = []
    stats = Counter()
    channels = {}
    candidates = {}
    for line in lines:
        s, k, b = line.split()
        if s not in channels:
            channels[s] = se.channel(s)
        w, _, g = channels[s]
        mask = int(k)
        short = frozenset(v for j, v in enumerate(se.MESSAGES) if mask >> j & 1)
        assert not any(short & g[u] for u in short)
        proper = tail(w, g, 0, short)
        assert bool(proper) == bool(int(b))
        v = [sum(row[j] for j in range(20) if mask >> j & 1) for row in se.TRADES]
        best = max(map(abs, v))
        i = next(i for i, d in enumerate(v) if abs(d) == best)
        t = (i + 1) * (-1 if v[i] < 0 else 1)
        stats[len(short), best, int(b)] += 1
        if len(short) == 10:
            assert best <= 2 and (not proper or best == 0)
            ten.append([s, mask, best, int(b)])
        else:
            assert len(short) == 9 and proper
        if proper and (len(short) == 10 or best == 4):
            actual = se.labelled(s, t)
            words, rows, G = se.channel(actual)
            rot = se.relabel()[t]
            A = {sum(1 << rot[j] for j in range(6) if u >> j & 1) for u in short}
            assert (
                sum(se.trade(se.PROBE)[j] for j, u in enumerate(se.MESSAGES) if u in A)
                == best
            )
            candidates[s, mask] = len(short), actual, words, rows, G, A

    assert len(ten) == tens
    menu = {}
    shared = {}
    for m in sorted(set(se.FEATURES) | set(range(34))):
        data = []
        ten_here = {}
        fixed = {}
        for n in (10, 9):
            count = 0
            seq = set()
            first = None
            for (s, k), (size, v, w, rows, g, A) in candidates.items():
                if n != size:
                    continue
                code = tail(w, g, m, A)
                if code is None:
                    continue
                count += 1
                seq.add(s)
                if n == 10:
                    ten_here[s] = k
                elif s in ten_here:
                    # Re-evaluate the three codes on a single, physical schedule.
                    w0, _, _ = se.channel(s)
                    mask = ten_here[s]
                    rot = se.relabel()[
                        next(t for t in se.relabel() if se.labelled(s, t) == v)
                    ]
                    assert all(
                        w[sum(1 << rot[j] for j in range(6) if u >> j & 1)] == w0[u]
                        for u in w
                    )
                    B = {
                        sum(1 << rot[j] for j in range(6) if u >> j & 1)
                        for i, u in enumerate(se.MESSAGES)
                        if mask >> i & 1
                    }
                    opposite = tail(w, g, m, {63 - u for u in A})
                    center = tail(w, g, m, B)
                    assert opposite and center
                    fixed.setdefault(s, [v, center, code, opposite])

                if first is None:
                    classes = dict(zip(se.MESSAGES, code, strict=True))
                    assert all(
                        len({classes[u] for u in row}) == len(row)
                        for row in rows.values()
                    )
                    first = [s, k, v, code, max(map(len, rows.values()))]
            data.append([count, len(seq), first])
        menu[m] = data
        if fixed:
            shared[m] = fixed
    return {
        "same_physical": min(m for m in shared if m),
        "joint": {m: shared[m] for m in (0, 20, 28, 33)},
        "schedules": num,
        "triangles": tri,
        "independent_sizes": [nines, tens],
        "short_records": len(lines),
        "breakdown": [[*k, h] for k, h in sorted(stats.items())],
        "tens": ten,
        "moduli": menu,
        "first": [min(m for m, a in menu.items() if m and a[j][0]) for j in range(2)],
        "first_both": min(m for m, a in menu.items() if m and all(r[0] for r in a)),
    }


def run(times, inputs):
    with TemporaryDirectory() as d:
        path = Path(d) / "short"
        check_output(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", path]
        )
        st = perf_counter()
        txt = check_output([path])
        times["all_schedules"] = perf_counter() - st
    return {"digest": sha256(txt).hexdigest(), **verify(txt.decode())}
