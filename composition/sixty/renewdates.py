"""Pascal stock, per-date activity and paid loads on three service dates."""

import argparse
import json
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise, permutations
from pathlib import Path

import numpy as np

from ..fortyseven.common import past

M = tuple(range(3))
CONTEXTS = [(i,) for i in M] + [M] + list(combinations(M, 2))
FILES = tuple(range(12))
masks = [sum(1 << j for j in FILES if j % 3 == i) for i in M]


def pack(values):
    return sum(k << (4 * i) for i, k in enumerate(values))


def unpack(code):
    return tuple((code >> (4 * i)) & 15 for i in range(7))


def obligations(group):
    present = tuple(int(bool(group & p)) for p in masks)
    return pack((1, *present, *(1 + int(not x and sum(present) == 2) for x in present)))


def prices(grid):
    # All file sums via two sets of six files. Infeasible cells cannot win.
    a = np.asarray(grid, dtype=np.int64).T
    a = np.where(a < 0, 10**11, a)
    half = np.zeros((2, 64, len(grid)), dtype=np.int64)
    for h in range(2):
        for i in range(1, 64):
            half[h, i] = half[h, i & (i - 1)] + a[6 * h + (i & -i).bit_length() - 1]
    G = []
    for S in range(1 << 12):
        sums = half[0, S & 63] + half[1, S >> 6]
        best = int(sums.argmin())
        G.append((int(sums[best]), best, obligations(S)))
    return G


def fit(G):
    count = 0

    @cache
    def solve(X):
        nonlocal count
        if X == 0:
            return {0: (0, 0)}
        d = {}
        # The part containing the least file determines the complement Y.
        rest = X & (X - 1)
        Y = rest
        while True:
            S = X ^ Y
            cost, _, delta = G[S]
            sub = solve(Y)
            count += len(sub)
            for key, (c, _) in sub.items():
                target = key + delta
                val = cost + c
                prev = d.get(target)
                if prev is None or val < prev[0]:
                    d[target] = val, S
            if not Y:
                break
            Y = (Y - 1) & rest
        return d

    whole = (1 << 12) - 1
    root = solve(whole)

    def plan(key):
        X = whole
        p = [-1] * 12
        while X:
            _, S = solve(X)[key]
            _, i, w = G[S]
            for j in FILES:
                if S & (1 << j):
                    p[j] = i
            X ^= S
            key -= w
        assert min(p) >= 0 and key == 0
        return tuple(p)

    stats = [solve.cache_info().currsize, count, len(root)]
    data = [(unpack(key), v, plan(key)) for key, (v, _) in root.items()]
    solve.cache_clear()
    return data, stats


def menu(p):
    return [set(p[i::3]) for i in M]


def resources(p):
    m = menu(p)
    k = len(set(p))
    return (k, *map(len, m), *(k + len((m[i - 1] & m[(i + 1) % 3]) - m[i]) for i in M))


def meter(p, pairs):
    sets = menu(p)
    out = []
    for order in permutations(M):
        files = [j for i in order for j in FILES if j % 3 == i]
        changes = [
            sum(x != y for x, y in zip(pairs[p[a]], pairs[p[b]], strict=True))
            for a, b in pairwise(files)
        ]
        loads = [
            len(sets[i] - (sets[order[h - 1]] if h else set()))
            for h, i in enumerate(order)
        ]
        assert sum(loads) == resources(p)[4 + order[1]]
        serpentine = files[:4] + files[4:8][::-1] + files[8:]
        alternated = [
            sum(x != y for x, y in zip(pairs[p[a]], pairs[p[b]], strict=True))
            for a, b in pairwise(serpentine)
        ]
        out.append([order, files, loads, changes, alternated])
    return {"plan": p, "dates": [sorted(s) for s in sets], "orders": out}


def supported(cost):
    # Per cap price of a Lagrange multiplier, excluding flat repeats.
    out = []
    for b, f in enumerate(cost):
        if b and f == cost[b - 1]:
            continue
        lo = max([Q(0)] + [Q(f - g, c - b) for c, g in enumerate(cost) if c > b])
        hi = min([Q(g - f, b - c) for c, g in enumerate(cost) if c < b], default=None)
        out.append(
            [
                b + 1,
                f,
                str(lo),
                str(hi) if hi is not None else None,
                hi is None or lo <= hi,
            ]
        )
    return out


def information(costs):
    examples = []
    counts = [0] * 4
    largest = None
    for k in FILES:
        for l in FILES:
            v = [C[k][l][0] for C in costs]
            cover = [
                all(v[i] == v[j] for i in modes) for j, modes in enumerate(CONTEXTS)
            ]
            number = 1 if cover[3] else (2 if any(cover[4:]) else 3)
            counts[number] += 1
            if counts[number] == 1:
                examples.append([number, k + 1, l + 1, v])
            regret = v[3] - max(v[:3])
            if largest is None or regret > largest[0]:
                largest = [regret, k + 1, l + 1, v]
    return {"counts": counts[1:], "examples": examples, "maximum": largest}


def evaluate(rows, grid, pairs):
    # Merge repeated menu entries, which never raises a capped resource.
    realized = set()
    for proposed, z, p in rows:
        true = resources(p)
        assert all(x <= y for x, y in zip(true, proposed, strict=True))
        assert z == sum(grid[i][j] for j, i in enumerate(p))
        realized.add((true, z, p))

    pool = sorted(realized, key=lambda q: (q[1], q[0], q[2]))
    policies = {}

    def index(p):
        return policies.setdefault(p, len(policies))

    bills = []
    # The short list drops points dominated componentwise.
    for t, z, p in pool:
        if not any(all(x <= y for x, y in zip(u, t, strict=True)) for u, _, _ in bills):
            bills.append((t, z, p))
    tables = []
    for C in range(1, 5):
        allowed = [(t, z, p) for t, z, p in bills if max(t[1:4]) <= C]
        for reserve in ("none", "spare", "plus one"):

            def load(t, m, reserve=reserve, C=C):
                free = (
                    0
                    if reserve == "none"
                    else C - t[m + 1] + int(reserve == "plus one")
                )
                return max(t[0], t[m + 4] - free)

            values = []
            costs = []
            for modes in CONTEXTS:
                table = [[None] * 12 for _ in FILES]
                for t, z, p in allowed:
                    k = t[0]
                    l = max(load(t, x) for x in modes)
                    for i in range(k - 1, 12):
                        for j in range(l - 1, 12):
                            if table[i][j] is None:
                                table[i][j] = [z, index(p)]
                assert all(cell for row in table for cell in row)
                frontier = [
                    [i + 1, j + 1, z, v]
                    for i, row in enumerate(table)
                    for j, (z, v) in enumerate(row)
                    if (not i or table[i - 1][j][0] > z)
                    and (not j or row[j - 1][0] > z)
                ]
                costs.append(table)
                values.append(
                    {
                        "modes": modes,
                        "front": frontier,
                        "loads": supported([z for z, _ in table[-1]]),
                        "stock": supported([row[-1][0] for row in table]),
                    }
                )
            tables.append(
                {
                    "cap": C,
                    "reserve": reserve,
                    "middle": values,
                    "messages": information(costs),
                }
            )
    witnesses = [meter(p, pairs) for p in policies]
    return {
        "count": [len(realized), len(bills)],
        "tables": tables,
        "witnesses": witnesses,
    }


def run():
    old = past(59, "sharedlengths")
    pairs = list(combinations(old["widths"], 2))
    candidates, stats = fit(prices(old["grid"]))
    return evaluate(candidates, old["grid"], pairs) | {"stats": stats}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
