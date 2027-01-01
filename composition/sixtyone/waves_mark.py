"""Late mark on four actual edits. Whole-polynomial, Boolean and degree-preserving prices."""

import argparse
import json
from collections import Counter
from functools import cache
from pathlib import Path

from composition.fiftynine.ringshift import solve
from composition.sixty.north_edit import classes


@cache
def table(Y, p):
    return tuple(
        solve(
            tuple(
                sorted(
                    {
                        v
                        for X in Y
                        for j, H in enumerate(X)
                        if j == 4 or i >> j & 1
                        for v in H
                    }
                )
            ),
            p,
        )
        for i in range(16)
    )


def word(D):
    return sum((v < 0) << i for i, v in enumerate(D))


@cache
def prices(Y, p, strict):
    def score(B):
        D = table(B, p)
        return D if strict == 2 else word(D)

    def split(S):
        if strict == 0:
            return [S]
        target = score((S[0],))

        @cache
        def ok(B):
            return score(B) == target and (
                strict != 3
                or all(
                    v <= a + 1
                    for y in B
                    for v, a in zip(table(B, p), table((y,), p), strict=True)
                )
            )

        graph = {x: {y for y in S if not ok((x, y))} for x in S}

        def greedy(A):
            ordered = []
            while A:
                x = max(A, key=lambda x: (len(graph[x] & A), len(graph[x]), x))
                ordered.append(x)
                A = A & graph[x]
            return ordered

        forced = greedy(set(S))
        chosen = [(x,) for x in forced]
        pending = sorted(set(S) - set(forced), key=lambda x: (-len(graph[x]), x))

        def find(L, j):
            if j == len(pending):
                return chosen.copy()
            y = pending[j]
            for i, V in enumerate(chosen):
                if not any(x in graph[y] for x in V) and ok(tuple(sorted((*V, y)))):
                    chosen[i] = tuple(sorted((*V, y)))
                    val = find(L, j + 1)
                    if val:
                        return val
                    chosen[i] = V
            if len(chosen) < L:
                chosen.append((y,))
                val = find(L, j + 1)
                if val:
                    return val
                chosen.pop()

        for L in range(len(forced), len(S) + 1):
            val = find(L, 0)
            if val:
                return val
        raise AssertionError

    groups = {}
    for x in Y:
        groups.setdefault(score((x,)), []).append(x)
    return [v for S in groups.values() for v in split(tuple(S))]


def study(p, info=True):
    full = classes()
    T = {}
    for t, J in full.items():
        for c, (g, h), P, X in J:
            Y = P + (X,)
            if p == 4:
                assert word(table((Y,), p)) == t
            T.setdefault(c + (g,), []).append(Y)
    names = sorted({y for V in T.values() for y in V})
    menus = Counter(tuple(sorted(V)) for V in T.values())
    result = {}
    types = Counter()
    for M, f in menus.items():
        costs = tuple(len(prices(M, p, o)) for o in range(4))
        types[costs] += f
    result["early"] = [[*r, k] for r, k in sorted(types.items())]
    Y = tuple(names)
    result["all"] = [len(prices(Y, p, o)) for o in range(3)]
    result["max"] = max(max(table((y,), p)) for y in names)
    if info:
        result["catalogue"] = names
        result["plans"] = [
            [[names.index(x) for x in Q] for Q in prices(Y, p, o)] for o in range(3)
        ]
        result["full"] = [table((y,), p) for y in names]
        result["menus"] = [[f, [names.index(x) for x in M]] for M, f in menus.items()]
    return result


def run():
    result = [study(p) for p in (4, 5)]
    result[0]["capacity"] = bills(result[0]["menus"])
    for p, r in enumerate(result, 4):
        M = tuple(r["catalogue"][i] for i in [68, 71, 72, 73, 74])
        r["reversal"] = {
            "combined": table((M[1], M[3]), p),
            "chosen": [[r["catalogue"].index(x) for x in Q] for Q in prices(M, p, 3)],
        }
    return result


def groups(M):
    def generate(r):
        if not r:
            yield ()
        else:
            for partition in generate(r[1:]):
                yield (r[0], *partition)
                for i, S in enumerate(partition):
                    yield (*partition[:i], S | r[0], *partition[i + 1 :])

    allsizes = {tuple(sorted(map(len, S), reverse=True)) for S in generate(M)}
    return tuple(
        (len(M), V)
        for V in sorted(allsizes, key=lambda x: (sum(x), x))
        if all(
            len(X) > len(V) or X == V or any(a > b for a, b in zip(X, V, strict=False))
            for X in allsizes
        )
    )


def bills(data):
    G = {}
    full = set()
    for _, M in data:
        G.setdefault(min(M), []).append(set(M))
    orders = []
    for M in G.values():
        V = set.union(*M)
        assert not full & V
        full |= V
        orders.append(tuple(v for _, v in groups(M)))
    orders.sort(key=lambda t: -sum(t[0]))
    assert len(full) == 93
    results = {}
    for L in (6, 7, 8, 9, 10, 16, 32, 64):

        @cache
        def can(K, j):
            if j == len(orders):
                return True
            spare = sum(K) - sum(sum(x[0]) for x in orders[j:])

            # Several pieces can use one bin, since then their union also fits.
            def split(Ls, F):
                if not Ls:
                    return can(F, j + 1)
                a = Ls[0]
                return any(
                    split(Ls[1:], tuple(sorted((*F[:i], z - a, *F[i + 1 :]))))
                    for i, z in enumerate(F)
                    if z >= a and (i == 0 or F[i - 1] < z)
                )

            return any(
                split(V, K) for V in orders[j] if sum(V) - sum(orders[j][0]) <= spare
            )

        price = next(r for r in range((92 + L) // L, 51) if can((L,) * r, 0))
        results[L] = price
    return results


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
