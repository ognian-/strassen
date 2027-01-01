"""How long can the cheapest pure Hamilton continuation stay independent?"""

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import link_paths, rank

from .issued_last import fixed, inspect, lift, longer, signature, terms, tests, xors


def least(v, b):
    for w in b:
        v = min(v, v ^ w)
    return v


def selection(x):
    while x:
        a = x & -x
        yield a.bit_length() - 1
        x ^= a


def run():
    _, _, _, _, adj, D, _, _, z = terms()
    H = inspect(adj, D, z)[0]
    W = longer()
    Q = tests(W[8:], True)
    J = [signature(y, D) for y in W]
    V = [signature(y, D) for h in H for y in fixed(adj, D, z, h)]
    sets = []
    for i in range(1, 15):
        local = {t & z[i] for t in V}
        assert len(local) == 12 and rank(local) == 8
        T = [t for t in combinations(sorted(local), 3) if not xors(t)]
        assert len(T) == 4 and len(set().union(*T)) == 12
        sets.append([list(t) for t in T])
    extra = [signature(lift(adj, H[h], m), D) for h, m in Q]
    rows = []
    for i, j in combinations(range(1, 15), 2):
        if j in adj[i]:
            continue
        u = z[i] | z[j]
        b = []
        for t in J:
            a = least(t & u, b)
            assert a
            b = sorted([*b, a], reverse=True)
        a = [least(t & u, b) for t in extra]
        assert all(a)
        rows.append(a)
    allow = [(1 << len(Q)) - 1 for _ in Q]
    for row in rows:
        bit = {}
        for i, k in enumerate(row):
            bit[k] = bit.get(k, 0) | (1 << i)
        allow = [c & ~bit[k] for k, c in zip(row, allow, strict=True)]
    lengths = []
    for i in range(1, 15):
        R = {signature(x, D) & z[i] for x in link_paths(adj, i)}
        costs = {0: 0}
        for depth in range(1, 9):
            for x in tuple(costs):
                for v in R:
                    costs.setdefault(x ^ v, depth)
            if len(costs) == 256:
                break
        assert len(costs) == 256
        lengths.append(costs)

    tree = Counter()
    prices = Counter()
    fourteen = []
    heads = []
    witness = {}

    def dfs(chosen, available):
        n = len(chosen)
        tree[n] += 1
        Y = [*J, *(extra[l] for l in chosen)]
        total = xors(Y)
        L = [0] + [r[total & z[i]] for i, r in enumerate(lengths, 1)]
        worst = max(
            L[i] + L[j] for i, j in combinations(range(1, 15), 2) if i not in adj[j]
        )
        prices[n, worst] += 1
        if n > 0 and worst <= 6 - n:
            heads.append([Q[i] for i in chosen])
        if n == 3:
            deficit = max(
                14 - rank(t & (z[i] | z[j]) for t in Y)
                for i, j in combinations(range(15), 2)
                if i in adj[j]
            )
            fourteen.append([[Q[i] for i in chosen], deficit])
        witness.setdefault(n, list(chosen))
        while available:
            b = available & -available
            available ^= b
            i = b.bit_length() - 1
            if n >= 2 and any(
                rank([r[i], *(r[t] for t in chosen)]) != n + 1 for r in rows
            ):
                continue
            dfs([*chosen, i], available & allow[i])

    dfs([], (1 << len(Q)) - 1)
    return {
        "columns": sets,
        "capacity": [[n, w, t] for (n, w), t in sorted(prices.items())],
        "fourteen": fourteen,
        "heads": heads,
        "options": Q,
        "depths": sorted(tree.items()),
        "attain": [Q[i] for i in witness[max(witness)]],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
