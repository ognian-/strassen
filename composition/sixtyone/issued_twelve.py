"""Literal twelfth choice and all surviving tails, allowing second control via bridges."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path
from random import Random

from composition.sixty.glue import link_paths, rank

from .issued_last import lift, longer, signature, terms, xors
from .issued_lastcheck import least
from .issued_spare import basis
from .issued_walks import bridges, complete


def neighbor(adj, i, j, D, z, Y, rng):
    P = z[i] | z[j]
    A = {
        signature(t, D) & P: t
        for a, b in [(i, j), (j, i)]
        for t in link_paths(adj, a, b)
    }
    U = {**A, **{signature(t, D) & P: t for t in bridges(adj, i, j)}}
    r = rank(Y)
    assert r in (11, 12)
    full = basis(Y)
    K = basis(t for i, t in enumerate(Y) if rank(Y[:i] + Y[i + 1 :]) == r)
    goal = least(xors(Y), K)
    keep = [s for s in U if least(s, full)]
    L = {}
    for a, b in combinations(keep, 2):
        L.setdefault(least(a ^ b, K), []).append((a, b))
    for S in combinations(keep, 13 - r):
        for d, e in L.get(goal ^ least(xors(S), K), ()):
            if S[-1] < d and complete([*Y, *S, d, e], 14):
                out = [U[x] for x in (*S, d, e)]
                if sum(map(len, out)) <= 30:
                    return out
    # Simple circuits on the actual joined boundary can have more than eight edges.
    boundary = (adj[i] | adj[j]) - {i, j}
    arms = {
        v: (adj[v] & boundary)
        & ((adj[i] if v in adj[i] else set()) | (adj[j] if v in adj[j] else set()))
        for v in boundary
    }

    def add(T, b):
        u = T[-1]
        if len(T) >= 10 and T[0] in arms[u] and T[1] < T[-1]:
            a = signature(T, D) & P
            if least(a, full) and (a not in U or len(U[a]) > len(T)):
                U[a] = T
        if len(T) < b:
            for v in sorted(arms[u]):
                if v > T[0] and v not in T:
                    add(T + [v], b)

    if r == 12:
        for b in (10, 14, 18):
            for v in sorted(boundary):
                add([v], b)
            best = [s for s in sorted(U, key=lambda a: len(U[a])) if least(s, full)]
            for k, a in enumerate(best):
                la = len(U[a])
                if la > 10:
                    break
                for c in best[k + 1 :]:
                    lc = len(U[c])
                    if la + 2 * lc > 30:
                        break
                    e = xors(Y) ^ a ^ c
                    if (
                        e in U
                        and la + lc + len(U[e]) <= 30
                        and complete([*Y, a, c, e], 14)
                    ):
                        return [U[a], U[c], U[e]]
    if r == 11:
        for v in sorted(boundary):
            add([v], 12)
        L = {}
        keep = [s for s in U if least(s, full)]
        for a, b in combinations(keep, 2):
            weight = len(U[a]) + len(U[b])
            if weight <= 18:
                L.setdefault(least(a ^ b, K), []).append((weight, a, b))
        for t, items in L.items():
            for w, a, b in items:
                for v, c, e in L.get(goal ^ t, ()):
                    if w + v <= 30 and complete([*Y, a, b, c, e], 14):
                        return [U[a], U[b], U[c], U[e]]
    for _ in range(500):
        a = rng.sample(list(A), 5)
        if complete([*Y, *a], 14):
            return [A[x] for x in a]
    if r == 12:
        for _ in range(400):
            a = rng.sample(list(U), 4)
            if any(x in A for x in a) and complete([*Y, *a], 14):
                return [U[x] for x in a]
    return None


def run():
    pts = json.loads(Path("artifacts/campaign61/issued_bridges.json").read_text())[
        "nonempty"
    ]
    extra = json.loads(Path("artifacts/campaign61/issued_spare.json").read_text())[
        "passing"
    ]
    _, _, _, _, adj, D, _, _, z = terms()
    W = longer()
    R = [signature(t, D) for t in W]
    rng = Random(62029)
    H = [{signature(y, D) & u: y for y in link_paths(adj, i)} for i, u in enumerate(z)]

    @cache
    def answer(i, t, k):
        if not k:
            return [()] if not t else []
        r = []
        for S in combinations(sorted(H[i]), k - 1):
            u = xors(S) ^ t
            if u in H[i] and (not S or u > S[-1]):
                r.append((*S, u))
        return r

    def far(i, j, Y):
        t = xors(Y)
        for k in (2, 3, 1, 4, 0, 5):
            if k == 5 and t & z[j]:
                continue
            for A in answer(i, z[i] & t, k):
                for B in answer(j, z[j] & t, 5 - k):
                    if complete([*Y, *A, *B], 16):
                        return [*(H[i][s] for s in A), *(H[j][s] for s in B)]
        raise AssertionError((i, j))

    fails = []
    for h, m, hits in extra:
        extra12 = lift(adj, pts[h][0], m)
        J = [*R, signature(extra12, D)]
        ready = {(i, j): tail for i, j, tail in hits}
        rows = []
        for i, j in sorted(
            combinations(range(15), 2), key=lambda p: p[1] not in adj[p[0]]
        ):
            Y = [t & (z[i] | z[j]) for t in J]
            near = i in adj[j]
            if not near:
                tail = far(i, j, Y)
            elif (i, j) in ready:
                tail = ready[i, j]
            else:
                tail = neighbor(adj, i, j, D, z, Y, rng)
            if tail is None:
                fails.append([h, m, i, j, rank(Y)])
                break
            assert len(tail) <= 5 and sum(map(len, tail)) <= 30
            assert all(not {i, j} & set(w) for w in tail)
            Z = Y + [signature(w, D) & (z[i] | z[j]) for w in tail]
            assert complete(Z, 14 if near else 16)
            rows.append([i, j, tail])
        else:
            return {
                "prefix": [*W, extra12],
                "head": [h, m],
                "trials": fails,
                "rows": rows,
            }
    return {"trials": fails}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
