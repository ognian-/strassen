"""Chronological rank by exact physical length on the outer sphere."""

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import edge, rank
from composition.sixty.sphere import signature, sphere


def inspect(adj, D, z):
    out = []

    def visit(path):
        i = path[-1]
        if len(path) == 14:
            if path[0] in adj[i] and path[1] < i:
                out.append(path)
            return
        for v in sorted(adj[i]):
            if 1 < v < 15 and v not in path:
                visit(path + [v])

    visit([1])
    S = [signature(y, D) & z[0] for y in out]
    assert len(S) == 24 and all(s.bit_count() == 14 for s in S)
    return out, rank(S), rank([s + (1 << 260) for s in S])


def sphere_edges(adj, D):
    best = {}
    out = range(15, 113)
    for start in out:
        queue = [start]
        seen = {start: (0, 0)}
        for x in queue:
            s, d = seen[x]
            for y in sorted(adj[x]):
                if y < 15:
                    continue
                l = D[edge(x, y)]
                if y not in seen:
                    seen[y] = (s ^ l, d + 1)
                    queue.append(y)
                elif y < x:
                    t, r = seen[y]
                    c = s ^ l ^ t
                    if c:
                        best[c] = min(best.get(c, 999), d + 1 + r)
    return sorted((d, c) for c, d in best.items())


def curve(rows, mask):
    basis = {}
    costs = []
    for d, c in rows:
        v = c & mask
        while v:
            if v.bit_length() not in basis:
                basis[v.bit_length()] = v
                costs.append(d)
                break
            v ^= basis[v.bit_length()]
    return tuple(costs)


def first():
    adj, _, _, _, D, _, _, _, z = sphere()
    H, x, y = inspect(adj, D, z)
    rows = sphere_edges(adj, D)
    bills = Counter(
        (0 if j not in adj[i] else 1 if i else 2, curve(rows, z[i] | z[j]))
        for i, j in combinations(range(15), 2)
    )
    controls = [curve(rows, s) for s in z]
    return {
        "charges": [[u, k, n] for (u, k), n in bills.items()],
        "singles": controls,
        "rank": [x, y],
        "cycles": H,
        "candidate sizes": sorted(Counter(d for d, _ in rows).items()),
    }


def circuits(adj, D):
    rows = []
    for root in range(15, 113):
        seen = {root: 0}
        queue = [root]
        for j in queue:
            for i in adj[j]:
                if i > root and i not in seen:
                    queue.append(i)
                    seen[i] = seen[j] + 1

        def extend(P, root=root, seen=seen):
            x = P[-1]
            if len(P) in (6, 8, 12) and root in adj[x] and P[1] < x:
                rows.append((len(P), signature(P, D), P))
            for y in sorted(adj[x]):
                if y > root and y not in P and len(P) + seen[y] <= 12:
                    extend(P + [y])

        extend([root])
    return rows


def project(rows, pair):
    maps = {6: {}, 8: {}, 12: {}}
    for l, x, p in rows:
        t = x & pair
        if t:
            maps[l][t] = p
    return maps


def free(rows, pair, cost, rng):
    maps = project(rows, pair)
    for it in range(1800):
        B = []
        span = {}

        total = 0
        for d in (6, 8, 12):
            need = cost.count(d) - int(d == 12)
            V = list(maps[d])
            rng.shuffle(V)
            for x in V:
                if not need:
                    break
                z = x
                while z and z.bit_length() in span:
                    z ^= span[z.bit_length()]
                if z:
                    B.append(maps[d][x])
                    total ^= x
                    span[z.bit_length()] = z
                    need -= 1
            assert not need
        M = maps[12]
        for x, path in M.items():
            if x ^ total in M and rank([*span.values(), x]) == len(cost):
                return B + [path, M[x ^ total]], it
    return [], it


def run():
    from random import Random

    from composition.sixty.glue import check_install

    adj, _, f, _, D, _, _, _, z = sphere()
    R = circuits(adj, D)
    L = sphere_edges(adj, D)
    six = [x for d, x, _ in R if d == 6]
    assert len(six) == 56
    assert all(sum(bool(x & s) for s in z) == 1 for x in six)
    ids = {tuple(p): i for i, (_, _, p) in enumerate(R)}
    rng = Random(610)
    lines = []
    for i, j in combinations(range(15), 2):
        m = z[i] | z[j]
        cost = curve(L, m)
        W, k = free(R, m, cost, rng)
        price = check_install(adj, D, f, {i, j}, W, len(cost))
        assert price == sum(cost) + 12
        lines.append([i, j, price, k, [ids[tuple(p)] for p in W]])
    data = first()
    data["insured"] = lines
    data["used"] = {j: R[j][2] for j in sorted({i for *_, r in lines for i in r})}
    return data


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
