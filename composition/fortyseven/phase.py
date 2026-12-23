"""All optima with a single retained final group on the first loss instance."""

from collections import Counter
from itertools import product

from ..fortythree.phase import get, observe


def classify(fee, best):
    _, S, loss, _ = get("optics")["phase"][1]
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
        if all(a != b for a, b in zip(t, t[1:]))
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

        def branch(g, first, initial):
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
    return dict(
        best=best,
        count=sum(H.values()),
        parts=[[s, n, examples[s]] for s, n in sorted(H.items())],
    )


def run(times, inputs):
    from ..fortythree.phase import forget

    _, S, loss, _ = get("optics")["phase"][1]
    L = [
        [
            loss[(k + int(j >= 3)) % len(loss)][j % 3][(j // 3) ^ int(j % 3 == 0)]
            for j in range(6)
        ]
        for k in range(len(loss))
    ]
    out = []
    for c in (*range(65), 256):
        prices = [
            forget(L, 256 * S, c * S, False, (0, 1, 2), mode, S, True)[0][0]
            for mode in (0, 1)
        ]
        out.append([c, *prices, classify(c, prices[0])])
    return out
