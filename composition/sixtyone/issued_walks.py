"""Advance walks at a universal installation with two later punctures."""

import argparse
import json
from functools import reduce
from itertools import combinations, combinations_with_replacement, pairwise, product
from operator import xor
from pathlib import Path
from random import Random

from composition.sixty.glue import check_install, link_paths, rank
from composition.sixty.ports import shortest
from composition.sixty.sphere import signature, sphere


def fixed(adj, D, z, H=None):
    W = (
        shortest(adj, D, z)
        if H is None
        else [
            x
            for i, j in pairwise(H + H[:1])
            for x in (0, min(v for v in adj[i] & adj[j] if v >= 15))
        ]
    )
    answer = []
    for h in range(4):
        P = []
        for i in range(1, len(W), 2):
            s = sorted(adj[W[i]] & set(range(1, 15)))
            assert len(s) == 2
            opts = sorted(x for x in adj[s[0]] & adj[s[1]] if x >= 15)
            assert len(opts) == 2
            P.append(opts[(h % 2) ^ ((h // 2) * (i // 2 % 2))])
        V = []
        for i, p in enumerate(P):
            (x,) = [w for w in adj[p] & adj[P[i - 1]] if w >= 15]
            V.extend((x, p))
        assert len(set(V)) == 28 and all(t in adj[u] for t, u in pairwise(V + V[:1]))
        answer.append(V)
    return answer


def xors(Y):
    return reduce(xor, Y, 0)


def bridges(adj, v, w):
    E = sorted(adj[v] & adj[w])
    assert len(E) == 3

    def paths(a, b, p, q):
        for c in sorted(adj[p] & adj[a] - {q}):
            for e in sorted(adj[p] & adj[b] - {q}):
                for f in sorted(adj[c] & adj[e] & adj[p] - {q}):
                    if len({a, b, c, e, f}) == 5:
                        yield a, c, f, e, b

    for a, b in combinations(E, 2):
        for X, Y in product(paths(a, b, v, w), paths(a, b, w, v)):
            W = X + Y[-2:0:-1]
            if len(set(W)) == 8:
                yield W


def options(H, t, x, rng):
    # Find independent subsets with desired sum by testing the final label.
    if x == 0:
        return [[]] if t == 0 else []
    if not t:
        return []
    keys = list(H)
    out = []
    for _ in range(180):
        a = rng.sample(keys, x - 1)
        v = t ^ xors(a)
        if v in H and rank([*a, v]) == x:
            out.append([*a, v])
            if len(out) == 5:
                break
    return out


def adjacent(adj, v, w, D, z, fixedvalues, rng):
    A, B = [
        {signature(y, D) & (z[v] | z[w]): y for y in link_paths(adj, i, j)}
        for i, j in [(v, w), (w, v)]
    ]
    assert len(A) == len(B) == 16 and rank(A) == rank(B) == 6
    m = z[v] & z[w]
    cols = {signature(y, D) & (z[v] | z[w]): y for y in bridges(adj, v, w)}
    types = {x & m for x in cols}
    assert len(types) == 3 and 0 not in types
    M = {x: [t for t in cols if t & m == x] for x in types}
    h = {x & m for x in fixedvalues}
    n = len(fixedvalues)
    if n >= 7 and v == 0:
        X = next(X for X in combinations(A, 7) if not xors(X) and rank(X) == 6)
        for Y in combinations(B, 10 - n):
            if complete([*fixedvalues, *X, *Y], 14):
                return [*(A[x] for x in X), *(B[y] for y in Y)]
    shifts = [
        X
        for k in range(4)
        for X in combinations_with_replacement(sorted(types), k)
        if xors(X) == xors(fixedvalues) & m and rank([*h, *X]) == 2 and k + n >= 3
    ]
    for attempt in range(100 if n >= 7 else 18):
        X = shifts[attempt % len(shifts)]
        r = 15 - n - len(X)
        G = [rng.choice(M[u]) for u in X]
        Y = [*fixedvalues, *G]
        if rank(Y) != len(Y):
            continue
        T = xors(Y)
        assert not T & m
        for a in range(min(r, 6), max(0, r - 6) - 1, -1):
            b = r - a
            if b > 6:
                continue
            u0 = options(A, T & z[v], a, rng)
            if not u0:
                continue
            v0 = options(B, T & z[w], b, rng)
            for u, y in product(u0, v0):
                if rank([*Y, *u, *y]) == 14:
                    return [
                        *(cols[i] for i in G),
                        *(A[i] for i in u),
                        *(B[i] for i in y),
                    ]
    for trial in range(2000):
        p = min(3, trial % 4)
        l = 16 - n - p
        a = max(
            0, min(l, 8 - rank(c & z[v] for c in fixedvalues) + rng.randrange(-2, 3))
        )
        u = rng.sample(list(A), a)
        y = rng.sample(list(B), l - a)
        G = rng.sample(list(cols), p)
        if complete([*fixedvalues, *u, *y, *G], 14):
            return [*(cols[i] for i in G), *(A[i] for i in u), *(B[i] for i in y)]
    raise AssertionError((v, w, h, n))


def complete(Y, n):
    table = {}
    free = 0
    for i, x in enumerate(Y):
        y = 1 << i
        while x:
            t = x.bit_length()
            if t not in table:
                table[t] = x, y
                break
            u, v = table[t]
            x ^= u
            y ^= v
        if not x:
            free |= y
    return free == (1 << len(Y)) - 1 and len(table) == n


def receipt(depth=8):
    from .issued_outer import inspect

    adj, _e, f, _, D, _, _, _, z = sphere()
    W = fixed(adj, D, z) + fixed(adj, D, z, inspect(adj, D, z)[0][14])
    V = [signature(y, D) for y in W]
    H = [{signature(y, D) & z[i]: y for y in link_paths(adj, i)} for i in range(15)]
    for i in range(1, 15):
        assert all(t & z[i] in H[i] for t in V)
        assert rank(t & z[i] for t in V) == 8
    rng = Random(61001)
    summaries = []
    for n in range(1, depth + 1):
        separate = []

        def options2(i, j, n=n):
            U = V[:n]
            t = xors(U)
            a = (17 - n) // 2
            b = 17 - n - a
            prior = [w & (z[i] | z[j]) for w in U]
            for _ in range(40):
                X = options(H[i], t & z[i], a, rng)
                Y = options(H[j], t & z[j], b, rng)
                for x, y in product(X, Y):
                    if rank([*prior, *x, *y]) == 16:
                        return [*(H[i][l] for l in x), *(H[j][l] for l in y)]
            raise AssertionError((i, j, n))

        adjacentrows = []
        cost = {}
        for i, j in combinations(range(15), 2):
            if j in adj[i]:
                tail = adjacent(
                    adj, i, j, D, z, [t & (z[i] | z[j]) for t in V[:n]], rng
                )
                adjacentrows.append([i, j, tail])
                d = 14
            else:
                tail = options2(i, j)
                separate.append([i, j, tail])
                d = 16
            paths = W[:n] + tail
            if len(paths) == d + 1:
                key = check_install(adj, D, f, {i, j}, paths, d)
            else:
                assert all(not {i, j} & set(u) for u in paths)
                assert complete([signature(u, D) & (z[i] | z[j]) for u in paths], d)
                key = sum(map(len, paths))

            assert key <= 102 + 22 * n
            cost[key] = cost.get(key, 0) + 1
        summaries.append(
            {
                "n": n,
                "bills": cost,
                "separate": separate,
                "adjacent": adjacentrows,
            }
        )
    return {"prefix": W, "rows": summaries}


def run():
    data = receipt()
    earlier = json.loads(Path("artifacts/campaign60/ports.json").read_text())
    data["earlier"] = {
        name: sorted(map(len, earlier[name]["walks"]))
        for name in ("first", "recombined")
    }
    return data


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
