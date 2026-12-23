"""Prices of singles, tied triples and intersecting component reversals."""

import json
from itertools import combinations

from ..fortyfive.rdic import run as recolor
from .common import get


def audit(evaluate, snapshot, trials, pairs, base, caches):
    assert json.loads(json.dumps(pairs)) == get("rdic")["tests"]
    singles = {(x, a): b for x, a, d, w, b, c in trials}
    effects = {(x, a): {t[0] for t in g} for x, a, d, w, b, g in trials}
    assert all(
        not effects[x, a] & effects[y, b] and p == singles[x, a] + singles[y, b] - 34
        for x, a, y, b, w, p, g in pairs
    )

    def test(edits):
        w, p, q = evaluate(edits)
        changed = [
            [a, base[a][0], v, len(G)] for a, (v, G) in q.items() if (v, G) != base[a]
        ]
        return [w, p, changed]

    best = min(singles, key=singles.get)
    for cache in caches:
        cache.clear()
    check = test(dict([best]))
    assert check[:2] == [45071, 33]
    triples = []
    for x, a, y, b, w, c, _ in pairs:
        if c != 34:
            continue
        for z, t in singles:
            if (
                z in (x, y)
                or z in effects[x, a] | effects[y, b]
                or {x, y} & effects[z, t]
            ):
                continue
            triples.append([x, a, y, b, z, t, test({x: a, y: b, z: t})])
    # Reverse disjoint connected components of a single two-colour graph.
    # Require identical inputs, and reprice every downstream address.
    squares = []
    predictions = []
    for addr, (g, adj, c) in snapshot.items():
        if max(c.values()) != 1:
            continue
        parts = []
        unseen = set(c)
        while unseen:
            q = [min(unseen)]
            for i in q:
                unseen.remove(i)
                q += sorted((set(adj[i]) & unseen) - set(q))
            parts.append({j: 1 - c[j] for j in q})
        if len(parts) < 2:
            continue

        def union(q):
            return {
                (i, 1 << j)
                for t in q
                for i, h in enumerate(g[t])
                for j in range(h.bit_length())
                if h >> j & 1
            }

        for a, b in combinations(parts, 2):
            common = union(a) & union(b)
            if not common:
                continue

            def mixed(u, v):
                # Each common channel contributes its own four-state
                # difference. Terms touching one or zero edits cancel.
                flags = {
                    c[j] ^ int((u and j in a) or (v and j in b))
                    for j in c
                    if g[j][slot] & bit
                }
                return int(len(flags) > 1)

            pred = 0
            for slot, bit in sorted(common):
                pred += mixed(1, 1) - mixed(1, 0) - mixed(0, 1) + mixed(0, 0)
            S, T, U = [test({addr: v}) for v in [a, b, a | b]]

            def local(t):
                return next((w - u for x, u, w, _ in t[2] if x == addr), 0)

            assert local(U) - local(S) - local(T) == pred
            predictions.append([pred, S[1] + T[1] - 34 + pred, U[1]])
            squares.append(
                [
                    addr,
                    sorted(a),
                    sorted(b),
                    sorted(common),
                    S,
                    T,
                    U,
                    U[1] - S[1] - T[1] + 34,
                ]
            )
        if len(squares) >= 100:
            break
    return dict(
        singles=trials,
        best=best,
        check=check,
        triples=triples,
        squares=squares,
        predictions=predictions,
    )


def run(times, inputs):
    return recolor(times, inputs, coupled=True, audit=audit)
