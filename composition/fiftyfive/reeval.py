"""One more edit on the complete exterior table. One repeated gate across a tree."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, pairwise

import numpy as np

from ..fiftyfour._boxes import (
    ALL,
    AXES,
    DELTA,
    NAMES,
    OBS,
    SIZE,
    arrays,
    codes,
    exterior,
    mismatch,
    partition,
    veto,
)
from ..fiftyfour._chart import nodes, optimum, parts
from ..fiftyfour.exteriors import schemes
from ..liv_pilot.edits import read


def histories():
    from ..jones_degree import ORIGINAL

    supports = [set(map(str, q.free_symbols)) for q in ORIGINAL]
    env = arrays()
    from pathlib import Path
    from string import ascii_lowercase
    from subprocess import check_call, check_output
    from tempfile import TemporaryDirectory

    words = []
    for h in range(4):
        for word in combinations_with_replacement(NAMES, h):
            if any(a[0] == b[0] and a != b for a, b in pairwise(word)):
                continue
            if h > 1 and not any({k[0] for k in word} <= z for z in supports):
                continue
            words.append(word)
    model = [
        " ".join(
            str(int(v[i]) if isinstance(v, np.ndarray) else v)
            for v in [env[k] for k in ascii_lowercase]
        )
        for i in range(SIZE)
    ]
    raw = [
        str(len(w))
        + " "
        + " ".join(str(ord(k[0]) - 97) + " " + str(DELTA[k][1]) for k in w)
        for w in words
    ]
    spec = "\n".join([f"{SIZE} {len(words)}", *model, *raw]) + "\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "classes"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_reeval.cpp"),
                "-o",
                path,
            ]
        )
        raw = check_output([path], input=spec.encode())
    code = [np.zeros(SIZE, dtype=np.int32)] * 3
    count = [1] * 3
    witness = [[] for _ in OBS]
    states = np.frombuffer(raw, np.int32).reshape(-1, SIZE + 3)
    rows = []
    for h in range(4):
        for y in states:
            i, j, n = map(int, y[:3])
            if len(words[i]) != h:
                continue
            assert n > count[j] and n == max(y[3:]) + 1
            count[j] = n
            code[j] = y[3:]
            witness[j].append((words[i], code[j]))
        rows.append([sum(len(w) == h for w in words), count.copy()])
    assert [r[1] for r in rows[:3]] == [
        [58, 145, 2727],
        [879, 960, 10368],
        [1329, 1914, 10368],
    ]
    return env, code, witness, rows


def plans(W):
    """Minimum peak with j<=1 repeated gates, earliest feasible tree at the cap."""
    BIG = 10**6

    @cache
    def cost(s, k):
        top = BIG
        for extra in range(k + 1):
            cap = W[s][extra][0] if s != ALL else extra * BIG
            if cap >= top:
                continue
            if not parts(s):
                top = min(top, cap)
                continue
            for x, y in parts(s):
                for i in range(k - extra + 1):
                    top = min(top, max(cap, cost(x, i), cost(y, k - extra - i)))
        return top

    def tally(B):
        @cache
        def rec(s, k):
            total = 0
            example = None
            for extra in range(k + 1):
                c, gates = W[s][extra] if s != ALL else (extra * BIG, [-1])
                if c > B:
                    continue
                row = [] if not extra else [[s, gates[0]]]
                if not parts(s):
                    if k == extra:
                        total += 1
                        if example is None:
                            example = [s, row]
                    continue
                for a, b in parts(s):
                    for i in range(k - extra + 1):
                        A, U = rec(a, i)
                        C, V = rec(b, k - extra - i)
                        if A * C:
                            total += A * C
                            if example is None:
                                example = [[U[0], V[0]], U[1] + V[1] + row]
            return total, example

        return rec(ALL, 0), rec(ALL, 1)

    out = []
    for k in range(2):
        peak = cost(ALL, k)
        if peak >= BIG:
            out.append(None)
            continue
        row = tally(peak)
        n = sum(x[0] for x in row[: k + 1])
        tree, change = next(x[1] for x in row[: k + 1] if x[0])
        assert len(change) <= k
        assert max(W[s][int(s in dict(change))][0] for s in nodes(tree)[:-1]) == peak
        out.append([peak, n, tree, change])
    return out


def evaluate(cfg, env, target, wits):
    G, R, A = cfg
    y = G.run(env)
    live = 0
    for j in R + A:
        live |= G.support[j]
    su = {}
    users = {}
    width = {}
    for i, (op, *arg) in enumerate(G.nodes):
        if not live >> i & 1:
            continue
        users[i] = set()
        if op == "load":
            z = arg[0]
            su[i] = 1 << AXES.index(z) if isinstance(z, str) and z in AXES else 0
        else:
            p, q = arg
            su[i] = su[p] | su[q]
            users[p].add(i)
            users[q].add(i)
        if su[i]:
            a = np.abs(y[i])
            assert np.max(a) < 1 << 60
            width[i] = 2 + np.searchsorted(1 << np.arange(1, 61), a, side="right")
    original = read(env)
    for i, q in zip(R, original, strict=True):
        assert np.all(y[i] == q)
    reports = []
    rejects = Counter()
    examples = {}
    for S in range(1, ALL):
        owned = {i for i in width if not su[i] & ~S}
        links = {i for i in owned if i in R or users[i] - owned}
        J = exterior(S)[:, 0]
        record = []
        best = [[(10**6, []) for _ in range(2)] for j in range(4)]
        for omit in [-1, *sorted(links)]:
            if omit == -1:
                pins = links
            else:
                op, *ab = G.nodes[omit]
                if op == "load":
                    continue
                pins = (links - {omit}) | {j for j in ab if su[j]}
                assert pins <= owned
                a, b = (y[i] for i in ab)
                assert np.all(
                    y[omit] == (a * b if op == "*" else a + b if op == "+" else a - b)
                )
            size = int(np.max(sum(width[t] for t in pins)))
            col = codes(np.stack([y[i][J] for i in sorted(pins)], axis=1))
            fits = [True]
            for j, k in enumerate(OBS):
                pair = mismatch(col, target[S][j])
                fits.append(pair is None)
                if pair:
                    typ = (int(omit >= 0), k)
                    rejects[typ] += 1
                    if typ not in examples:
                        examples[typ] = [S, omit, *veto(S, pair, wits[j], k, env)]
            for j, match in enumerate(fits):
                if not match:
                    continue
                L = best[j]
                a = int(omit >= 0)
                if size < L[a][0]:
                    L[a] = size, [omit]
                elif size == L[a][0]:
                    L[a][1].append(omit)
            record.append(
                [
                    omit,
                    size,
                    int(col.max()) + 1,
                    sum(1 << j for j, ok in enumerate(fits) if ok),
                ]
            )
        reports.append((best, record))
    menus = []
    for k in range(4):
        weights = {s: m[k] for s, (m, _) in enumerate(reports, 1)}
        menus.append(plans(weights))
    return {
        "plans": menus,
        "rejects": sorted(rejects.items()),
        "examples": sorted(examples.items()),
        "options": sum(len(z) for _, z in reports),
        "regions": [z for _, z in reports],
    }


def run(times, inputs):
    env, code, witness, rows = histories()
    target = {s: [partition(s, u) for u in code] for s in range(1, ALL)}
    size = {s: [int(p.max()) + 1 for p in v] for s, v in target.items()}
    minima = [
        optimum(ALL, {s: (n[j] - 1).bit_length() for s, n in size.items()})
        for j in range(3)
    ]
    result = {name: evaluate(cfg, env, target, witness) for name, cfg in schemes()}
    assert len(result) == 20
    # Keep every achieving route. Region detail on both quadratic programs.
    for name, row in result.items():
        if name not in ("D2", "quadratic"):
            del row["regions"]
    return {
        "histories": rows,
        "class_counts": list(size.values()),
        "class_optima": minima,
        "programs": result,
    }
