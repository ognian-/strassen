"""Exact adaptive transcripts and independent full-transcript replay."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftythree.queries import outcome, relations
from ..fortyseven.common import get


def prepare(V, cap, kind, forced=False):
    D = {x: outcome(R, cap, kind) for w, x, R in V}
    L = sorted(set.union(*D.values()))
    U = {j: {x for x in D if j in D[x]} for j in L}
    A = [
        j for j in L if not any(U[j] < v or (U[j] == v and k < j) for k, v in U.items())
    ]
    B = [j for j in L if {j} in D.values()]
    if forced:
        A = B
    G = sorted(
        [(x, sum(1 << j for j, v in enumerate(A) if v in r)) for x, r in D.items()],
        key=lambda z: (z[1], z[0]),
    )
    assert all(v for x, v in G)
    return A, B, G


def verify(G, nodes, lie):
    Q = {j: set() for j in range(len(nodes))}
    paths = Counter()
    repeated = 0
    used = Counter()
    for x, label in G:

        def walk(when, x=x, label=label):
            i = t = mark = 0
            dup = 0
            while nodes[i][0] >= 0:
                k, b, c = nodes[i]
                t += 1
                dup += int(bool(mark >> k & 1))
                mark |= 1 << k
                i = c if bool(x >> k & 1) != (t == when) else b
            a = nodes[i][1]
            assert label >> a & 1
            Q[i].add(label)
            paths[int(when > 0), t] += 1
            used[a] += 1
            return t, dup

        length, dup = walk(-1)
        repeated += dup
        if lie:
            for t in range(length):
                repeated += walk(t + 1)[1]
    margins = Counter()
    for j, (k, a, _) in enumerate(nodes):
        if k != -1:
            continue
        assert Q[j]
        p = (1 << 64) - 1
        for v in Q[j]:
            p &= v
        assert p >> a & 1
        margins[p.bit_count()] += 1
    return [
        sorted(paths.items()),
        sorted(used.items()),
        repeated,
        sorted(margins.items()),
    ]


def build(exe):
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            "-Wall",
            "-Wextra",
            Path(__file__).with_name("askdates.cpp"),
            "-o",
            exe,
        ]
    )


def price(exe, G, n, errors, once, start=0, stop=24, width=28):
    s = [
        f"{len(G)} {n} {width} {errors} {start} {stop} {int(once)}",
        *[f"{x} {b}" for x, b in G],
    ]
    M = [
        list(map(int, t.split()))
        for t in check_output([exe], input="\n".join(s), text=True).splitlines()
    ]
    stats = [r for r in M if len(r) == 4]
    nodes = M[len(stats) :]
    if not nodes:
        return [stats, None]
    Q = verify(G, nodes, errors)
    assert max(t[1] for t, v in Q[0]) == stats[-1][0]
    assert not once or Q[2] == 0
    return [stats, nodes, Q]


def run(times, inputs, shape, kinds, cap=(0, 1), both=True):
    V = next(X for S, T, X in get("reassign", inputs) if S == shape)
    assert all(x == relations(w) and R[0][1] for w, x, R in V)
    reports = []
    with TemporaryDirectory() as d:
        path = Path(d) / "ask"
        build(path)
        for k in kinds:
            t = perf_counter()
            A, B, G = prepare(V, cap, k)
            honest = price(path, G, len(A), 0, False)
            h = honest[0][-1][0]
            Q = [honest]
            if both:
                noisy = price(path, G, len(A), 1, False, h + 1)
                Q.append(noisy)
                if noisy[2][2]:
                    bound = noisy[0][-1][0]
                    Q.append(price(path, G, len(A), 1, True, bound, bound))
            reports.append([k, A, B, Q])
            times[k] = perf_counter() - t
    return reports
