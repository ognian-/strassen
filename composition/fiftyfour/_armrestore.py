"""Independent simultaneous bisimulation for lists of completed target programs."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..fiftythree.dispatch import make
from ._dispatch import ARMS


def columns(data, width):
    data = list(data)
    n = (width + 7) // 8
    block = np.frombuffer(
        b"".join(z.to_bytes(n, "little") for z in data), dtype=np.uint8
    ).reshape(len(data), n)
    bits = np.unpackbits(block, axis=1, bitorder="little")
    return [
        int.from_bytes(v.tobytes(), "little")
        for v in np.packbits(bits.T, axis=1, bitorder="little")[:width]
    ]


def simultaneous(q, series):
    """Check all settings at once by physical transitions. Input rows j,w,Y,cost."""
    p = q.p
    R = columns((Y for j, w, Y, n in series), len(q.addresses))
    D = {a: v for a, v in zip(q.addresses, R, strict=True)}
    all_on = (1 << len(series)) - 1
    options = sorted(
        {(4, j) for j, w, Y, n in series}
        | {(16, w) for j, w, Y, n in series}
        | {(4, 319), (64, 245)}
    )
    which = {v: 1 << i for i, v in enumerate(options)}
    masks = columns(
        (sum(which[v] for v in q.splits(j, w)) for j, w, Y, n in series), len(options)
    )
    active = dict(zip(options, masks, strict=True))
    for a, v in D.items():
        assert not v & ~active.get(p.where[a], 0)

    def paired(t, u):
        S = []
        edges = []
        for x in range(512):
            i, j = p.id[t][x], p.id[u][x]
            rows = []
            ok = all_on
            for z, k in [(t, i), (u, j)]:
                if len(p.G[z][k]) == 2:
                    ok &= active.get((z, k), 0)
            for h, (a, b) in enumerate(zip(p.H[t][i], p.H[u][j], strict=True)):
                A, B = p.G[t][a], p.G[u][b]
                J = set(A) & set(B)
                if not J:
                    ok = 0
                    break
                (y,) = J
                for z, k, g in [(t, i, A), (u, j, B)]:
                    if len(g) == 2:
                        ok &= D[z, k, h] if y == g[1] else ~D[z, k, h]
                rows.append(y)
            S.append(ok)
            edges.append(sorted(set(rows)))
        turns = 0
        while True:
            turns += 1
            L = S.copy()
            for i, M in enumerate(edges):
                if L[i]:
                    for j in M:
                        L[i] &= S[j]
            if S == L:
                return S, turns
            S = L

    (A, a), (B, b), (C, c) = [paired(*e) for e in combinations(ARMS, 2)]
    result = [0] * 11
    for v in A + [u | w for u, w in zip(B, C, strict=True)]:
        k = 0
        while v:
            result[k], v = result[k] ^ v, result[k] & v
            k += 1
    ref = columns((p.nodes - n for j, w, Y, n in series), len(result))
    assert result == ref
    return [a, b, c]


def certify(q, targets):
    """Replay the original histories on every distinct signed arm."""
    p = q.p
    masks = {t: q.pack(a for a in q.addresses if a[0] == t) for t in ARMS}
    arms = {t: set() for t in ARMS}
    for j, w, Y in targets:
        for t, k in ((4, j), (16, w), (64, 245)):
            arms[t].add((k, Y & masks[t]))
    by_arm = []
    for t, U in arms.items():
        parts = Counter()
        for k, H in sorted(U):
            S = [(t, k)]
            if t == 4:
                S.append((4, 319))
            (X,) = make({t: p.data[t]}, sorted(S), sorted(q.unpack(H)))
            parts[k] += 1
            assert X[2] == len(p.G[t]) + len(S)
        by_arm.append([t, len(U), sorted(parts.items())])
    turns = Counter()
    rows = [(*K, n) for K, n in sorted(targets.items())]
    for i in range(0, len(rows), 8192):
        turns[tuple(simultaneous(q, rows[i : i + 8192]))] += 1
    return by_arm, sorted(turns.items())
