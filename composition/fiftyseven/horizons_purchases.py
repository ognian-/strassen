"""Capped additive histories, indivisible tolls and the adversarial retirement game."""

from collections import Counter
from functools import cache
from itertools import pairwise, product
from pathlib import Path

import numpy as np

from ..fiftyfive.threepasses import subsets
from ..fiftyfour._licenses import N, physical
from ..fiftysix._cornerread import alphabets, graph
from ..fiftysix.mixedlegs import OFFERS
from ..fiftysix.retained import (
    MODES,
    expand,
    hits,
    letters,
    past,
    private,
    swaps,
    union,
)


def increments(t, w):
    # A,B,C,AC,ABC,X. Pay w on B each time.
    return np.array(
        [
            [
                t * bool(i & 1),
                (t - w) * bool(i & 2),
                t * bool(i & 4),
                t * (i & 5 == 5),
                (t - w) * (i == 7),
                t if i & 1 else (t - w) * bool(i & 2),
            ]
            for i in range(8)
        ],
        dtype=np.int32,
    )


UNIT = np.array(
    [
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 0],
        [0, 0, 0, 1, 0, 0],
        [0, 0, 1, 0, 0, 0],
        [0, 1, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0],
        [1, 0, 1, 0, 0, 0],
        [0, 0, 0, 0, 0, 1],
        [1, 1, 0, 0, 0, 0],
    ],
    dtype=np.int32,
)


def alphabet():
    R, _ = graph(0)
    Z = subsets(R.D, OFFERS[0])
    table = np.stack([Z[0] - v for v in Z], axis=2)
    kinds, idx, freq = np.unique(
        table.reshape(-1, 8), axis=0, return_inverse=True, return_counts=True
    )
    symbols = idx.reshape(N, N + 1)
    assert np.array_equal(kinds, UNIT @ increments(1, 0).T)
    assert not symbols[:, N].any()
    assert not symbols[6].any() and not symbols[:, 6].any() and R.kind[6] == 2
    assert {1, 2, 3, 4, 5, 7} <= set(idx.flatten())
    inventory = np.flatnonzero(R.kind[:N] == 0)
    key1 = np.ix_(inventory, np.r_[inventory, N])
    edges = symbols[key1]
    assert set(edges.ravel()) == {0, 3} and 2 in inventory
    assert not symbols[2, inventory].any() and not symbols[inventory, 2].any()
    for i in range(8):
        arcs = [(e, 0) for j, e in enumerate(OFFERS[0]) if i >> j & 1]
        one = physical(R, arcs, one=True)
        assert np.array_equal(one[key1], Z[i][key1])
        assert (one[R.kind[:N] == 1, N] >= 1000000).all()
    # Endpoint with B effectively removed. Shortest path as min(constant,linear slope one).
    drop = table[:, :, [j & ~2 for j in range(8)]]
    assert np.array_equal(drop, (UNIT @ increments(1, 1).T)[symbols])
    return (
        freq.tolist(),
        np.unique(symbols[:, :N], axis=0),
        np.unique(symbols[inventory, :N], axis=0),
    )


def quotient(data):
    # Adjoin one more additive axis to the suffix alphabet. Intern a sequence
    # by its first entry and its tail. A constant tail absorbs its own head.
    D = data.copy()
    for k in range(D.ndim):
        T = np.moveaxis(D, k, -1)
        a = np.ascontiguousarray(T).reshape(-1, T.shape[-1])
        ids = {}
        for q in a:
            z = -1
            prev = -1
            for j in range(len(q) - 1, -1, -1):
                key = int(q[j])
                if prev != key:
                    prev = key if z < 0 else -1
                    z = ids.setdefault((key, z), len(ids))
                q[j] = z
        D = np.moveaxis(a.reshape(T.shape), -1, k)
    return D


def prices(t, rows, one, all_ties):
    w = int(t > 0)
    t = t or 1
    caps = [3, t // (t - w) + 1, 2, 4, 4 * t // (t - w) + 1, 2 * t + 1 if w else 3]
    coords = np.indices(tuple(x + 1 for x in caps), dtype=np.int32)
    goals = increments(t, w)
    fees = np.array([0, 2, 1, 3, 1, 3, 2, 4]) * t
    values = coords.reshape(6, -1).T @ goals.T - fees
    if all_ties:
        answers = (values == values.max(1)[:, None]) @ (1 << np.arange(8))
    else:
        answers = values.argmax(1)
    classes = quotient(answers.reshape(coords.shape[1:]))

    @cache
    def number(key, pure):
        a = np.array(key, dtype=np.uint8)[one if pure else rows]
        return len(set(map(bytes, a)))

    def bills(r):
        total = 0
        for x in r:
            d = {}
            key = tuple(d.setdefault(j, len(d)) for j in x)
            total += number(key, r is rare)
        return total

    table = np.array(
        [
            classes[tuple(np.minimum(caps, c + u).astype(int).T)]
            for u in UNIT
            for c in [coords.reshape(6, -1).T]
        ]
    ).T
    # Same decision class has the same successor classes for every unit.
    _, idx = np.unique(classes, return_index=True)
    arr = table[idx]
    assert np.array_equal(arr[classes.ravel()], table)
    rare = arr[np.unique(classes[0, 0, :, 0, 0, 0])]
    return [len(arr), bills(arr), bills(rare)]


def tiny_graph():
    # Coordinates are native vertices, each consecutive pair a unit edge.
    lines = ["a1b", "b2c", "cd", "d3e", "a4567e", "xb", "x8d", "c9y", "ey", "12", "14"]
    vertices = sorted(set("".join(lines)))
    n = len(vertices)

    def path_arcs(word):
        v = list(map(vertices.index, word))
        return list(pairwise(v))

    D = np.full((n, n), n, dtype=int)
    np.fill_diagonal(D, 0)
    for line in lines:
        for i, j in path_arcs(line):
            D[i, j] = D[j, i] = 1
    for j in range(n):
        D = np.minimum(D, D[:, [j]] + D[[j], :])
    offers = [path_arcs(s)[0] for s in ("bc", "de", "ab")]
    assert D.max() == 5 and all(D[p] == 2 for p in offers)
    X = subsets(D, offers)
    prices = {name: [int(v[path_arcs(name)[0]]) for v in X] for name in ("ae", "xy")}
    assert prices == {"ae": [5] * 7 + [4], "xy": [5, 4, 4, 4, 5, 4, 4, 4]}
    return [lines, prices]


def mixed():
    freq, rows, one = alphabet()
    switches = set()
    for a, b, c, h, j in product(range(4), range(3), range(3), range(5), range(6)):
        # Integer intercept, then signed coefficient of the toll.
        score = max(
            (a - 2, 0),
            (a + b - 3, -b),
            (a + h + c - 3, 0),
            (a + b + c + h + j - 4, -b - j),
        )
        z = b - 1 + max(0, c - 1) - score[0]
        if z >= 0:
            switches.add((z, -b - score[1]))
    cases = {
        str(k): [prices(k, rows, one, j) for j in range(2)]
        for k in (0, *range(2, 17), 20)
    }
    return {
        "terms": freq,
        "diameter_five": tiny_graph(),
        "events": sorted(switches),
        "cases": cases,
    }


def families(mode, E):
    keys = list(E)
    profile = Counter()
    allow = {}
    witness = None
    tight = Counter()
    for line in (
        (Path(__file__).parent.parent / "fiftysix/_privatepanels.txt")
        .read_text()
        .splitlines()
    ):
        rule, *refs = line.split()
        if rule != mode:
            continue
        F = tuple(keys[int(j)] for j in refs)
        P = private(F)
        U = union(F)
        Y = union(P)
        mates = [[] for _ in P]
        split = set()
        mark = [set() for _ in P]
        for x in keys:
            if x & ~U:
                for i, p in enumerate(P):
                    if p & ~x:
                        mark[i].update(o for o, m, s in E[x])
            full = 0
            loc = -1
            for i, p in enumerate(P):
                if not p & ~x:
                    full += 1
                    loc = i
                    if full > 1:
                        break
            if full == 1:
                mates[loc].append(x)
            if not full:
                for i, p in enumerate(P):
                    if x & p:
                        split.add(i)
                        mates[i].append(x)
        assert len(split) <= 1
        sides = [tuple(sorted({o for x in g for o, m, s in E[x]})) for g in mates]
        key = tuple(sorted(sides))
        bad = [i for i, q in enumerate(mark) if not q]
        if bad:
            assert len(bad) == 1 and (not split or bad[0] in split)
        profile[(key, len(split), len(bad))] += 1
        # Select a maximum-union transversal first. An intact singleton is
        # possible only at the split index. Test that index if present.
        forced = sorted(
            sides[i]
            for i, q in enumerate(mark)
            if (not split or i in split) and not q.intersection(sides[i])
        )
        tight[tuple(forced)] += 1
        if bad:
            continue
        for i, q in enumerate(mark):
            if split and i not in split:
                continue
            for o in sides[i]:
                allow.setdefault((key, o), set()).update(q)
        if key[0] == (7,) and witness is None:
            W = []
            for g, p in zip(mates, P, strict=True):
                W.append([row for x in g if not x & ~U and x & Y == p for row in E[x]])
            if all(W) and all(
                any(o == 26 for o, m, s in g)
                for g, q in zip(W, sides, strict=True)
                if 26 in q
            ):
                witness = [W, sides]
    return profile, allow, witness, [[k, n] for k, n in sorted(tight.items())]


def installation(groups, raw, active):
    # Six pairs, two issuances in each. Lexicographic witness on each frontier.
    targets = [
        [(min((len(swaps(row, raw[i])), i) for i in g)) for g in groups]
        for row in (active + active)[:12]
    ]

    def reach(opt=None, tol=0):
        best = []
        G = {(0,) * 6: (0, ())}
        for j, costs in enumerate(targets):
            H = {}
            for q, (v, path) in G.items():
                for h, (a, t) in enumerate(costs):
                    if q[h] == 2 or (opt and v + a > opt[j] + tol):
                        continue
                    y = q[:h] + (q[h] + 1,) + q[h + 1 :]
                    r = (v + a, path + ((h, t),))
                    if y not in H or r < H[y]:
                        H[y] = r
            if not H:
                return None, None
            G = H
            best.append(min(x[0] for x in G.values()))
        return best, G[(2,) * 6]

    minima, answer = reach()
    for gap in range(minima[-1] + 1):
        _, record = reach(minima, gap)
        if record and record[0] == answer[0]:
            return minima, gap, record[1]
    raise AssertionError


def retire(path, L, raw, sig, arrivals):
    A = [L[tuple(t[1:])] for t in path]
    assert all((s, m) in arrivals and sig[i] == o for i, o, m, s in path)
    assert all(len(hits(A[:i], 2)) == i for i in range(1, 13))
    choices = []
    for i, (r, *_) in enumerate(path):
        B = A[:i] + A[i + 1 :]
        U = union(B)
        Ps = [q for q in private(tuple(B)) if q]

        def can(x, U=U, Ps=Ps):
            return bool(x & ~U) + sum(bool(q & ~x) for q in Ps)

        options = {}
        for key, x in L.items():
            n = can(x)
            options.setdefault((n, key[0]), key)
        best = max(n for n, k in options)
        installed = {t[0] for t in path}
        v, j, key = min(
            (len(swaps(raw[r], raw[j])), j, options[best, o])
            for j, o in enumerate(sig)
            if (best, o) in options
        )
        after = hits(A[:i] + [L[key]] + A[i + 1 :], 1)
        assert len(after) == best and (key[2], key[1]) in arrivals
        stop = hits(B, 1)
        choices.append([len(stop), best, v, j, list(key), after, j not in installed])
    return choices


def rigidity():
    data = past(54, "priorityclauses")
    masks = [expand(p, len(data["marks"])) for p in data["parts"]]
    raw, sig, active, arrivals = alphabets()
    runs = {}
    for mode in MODES:
        E, L = letters(mode, data, masks)
        profile, allowed, w, forced = families(mode, E)
        old = [row[:4] for row in past(56, "retained")["path"]]
        samples = {"split": retire(old, L, raw, sig, arrivals)}
        totals = []
        base = {}
        for key, sp, bad in sorted(profile):
            if key not in base:
                g = [[i for i, o in enumerate(sig) if o in q] for q in key]
                base[key] = installation(g, raw, active)[0][-1]
            totals.append(
                [list(map(list, key)), sp, bad, profile[key, sp, bad], base[key]]
            )
        sample = {"agenda_classes": totals, "examples": samples, "forced": forced}
        if mode == "first":
            assert all(b for k, s, b in profile)
        else:
            assert w
            W, sides = w
            key = tuple(sorted(sides))
            # The aligned family consists of two copies of each letter.
            assert (
                len({q for k, s, b in profile if not b and k[0] == (7,) for q in k})
                == 5
            )
            levels = []
            for p in (1, 2, 10):
                H = []
                for offers in sides:
                    H.append(
                        [
                            i
                            for i, o in enumerate(sig)
                            if o in offers
                            and any(
                                len(swaps(raw[i], y)) <= p
                                for y, t in zip(raw, sig, strict=True)
                                if t in allowed[key, o]
                            )
                        ]
                    )
                best, gap, seq = installation(H, raw, active)
                path = [[i, *next(t for t in W[j] if t[0] == sig[i])] for j, i in seq]
                sample_seq = retire(path, L, raw, sig, arrivals)
                edits = [swaps(active[j % 9], raw[t[0]]) for j, t in enumerate(path)]
                assert sum(map(len, edits)) == best[-1]
                extras = sorted({r[3] for r in sample_seq if r[6]})
                assert (
                    min(r[1] for r in sample_seq) == 2
                    and max(r[2] for r in sample_seq) <= p
                )
                levels.append(
                    {
                        "cap": p,
                        "choices": H,
                        "prefix": best,
                        "gap": gap,
                        "path": path,
                        "edits": edits,
                        "turns": sample_seq,
                        "extras": extras,
                    }
                )
            sample["levels"] = levels
            # One mandatory high-fee pair in each other support. In split profiles
            # only the split pair is needed for this particular lower bound.
            summary = {}
            for (k, o), S in allowed.items():
                useful = [j for j, z in enumerate(sig) if z in S]
                costs = [
                    [i, min(len(swaps(raw[i], raw[j])) for j in useful)]
                    for i, h in enumerate(sig)
                    if h == o
                ]
                summary[k[0][0], o] = [costs, sorted(S)]
            sample["access"] = [[list(k), v] for k, v in sorted(summary.items())]
        runs[mode] = sample
    return runs
