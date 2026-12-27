"""One optimal directory, two sequential appends, no rewriting old codewords."""

import ctypes
from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._bookupdate import union
from ..fiftyfour.bookupdate import (
    Group,
    N,
    best_rows,
    book,
    decode,
    gamma,
    pack,
    pieces,
    receipt,
)


def curves(lib, g):
    n = g.sites[-1] - g.start + 2
    active = np.array([g.active >> i & 1 for i in range(n)], np.int32)
    assert not active[0] and not active[-1]
    out = np.empty((n + 1, n + 1, 4 * n + 1), np.int32)
    lib.scores(n, ctypes.c_void_p(active.ctypes.data), ctypes.c_void_p(out.ctypes.data))
    assert int(out[n, n].max()) == g.score and out[n, n, g.load] == g.score
    # Loss above 36 cannot tie with an old solution even with both rewards.
    ok = np.flatnonzero(out[n, n] >= g.score - 36)
    return [
        [{int(j) - g.load: int(row[j]) - g.score for j in ok} for row in slab]
        for slab in out
    ]


def add(left, right):
    out = {}
    for i, x in left.items():
        for j, y in right.items():
            n = x + y
            if n >= -36 and n > out.get(i + j, -1000):
                out[i + j] = n
    return out


def best(c, d):
    v = max(x + d[-i] for i, x in c.items() if -i in d)
    assert v % 6 == 0
    return v // 6


def profiles(g):
    n = g.sites[-1] - g.start + 2
    full = (1 << len(g.plans)) - 1
    V = []
    for j in range(n):
        X = [bytearray((len(g.plans) + 7) // 8) for _ in range(4)]
        for t, z in enumerate(g.plans):
            a = (
                3
                if z >> j & 1
                else 1
                if union(z) >> j & 1
                else 2
                if g.active >> j & 1
                else 0
            )
            X[a][t // 8] |= 1 << (t % 8)
        V.append([int.from_bytes(b, "little") for b in X])
    V.append([full, 0, 0, 0])
    return V


def replay(G, x, y, patch=None):
    code = receipt(G, patch or {})
    cost, W = best_rows(code)

    def word(v):
        if cost[v] == 17:
            return "0" + format(v, "016b")
        t = min(W[v], key=lambda k: (abs(k - v), k))
        return "1" + code[t] + gamma(v - t)

    raw = "".join(word(i) for i in range(N))
    stream = pack(raw)
    target = b"".join(i.to_bytes(2) for i in range(N))
    start = len(raw) // 8
    ans = []
    for k, i in enumerate((x, y), 1):
        m, j = divmod(len(raw), 8)
        rest = format(stream[m], "08b")[:j] if j else ""
        raw += word(i)
        stream = stream[:m] + pack(rest + word(i))
        target += i.to_bytes(2)
        assert stream == pack(raw) and decode(stream, N + k, code) == target
        ans.append([i, word(i), len(raw), len(stream), stream[start:].hex()])
    return ans


def classify(G, lib):
    shapes = {}
    for g in G:
        shapes.setdefault(g.active, []).append(g)
    nwords = sum((h.sites[-1] - h.start + 2) for h in G)
    models = [v[0] for v in shapes.values()]
    counts = [len(v) for v in shapes.values()]
    rows = [curves(lib, g) for g in models]
    sets = [profiles(g) for g in models]
    # One dummy type comprises words never in reach of any active codeword.
    dummy = N - nwords
    counts.append(dummy)
    rows.append([[{0: 0}, {0: 0}], [{0: 0}, {0: 0}]])
    sets.append([[1, 0, 0, 0], [1, 0, 0, 0]])
    D = len(counts)

    @cache
    def aggregate(i, n):
        table = rows[i][-1][-1]
        q = {0: 0}
        for _ in range(n):
            new = add(q, table)
            if new == q:
                break
            q = new
        return q

    @cache
    def outside(i, j=-1):
        q = {0: 0}
        for k, r in enumerate(counts):
            a = r - (i == k) - (j == k)
            assert a >= 0
            q = add(q, aggregate(k, a))
        return q

    def top(m):
        return max(i for i, v in enumerate(m) if v)

    maxima = [[top(z) for z in r] for r in sets]
    singles = [[best(c[-1], outside(i)) for c in t] for i, t in enumerate(rows)]
    failed = sum(
        counts[i]
        for i in range(D)
        for k, v in enumerate(singles[i][:-1])
        if v > maxima[i][k]
    )
    assert failed == 99
    total = Counter()
    status = Counter()
    conditional = Counter()
    local = []
    sample = {}
    for i in range(D):
        mi = len(sets[i]) - 1
        g = models[i] if i < len(models) else None
        full = sets[i][-1][0]
        simple = {
            bits[t]
            for bits, t, x in zip(sets[i][:-1], maxima[i], singles[i], strict=False)
            if x == t
        }
        assert all(
            bits[t] == full or bits[t] in simple
            for bits, t in zip(sets[i][:-1], maxima[i], strict=False)
        )
        events = set()
        for j in range(D):
            for same in [True, False] if i == j else [False]:
                rep = counts[i] * (1 if same else counts[j] - int(i == j))
                if not rep:
                    continue
                other = outside(i) if same else outside(min(i, j), max(i, j))
                for u in range(mi):
                    x = maxima[i][u]
                    X = sets[i][u][x]
                    for v in range(len(sets[j]) - 1):
                        z = (
                            best(rows[i][u][v], other)
                            if same
                            else best(add(rows[i][u][-1], rows[j][v][-1]), other)
                        )
                        y = maxima[j][v]
                        Z = sets[j][v][y]
                        total[(singles[i][u], z)] += rep
                        if singles[i][u] > x:
                            status["first_lost"] += rep
                            continue
                        if same:
                            b = max(t for t, W in enumerate(sets[i][v]) if X & W)
                            A = X & sets[i][v][b]
                            num, den = A.bit_count(), full.bit_count()
                        else:
                            b = y
                            num, den = (
                                X.bit_count() * Z.bit_count(),
                                full.bit_count() * sets[j][-1][0].bit_count(),
                            )
                        assert z >= x + b
                        if z > x + b:
                            status["second_lost"] += rep
                            continue
                        if same:
                            events.add(A)
                            if b < y and A != X:
                                sample.setdefault(
                                    (x, y, b), [g.start + u, g.start + v, num, den]
                                )
                        conditional[(x, y, b)] += rep
                        status["all" if num == den else "some"] += rep
        if not g:
            continue
        # Are the new conditional columns exact intersections of old ones?
        simple.discard(full)
        events.discard(full)

        def intersection(p, full=full, simple=simple):
            ans = full
            for z in simple:
                if z & p == p:
                    ans &= z
            return ans

        extra = [z for z in events if intersection(z) != z]
        assert not extra
        local.append(
            [g.sites[0], counts[i], len(g.plans), len(simple), len(events), len(extra)]
        )
    assert sum(total.values()) == sum(status.values()) == N**2
    return {
        "statuses": dict(status),
        "joint_gain": sorted(total.items()),
        "conditional": sorted(conditional.items()),
        "local": local,
        "strict": sorted(sample.items()),
        "outside": dummy,
    }


def run(times, inputs):
    A = [x for x, _ in book() if x < N]
    G = [Group.make(C) for C in pieces(A)]
    with TemporaryDirectory() as d:
        path = Path(d) / "app.so"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-fPIC",
                "-shared",
                Path(__file__).with_name("_doublebook.cpp"),
                "-o",
                path,
            ]
        )
        lib = ctypes.CDLL(str(path))
        lib.scores.restype = None
        data = classify(G, lib)
    data["files"] = [replay(G, x, y) for x, y in [(3, 3), (4, 7), (0, 0)]]
    g = G[0]
    z = next(
        z
        for z in g.plans
        if z >> (6 - g.start) & 1 and not (union(z) >> (17 - g.start) & 1)
    )
    data["conditional_file"] = [g.coordinates(z), replay(G, 6, 17, {g.sites[0]: z})]
    assert data["conditional_file"][1][1][2] == 1098845 + 14 + 15
    return data
