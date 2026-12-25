"""Price labelled characters and positional jets on the actual source words."""

import json
from collections import Counter
from itertools import combinations
from math import comb

from . import _sender as se
from .shortclasses import tail
from .splices import insert, remove


def pos(x, n, a):
    return [
        sum(comb(i, j) * a ** (i - j) for i in range(j, n) if x >> i & 1)
        for j in range(n)
    ]


def shifted(P, s, a):
    return [
        sum(comb(s, k) * a ** (s - k) * P[i - k] for k in range(min(i, s) + 1))
        for i in range(len(P))
    ]


def replay(W):
    n = 11
    trials = 0
    for v in W:
        for a in (1, -1):
            for j in range(n + 1):
                low, high = v % 2**j, v >> j
                q = pos(low, n + 1, a)
                for x in (0, 1):
                    h = shifted(pos(2 * high + x, n + 1, a), j, a)
                    w = insert(v, j, x)
                    assert [u + v0 for u, v0 in zip(q, h, strict=True)] == pos(
                        w, n + 1, a
                    )
                    trials += 1
                if j < n:
                    h = shifted(pos(high // 2, n + 1, a), j, a)
                    assert [u + v0 for u, v0 in zip(q, h, strict=True)] == pos(
                        remove(v, j), n + 1, a
                    )
                    trials += 1
    return trials


def linear():
    # Weight is odd. Complementing a character's support just flips its label.
    bank = {0: ()}
    for j in range(1, 32):
        v = sum(((x & j).bit_count() % 2) << i for i, x in enumerate(se.MESSAGES))
        bank[j] = (v,)
    levels = [{frozenset([0]): ()}]
    for _ in range(5):
        h = {}
        for B, rep in levels[-1].items():
            for j in range(1, 32):
                u = bank[j][0]
                if u not in B:
                    h.setdefault(B | {q ^ u for q in B}, (*rep, j))
        levels.append(h)
    assert [len(r) for r in levels] == [1, 31, 155, 155, 31, 1]
    return [r for layer in levels for r in layer.values()]


def pools(s):
    W = tuple(se.channel(s)[0].values())
    V = [pos(w, 11, 1) for w in W]
    out = {
        "linear": {
            j: tuple((m & j).bit_count() % 2 for m in se.MESSAGES) for j in range(1, 32)
        }
    }
    for p in (0, 2, 3):
        data = {j: tuple(v[j] % p if p else v[j] for v in V) for j in range(11)}
        out[f"H{p}"] = data
    return out


def measure(s, targets, panel, plans):
    # A proper labelling alone, or a prescribed short set and a bipartite tail.
    _, _, g = se.channel(s)
    J = [{u for i, u in enumerate(se.MESSAGES) if m >> i & 1} for m in targets]
    pairs = [
        (i, j)
        for i, j in combinations(range(20), 2)
        if se.MESSAGES[j] in g[se.MESSAGES[i]]
        or any((m >> i ^ m >> j) & 1 for m in targets)
    ]
    miss = {
        j: sum((v[a] == v[b]) << k for k, (a, b) in enumerate(pairs))
        for j, v in panel.items()
    }
    bound = (1 << len(pairs)) - 1
    best = None
    for addresses in plans:
        if best and len(addresses) > best[0]:
            break
        wrong = bound
        for j in addresses:
            wrong &= miss[j]
        if wrong:
            continue
        profiles = {}
        values = {}
        for i, u in enumerate(se.MESSAGES):
            y = tuple(panel[j][i] for j in addresses)
            values[u] = profiles.setdefault(y, len(profiles))
        labels = [tail(values, g, 21, short) for short in J]
        if not all(labels):
            continue
        test = [
            len(addresses),
            max(addresses, default=0),
            len(profiles),
            addresses,
            labels,
        ]
        if not best or test < best:
            best = test
    assert best
    return best


def run(times, inputs):
    log = []
    profiles = {}
    for s, k, n, *_ in json.loads((inputs / "sourcebits.json").read_text())[
        "obstructions"
    ]:
        profiles.setdefault(s, {}).setdefault(n, []).append(k)
    P = linear()
    H = [row for h in range(12) for row in combinations(range(11), h)]
    stats = Counter()
    schedules = se.schedules()
    for s in sorted(set(schedules) | set(profiles)):
        queries = []
        if s in schedules:
            queries.append(("edge", []))
        C = profiles.get(s, {})
        if 10 in C:
            queries.append(("center", C[10]))
        for z in C.get(9, []):
            queries.append(("shift", [z]))
        if 9 in C:
            assert len(C[9]) == 2
            queries.append(("either", C[9]))
            if 10 in C:
                queries.append(("all", C[10] + C[9]))
        for name, cuts in queries:
            out = []
            for key, bank in pools(s).items():
                row = measure(s, cuts, bank, P if key == "linear" else H)
                out.append(row)
                stats[name, key, row[0]] += 1
            log.append([s, name, cuts, out])
    return {
        "modes": ["linear", "H0", "H2", "H3"],
        "counts": [[*k, c] for k, c in sorted(stats.items())],
        "menu": log,
        "edits": replay(se.channel(se.PILOT)[0].values()),
    }
