"""Truth-table moment sufficiency on three complete component sizes."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from .raykeys import antisym, moments, r
from .raywalk import quote


def table(k, j):
    E = r.energy("A" * k)
    F = r.energy("B" * k)
    n = len(E)
    rows = []
    where = []
    for i in range(n // 7):
        a, b = ((7 * i + v + j) % n for v in (3, 4))
        v, w = E[b] - E[a], F[b] - F[a]
        sites = {x // 4 for x in (a, b) if E[x] != F[x]}
        if v == w:
            assert not sites
            src = 0
        else:
            assert len(sites) == 1
            g = sites.pop()
            assert g not in where
            src = len(where)
            where.append(g)
        rows.append((src, v, w))
    assert 2 * len(where) <= k
    return where, rows


def request(k, j):
    W, R = table(k, j)
    return f"{len(R)} {len(W)}\n" + "".join(f"{p} {a} {b}\n" for p, a, b in R)


def history(k, j, x):
    W, R = table(k, j)
    fixed = {w for i, w in enumerate(W) if x >> i & 1}
    rest = sorted(set(range(k)) - set(W))
    fixed.update(rest[: k // 2 - len(fixed)])
    w = "".join("B" if i in fixed else "A" for i in range(k))
    assert w.count("B") == k // 2 and r.sequence(w, j) == [
        b if x >> p & 1 else a for p, a, b in R
    ]
    return w


def normalized(w, j):
    v = r.sequence(w, j)
    h = sum(v)
    t = r.trace(v)
    return t if len(v) == 7 else {2 * i - h: z for i, z in t.items()}


def build(h):
    exe = Path(h) / "profiles"
    check_call(
        [
            "g++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-O3",
            Path(__file__).with_name("_moments.cpp"),
            "-o",
            exe,
        ]
    )
    return exe


def example(k, j, x, y, i):
    a, b = [history(k, j, z) for z in (x, y)]
    T, U = [normalized(w, j) for w in (a, b)]
    C, D = antisym(T), antisym(U)
    L, R = moments(C, 8), moments(D, 8)
    assert L[1:3] == R[1:3]
    if i == 0:
        assert L[0] != R[0]
    else:
        assert C != D
    v = next((d for d, (l, h) in enumerate(zip(L, R, strict=True)) if l != h), None)
    if i == 2 or i >= 6:
        assert L[0] == R[0]
    LL, RR = r.local(T), r.local(U)
    if i in (3, 6):
        assert r.sign(C[-1][1] if C else 0) != r.sign(D[-1][1] if D else 0)
    if i in (4, 7):
        assert LL[4] != RR[4]
    if i in (5, 8):
        assert bool(C) != bool(D)
    return [
        [a, b],
        (2 * v + 1 if v is not None else None),
        L,
        R,
        LL,
        RR,
        quote([(a, 0), (b, 1)]),
    ]


def direct(k, j):
    groups = defaultdict(list)
    for x in range(1 << len(table(k, j)[0])):
        w = history(k, j, x)
        T = normalized(w, j)
        D = tuple(antisym(T))
        u, v, t = moments(D, 3)
        ends = (r.sign(D[-1][1]) if D else 0, r.local(T)[4], not D)
        groups[v, t].append((u, D, ends))
    counts = [0] * 9
    for G in groups.values():
        sub = defaultdict(list)
        for u, D, z in G:
            sub[u].append((u, D, z))
        counts[0] += len(sub) > 1
        counts[1] += len({D for _, D, z in G}) > 1
        counts[2] += any(len({D for _, D, z in H}) > 1 for H in sub.values())
        for h in range(3):
            counts[3 + h] += len({z[h] for _, D, z in G}) > 1
            counts[6 + h] += any(len({z[h] for _, D, z in H}) > 1 for H in sub.values())
    return [len(groups), sum(len(G) > 1 for G in groups.values()), counts]


def extract(rows, lines):
    all = []
    for (k, j), line in zip(rows, lines, strict=True):
        ns, ng, nb, *flat = map(int, line.split())
        assert len(flat) == 27 and ns == 1 << len(table(k, j)[0])
        counts = flat[::3]
        if k == 12 or (k == 26 and j == 0):
            assert [ng, nb, counts] == direct(k, j)
        tests = {}
        for i, c in enumerate(counts):
            if c:
                x, y = flat[3 * i + 1 : 3 * i + 3]
                tests[i] = example(k, j, x, y, i)
        all.append([k, j, ns, ng, nb, counts, tests])
    return all


def run(times, inputs):
    rows = [(k, j) for k in (12, 26, 40) for j in range(7)]
    with TemporaryDirectory() as h:
        exe = build(h)
        data = "".join(request(*row) for row in rows)
        lines = check_output([exe], text=True, input=data).splitlines()
    return extract(rows, lines)
