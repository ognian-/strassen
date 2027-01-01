"""One response to each concealed prefix. Exact tests on equal-sum separated classes."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise

from ..sixtytwo.issued_hints import choices, priced
from ..sixtytwo.issued_pairs import complete, read, signature, xors
from ._write import emit
from .issued_physical import environment


def cover(M):
    @cache
    def best(U):
        if not U:
            return ()
        i = U & -U
        return min(((m, *best(U & ~m)) for m in M if i & m), key=lambda q: (len(q), q))

    return best(2047)


def separated(G, D, z, i, k, U, Y, rows, fix):
    # At bill 26 no mixed walk, at most one 8-link.
    groups = defaultdict(list)
    for a, b in combinations(sorted(U), 2):
        price = len(U[a]) + len(U[b])
        if price <= 14:
            groups[a ^ b].append((a, b, price))
    counts = []
    for need, ids in rows.items():
        if len(ids) < 2:
            continue
        n = 0
        for Z, Q in groups.items():
            R = groups.get(Z ^ need, ())
            if not R:
                continue
            for a, b, s in Q:
                for c, d, t in R:
                    if s + t > 26 or not (a < b < c < d):
                        continue
                    V = [a, b, c, d]
                    fix(V, [U[v] for v in V])
                    n += 1
        counts.append([ids, n])
    return counts


def run():
    G, D, z, stock, bank, far = environment()
    L = [j for j, T in read("issued_margin", 64)["check"]]
    R = [[signature(w, D) for w in stock(j)] for j in L]
    data = []
    for i, k in combinations(range(15), 2):
        n = 14 if i in G[k] else 16
        X = z[i] | z[k]
        Y = [[v & X for v in h] for h in R]
        winners = {}
        targets = defaultdict(list)
        for j, t in enumerate(Y):
            targets[xors(t)].append(j)

        def fix(Q, V, n=n, Y=Y, winners=winners, targets=targets):
            indices = targets.get(xors(Q), []) if n == 16 else range(11)
            mask = sum(1 << j for j in indices if complete([*Y[j], *Q], n))
            if mask:
                winners.setdefault(mask, V)

        for j, h in enumerate(Y):
            V = far(i, k, h) if n == 16 else priced(h, n, bank(i, k, 10), 26)
            assert V
            fix([signature(w, D) & X for w in V], V)
        basic = cover(winners)
        exact = []
        if n == 16 and len(basic) > len(targets):
            U = choices(G, D, z, i, k, 8)
            exact = separated(G, D, z, i, k, U, Y, targets, fix)
        A = cover(winners)
        for t in A:
            V = winners[t]
            assert len(V) <= 4 and sum(map(len, V)) <= 26
            for w in V:
                assert not set(w) & {i, k} and all(
                    v in G[u] for u, v in pairwise([*w, w[0]])
                )
        data.append(
            {
                "pair": [i, k],
                "rank": n,
                "initial": len(basic),
                "sums": list(targets.values()),
                "masks": sorted(winners),
                "chosen": [[m, winners[m]] for m in A],
                "tests": exact,
            }
        )
    return {
        "rows": data,
        "choices": L,
        "profile": sorted(
            Counter((t["rank"], len(t["sums"]), len(t["chosen"])) for t in data).items()
        ),
    }


if __name__ == "__main__":
    emit(run)
