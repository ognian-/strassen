"""Public names, physically shortest prefixes and priority prices."""

from itertools import permutations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._prioritysets import build, joins, project, words
from ..fiftyfour.common import past
from ..fiftyfour.priorityclauses import expand
from ..fiftythree._priority import assemble, prefixes, swapcount


def precompute(mode, data):
    _, _, _, A, P, _, V = assemble()
    L = [[swapcount(a, p)[0] for p in P] for a in A]
    _, _, alphabet, E, indices = project(data, mode)
    vec = []
    for i, l in zip(indices, alphabet):
        o, flag = divmod(l, len(data["marks"]))
        m = (
            next(x for x in data["marks"][flag] if x not in (1, 9))
            if mode not in ("seed", "none")
            else 2
        )
        vec.append((E[i], o, flag, m))
    return E, vec, V, L


def scan(exe, join, problem, labels, baseline=None):
    E, vec, V, L = problem
    active = {e: set() for e in E}
    for e, o, flag, m in vec:
        if m in labels:
            active[e].add(o)
    U = [e for e in E if active[e]]
    _, T = joins(join, U)
    weights = [
        [min(v[i] for i, o in enumerate(V) if o in active[e]) for e in U] for v in L[:6]
    ]
    rows = check_output(
        [exe],
        input=words([*T.shape, int(len(labels) == 2)]) + T.tobytes() + words(weights),
    )
    lines = [tuple(map(int, t.split())) for t in rows.splitlines()]
    stats, F = lines[:6], lines[6:]
    if not F:
        return U, weights, stats, None
    # Compare every assignment to all prefix minima.
    costs = np.asarray(weights)
    Y = np.asarray(F)
    q = np.asarray([r[1] for r in stats] if baseline is None else baseline)
    best = 100
    first = 100
    path = None
    for p in permutations(range(6)):
        v = costs[np.arange(6), Y[:, p]].cumsum(axis=1)
        first = min(first, int(v[:, 0].min()))
        best = min(best, int(v[:, -1].min()))
        regret = (v - q).max(axis=1)
        idx = int(regret.argmin())
        a = (int(regret[idx]), v[idx].tolist(), Y[idx, list(p)].tolist())
        if path is None or a < path:
            path = a
    return U, weights, stats, [first, best, path]


def floor(exe, join, problem):
    E, vec, V, L = problem
    active = {e: set() for e in E}
    for e, o, flag, m in vec:
        active[e].add(o)
    _, T = joins(join, E)
    weights = [
        [min(v[i] for i, o in enumerate(V) if o in active[e]) for e in E] for v in L[:6]
    ]
    rows = check_output(
        [exe], input=words([*T.shape, 2]) + T.tobytes() + words(weights)
    )
    return [tuple(map(int, t.split())) for t in rows.splitlines()]


def closure(entries):
    G, B, _, _, _, K, _ = assemble()
    V = {v: i for i, v in enumerate(G)}
    rows = [sum(1 << V[x] for x in G[v]) for v in G]
    n = len(rows)

    def agenda(order, mark):
        def key(v):
            return (*[v[0] != m for m in mark], v[0])

        return [V[v] for j in K[order] for v in sorted(B[j], key=key)]

    orders = [agenda(o, m) for o, m in entries]
    while True:
        old = rows.copy()
        for seq in orders:
            free = (1 << n) - 1
            for i in reversed(seq):
                free ^= 1 << i
                neighbors = free & rows[i]
                todo = neighbors
                while todo:
                    p = todo & -todo
                    rows[p.bit_length() - 1] |= neighbors ^ p
                    todo ^= p
        if rows == old:
            return sum(r.bit_count() for r in rows) // 2


def physical(mode, data, record):
    _, _, _, A, P, _, V = assemble()
    available = {(s, p[1][0]) for s, v in prefixes() for p in v}
    assert len(available) == 36
    total = 0
    code = []
    for j, (raw, flag) in enumerate(record):
        m = data["marks"][flag]
        middle = next((x for x in m if x not in (1, 9)), 2)
        seed = 9 if 9 in m else 1
        assert (seed, middle) in available
        a = list(A[j % 9])
        b = P[raw]
        moves = []
        for i, k in enumerate(b):
            h = a.index(k)
            while h > i:
                a[h], a[h - 1] = a[h - 1], a[h]
                moves.append(h - 1)
                h -= 1
        assert len(moves) == swapcount(A[j % 9], P[raw])[0]
        total += len(moves)
        code.append([raw, V[raw], list(m), seed, middle, moves, total])
    return code


def mask_price(mode, data, problem, t):
    _, vec, V, L = problem
    tests = past(54, "essentialslots")["modes"][mode]["example"][-1]
    d = len(tests)
    options = {}
    indices = {}
    for i, o in enumerate(V):
        indices.setdefault(o, []).append(i)
    for e, o, h, _ in vec:
        hits = [k for k, x in enumerate(tests) if (e >> x) & 1]
        if len(hits) <= 1:
            options.setdefault(hits[0] if hits else -1, []).extend(
                (i, h) for i in indices[o]
            )
    assert len(options) == d + 1
    # Fixed order of the nine public positions. Assign private tests or filler.
    table = {(0,) * d: (0, ())}
    bills = []
    for price in L:
        column = {
            label: min((price[i], i, h) for i, h in G) for label, G in options.items()
        }
        bills.append([column[k][0] for k in range(-1, d)])
        W = {}
        for q, (cost, code) in table.items():
            for k, (b, i, h) in column.items():
                if k >= 0 and q[k] == t:
                    continue
                new = tuple(x + int(j == k) for j, x in enumerate(q))
                pair = (cost + b, code + ((k, i, h),))
                if new not in W or pair < W[new]:
                    W[new] = pair
        table = W
    amount = min(9, t * d)
    p, path = min(z for q, z in table.items() if sum(q) == amount)
    code = physical(mode, data, [(i, h) for k, i, h in path])
    assert code[-1][-1] == p
    return {
        "withdrawals": t,
        "active": amount,
        "tests": tests,
        "costs": bills,
        "assignment": [k for k, i, h in path],
        "path": code,
    }


def represent(problem, U, labels, selected):
    _, vec, V, L = problem
    out = []
    for j, x in enumerate(selected):
        _, i, h = min(
            (L[j][i], i, flag)
            for e, o, flag, m in vec
            if e == U[x] and m in labels
            for i, k in enumerate(V)
            if k == o
        )
        out.append((i, h))
    return out


def run(times, inputs):
    data = past(54, "priorityclauses")
    data["masks"] = [expand(p, len(data["marks"])) for p in data.pop("parts")]
    results = {}
    with TemporaryDirectory() as b, build("joinflags") as join:
        exe = Path(b) / "run"
        check_call(
            [
                "g++",
                "-O2",
                "-std=c++20",
                Path(__file__).with_name("_privatepath.cpp"),
                "-o",
                exe,
            ]
        )
        for mode in ("none", "seed", "mid", "recent", "first"):
            problem = precompute(mode, data)
            item = {"named": [mask_price(mode, data, problem, t) for t in (1, 2)]}
            results[mode] = item
            if mode not in ("recent", "first"):
                continue
            bounds = floor(exe, join, problem)
            item["lower"] = bounds
            minima = None
            for labels in [(2, 4), (2, 53), (2, 4, 5, 6, 7, 8)]:
                U, _, stats, report = scan(
                    exe, join, problem, labels, minima if len(labels) > 2 else None
                )
                if labels == (2, 4):
                    minima = [r[1] for r in stats]
                    minima[2:5] = [x[1] for x in bounds]
                    item["minima"] = minima
                    for row in bounds:
                        if len(row) > 2:
                            seq = represent(problem, problem[0], range(60), row[2:])
                            proof = physical(mode, data, seq)
                            assert proof[-1][-1] == row[1]
                            item["five"] = proof
                if labels == (2, 53):
                    assert report is None
                if len(labels) > 2:
                    old = past(54, "essentialslots")["modes"][mode]["search"][-1]
                    assert stats[-1][0] == old[1] and report[1] == minima[-1]
                row = {"labels": labels, "sets": [x[0] for x in stats]}
                if len(labels) == 2:
                    row["minima"] = [x[1] if x[0] else None for x in stats]
                if report:
                    first, best, (regret, prices, sel) = report
                    path = physical(mode, data, represent(problem, U, labels, sel))
                    assert [r[-1] for r in path] == prices
                    row.update(
                        first=first,
                        best=best,
                        regret=regret,
                        path=path,
                        closure=closure([(r[1], r[2]) for r in path]),
                    )
                item.setdefault("priced", []).append(row)
    _, _, _, A, P, _K, V = assemble()
    raw = [96, 97, 96, 97, 102, 103, 104, 104, 93]
    assert sum(swapcount(a, P[j])[0] for a, j in zip(A, raw)) == 5
    control = [
        closure([(V[j], [53 if i == k else 2]) for i, j in enumerate(raw)])
        for k in (8, 0)
    ]
    assert control == [33106, 33124]
    return {"families": results, "control": control}
