"""Exact switching-fee breakpoints and attaining final groups."""

from collections import Counter
from itertools import pairwise, product

from ..fortythree.phase import get, observe


def classify(fee, best, index=1):
    _, S, loss, _ = get("optics")["phase"][index]
    L = [
        [
            loss[(k + int(j >= 3)) % len(loss)][j % 3][(j // 3) ^ int(j % 3 == 0)]
            for j in range(6)
        ]
        for k in range(len(loss))
    ]

    T = [
        t
        for i in [0, 3]
        for t in product(range(i, i + 3), repeat=4)
        if all(a != b for a, b in pairwise(t))
    ]

    # At zero switching cost the initial action and action before the
    # last query are immaterial to the final bill except for stage loss.
    def split(ids, d, cut):
        if cut is None:
            return [ids]
        return [[i for i in ids if observe(T[i], d, cut) == v] for v in [0, 1]]

    cuts = [None, 0, 1, 2]
    choices = range(len(L))
    H = Counter()
    examples = {}
    for q, r in product(cuts, repeat=2):
        groups = split(list(range(len(T))), 1, q)

        def branch(g, first, initial, *, q=q, r=r):
            for a in choices:
                for u in cuts:
                    G = split(g, 2, u)
                    if not all(G):
                        continue
                    cost = S * (1 + 256 * sum(x is not None for x in (q, r, u)))
                    M = []
                    for v in G:
                        masks = Counter()
                        for b in choices:
                            U = [set(choices) for _ in range(1 + int(r is not None))]
                            for i in v:
                                t = T[i]
                                z = 0 if r is None else int(observe(t, 3, r))
                                U[z] = {
                                    c
                                    for c in U[z]
                                    if cost
                                    + fee * S * ((initial != a) + (a != b) + (b != c))
                                    + L[a][t[1]]
                                    + L[b][t[2]]
                                    + L[c][t[3]]
                                    <= best
                                }
                            if all(U):
                                masks.update(product(*map(sorted, U)))
                        M.append(masks)
                    for key in set.intersection(*(set(g) for g in M)):
                        first[key] += M[0][key] * (1 if len(M) == 1 else M[1][key])

        for initial in choices:
            tables = [Counter() for g in groups]
            for g, f in zip(groups, tables):
                branch(g, f, initial)
            for key in set.intersection(*(set(g) for g in tables)):
                labels = [key[0 if r is None else int(observe(t, 3, r))] for t in T]
                signature = tuple(labels.index(x) for x in labels)
                H[signature] += tables[0][key] * (
                    1 if len(groups) == 1 else tables[1][key]
                )
                examples.setdefault(signature, [q, r, key])
    assert H
    return {
        "best": best,
        "count": sum(H.values()),
        "parts": [[s, n, examples[s]] for s, n in sorted(H.items())],
    }


def run(times, inputs):
    from fractions import Fraction as F

    from ..fortythree.phase import forget

    records = []
    for index in (1, 0):
        _, S, loss, _ = get("optics")["phase"][index]
        L = [
            [
                loss[(k + int(j >= 3)) % len(loss)][j % 3][(j // 3) ^ int(j % 3 == 0)]
                for j in range(6)
            ]
            for k in range(len(loss))
        ]

        def cost(f, *, L=L, S=S):
            return forget(L, 256 * S, f * S, False, (0, 1, 2), 0, S, True)[0][0]

        if index == 0:
            records.append(
                [
                    [f, cost(f), classify(f, cost(f), index)["count"]]
                    for f in (0, 40, 41, 256)
                ]
            )
            continue
        base = cost(40) - 40 * S
        assert cost(41) == base + 41 * S
        # All candidate path slopes are integers in 0..3. Test the arrangement
        # against the affine optimum on this unit interval.
        cuts = {F(40), F(41)}
        for a, b, c in product(range(len(L)), repeat=3):
            for i, j, k in product(range(6), repeat=3):
                for h in range(4):
                    num = L[a][i] + L[b][j] + L[c][k] + S * (1 + 256 * h) - base
                    for slope in (-1, 1, 2):
                        f = F(-num, slope * S)
                        if 40 < f < 41:
                            cuts.add(f)
        out = []
        pts = sorted(cuts)
        cuts.update((a + b) / 2 for a, b in pairwise(pts))
        for f in sorted(cuts):
            assert cost(f) == base + f * S
            ret = classify(f, base + f * S)
            out.append([str(f), ret["count"], len(ret["parts"])])
        records.append(out)
    return records
