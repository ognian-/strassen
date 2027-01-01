"""Chronological XOR and the actual shortest paths beyond eleven Hamilton lifts."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import link_paths, rank

from .issued_last import inspect, lift, longer, signature, terms, xors


def six(adj, D, z):
    H = [{signature(y, D) & u for y in link_paths(adj, i)} for i, u in enumerate(z)]
    all_seen = [set() for _ in range(15)]
    count = Counter()
    for i in range(len(adj)):
        A = adj[i]
        for j, k in combinations(sorted(x for x in A if x > i), 2):
            if k in adj[j]:
                continue
            for b in adj[j] - A - adj[k]:
                if b <= i:
                    continue
                for d in adj[k] - A - adj[j] - adj[b]:
                    if d <= i:
                        continue
                    for c in (adj[b] & adj[d]) - A - adj[j] - adj[k]:
                        if c <= i:
                            continue
                        W = [i, j, b, c, d, k]
                        y = signature(W, D)
                        missing = [p for p, u in enumerate(z) if p not in W and y & u]
                        count[len(missing)] += 1
                        assert not any(
                            q not in adj[p] for p, q in combinations(missing, 2)
                        )
                        for p in missing:
                            all_seen[p].add(y & z[p])
    assert H == all_seen, [(i, len(x), len(H[i])) for i, x in enumerate(all_seen)]
    return H, sorted(count.items())


def run():
    _, _, _, _, adj, D, _, _, z = terms()
    M = inspect(adj, D, z)[0]
    H, cycles = six(adj, D, z)
    heads = json.loads(Path("artifacts/campaign61/issued_lastcheck.json").read_text())[
        "heads"
    ]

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

    progress = []
    W = longer()
    for head in heads:
        P = [signature(y, D) for y in W + [lift(adj, M[h], m) for h, m in head]]
        t = xors(P)
        b = 17 - len(P)
        n = 0
        for i, j in combinations(range(1, 15), 2):
            if i in adj[j]:
                continue
            R = [s & (z[i] | z[j]) for s in P]
            if any(
                rank([*R, *X, *Y]) == 16
                for k in sorted(range(b + 1), key=lambda l: abs(2 * l - b))
                if k < b or not z[j] & t
                for X in answer(i, z[i] & t, k)
                for Y in answer(j, z[j] & t, b - k)
            ):
                n += 1
                continue
            break
        progress.append([head, n, None if n == 70 else [i, j]])
    return {"cycles": cycles, "attempts": progress}


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
