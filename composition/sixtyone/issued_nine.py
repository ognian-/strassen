"""Sharp late tails after a ninth, tenth and eleventh Hamilton choice."""

import argparse
import json
from itertools import combinations, product
from pathlib import Path
from random import Random

from .issued_last import longer
from .issued_walks import (
    bridges,
    complete,
    link_paths,
    options,
    rank,
    signature,
    sphere,
    xors,
)


def run(depth=11):
    adj, _, _, _, D, _, _, _, z = sphere()
    W = longer()
    H = [{signature(y, D) & z[i]: y for y in link_paths(adj, i)} for i in range(15)]
    V = [signature(y, D) for y in W]
    rng = Random(61019)

    def seats(i, j, n):
        near = i in adj[j]
        U = [t & (z[i] | z[j]) for t in V[:n]]
        x = 17 - n
        if not near:
            a = x // 2
            t = xors(U)
            for _ in range(60):
                X = options(H[i], t & z[i], a, rng)
                Y = options(H[j], t & z[j], x - a, rng)
                for u, v in product(X, Y):
                    if rank([*U, *u, *v]) == 16:
                        return [*(H[i][l] for l in u), *(H[j][l] for l in v)]
        else:
            A, B = [
                {signature(y, D) & (z[i] | z[j]): y for y in link_paths(adj, u, v)}
                for u, v in [(i, j), (j, i)]
            ]
            p = 8 - rank(t & z[i] for t in U)
            q = 8 - rank(t & z[j] for t in U)
            if i == 0:
                opts = [
                    Y
                    for Y in combinations(B, 2)
                    if complete([*(s & z[j] for s in U), *Y], 8)
                ]
                for _ in range(1200):
                    u = rng.sample(list(A), x - 2)
                    v = rng.choice(opts)
                    if complete([*U, *u, *v], 14):
                        return [*(A[l] for l in u), *(B[l] for l in v)]
            if i == 0:
                M = {signature(y, D) & (z[i] | z[j]): y for y in bridges(adj, i, j)}
                for r in range(1, 3):
                    for Y in combinations(M, r):
                        if not complete([*(s & z[j] for s in (*U, *Y))], 8):
                            continue
                        for _ in range(80):
                            u = rng.sample(list(A), x - 1 - r)
                            if complete([*U, *u, *Y], 14):
                                return [*(A[l] for l in u), *(M[l] for l in Y)]
            for _ in range(2000 if i else 300):
                a = rng.randrange(p, x - q + 1)
                u, v = rng.sample(list(A), a), rng.sample(list(B), x - a)
                if complete([*U, *u, *v], 14):
                    return [*(A[l] for l in u), *(B[l] for l in v)]
            M = {signature(y, D) & (z[i] | z[j]): y for y in bridges(adj, i, j)}
            table = {**A, **B, **M}
            if rank(U) == n:
                L = {}
                target = xors(U)
                for e, f in combinations(table, 2):
                    L.setdefault(e ^ f, []).append((e, f))
                for R in combinations(table, x - 4):
                    for e, f in L.get(target ^ xors(R), ()):
                        if rank([*U, *R, e, f]) == 14:
                            return [*(table[k] for k in R), table[e], table[f]]
            if rank(U) < n:
                r = rank(U)
                keep = [u for j0, u in enumerate(U) if rank(U[:j0] + U[j0 + 1 :]) == r]
                table = {**A, **B, **(M if n - r == 1 else {})}

                def remainder(t):
                    for y in basis:
                        t = min(t, t ^ y)
                    return t

                basis = []
                for u in keep:
                    a = remainder(u)
                    if a:
                        basis = sorted([*basis, a], reverse=True)
                target = xors(U)
                L = {}
                for e, f in combinations(table, 2):
                    L.setdefault(remainder(e ^ f), []).append((e, f))
                for R in combinations(table, 13 - r):
                    for e, f in L.get(remainder(target ^ xors(R)), ()):
                        H0 = (*R, e, f)
                        if sum(y in M for y in H0) > 3:
                            continue
                        if complete([*U, *H0], 14):
                            return [table[k] for k in H0]

        if not near:
            raise AssertionError((i, j, n))
        return []

    result = []
    for n in range(9, depth + 1):
        for i, j in combinations(range(15), 2):
            tail = seats(i, j, n)
            assert tail
            assert sum(map(len, tail)) <= 6 * (17 - n) and all(
                not {i, j} & set(q) for q in tail
            )
            assert complete(
                [signature(q, D) & (z[i] | z[j]) for q in W[:n] + tail],
                14 if j in adj[i] else 16,
            )
            result.append([n, i, j, tail])
    return {"prefix": W, "rows": result}


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
