"""Four-withdrawal incidence and two directed receipt controls."""

import operator
from collections import Counter
from itertools import product

from ..fiftyeight._horizons_rights import LETTERS, RAW, pur
from ._durable_lanes import run as lanes


def hits(F, threshold):
    """Clauses hitting exactly j names, tracked only through the threshold."""
    small = [pur.union(F)] + [0] * threshold
    for x in F:
        for j in range(threshold, 0, -1):
            small[j] = (small[j] & ~x) | (small[j - 1] & x)
        small[0] &= ~x
    exposed = pur.union(small[1:])
    return [i for i, x in enumerate(F) if x & exposed]


def installation():
    from scipy.optimize import linear_sum_assignment

    raw, sig, roster, _ = pur.alphabets()

    def assign(*groups, fixed=None):
        if not fixed:
            fixed = [
                [i for i, g in enumerate(sig) if g in allowed] for allowed in groups
            ]
        table = [
            [min((len(pur.swaps(row, raw[q])), q) for q in g) for g in fixed]
            for row in (roster * 3)[:24]
        ]
        _, perm = linear_sum_assignment([[n for n, _ in row] * 4 for row in table])
        path = [[int(g % 6), *row[g % 6]] for row, g in zip(table, perm, strict=True)]
        return [sum(n for _, n, q in path), path]

    return {
        "seed": assign((17,), (18,), (19, 24), (20,), (20,), (26,)),
        "middle_68": assign((1,), (5, 13, 15), (5, 13, 15), (11, 21), (17,), (24,)),
        "middle_34": assign((7,), (11,), (19,), (24,), (24,), (25, 26)),
        "raw": assign(fixed=[[i] for i in RAW]),
    }


def partial(mode, E):
    """Relative incidence on clauses missed by the chosen weakest mate."""
    K = list(E)
    path = pur.Path(pur.__file__).parent.parent / "fiftysix/_privatepanels.txt"
    bounds = Counter()
    seen = 0
    for line in path.read_text().splitlines():
        task, *key = line.split()
        if task != mode:
            continue
        seen += 1
        F = tuple(K[int(i)] for i in key)
        P = pur.private(F)
        U = pur.union(F)
        M = [[] for _ in F]
        for x in K:
            if x & ~U:
                continue
            for i, p in enumerate(P):
                if p & x and all(r == p or r & ~x for r in P):
                    M[i].append(x)
        for i, p in enumerate(P):
            for b in M[i]:
                R = p & ~b
                if R:
                    other = sum(
                        any(x & R for x in L) for j, L in enumerate(M) if j != i
                    )
                    bounds[R.bit_count(), other] += 1
    return [seen, sorted((*k, v) for k, v in bounds.items())]


def crossed(E):
    from functools import reduce

    K = list(E)
    # Search a pair of labels with one proper subgroup between the
    # zero-hit and two-hit clauses. All other slots are replicated.
    for agenda, first in [(19, 522), (24, 702)]:
        for a, b, c, d, i, j in product(
            range(560, 564),
            range(558, 560),
            range(577, 581),
            range(576, 578),
            range(2),
            range(2),
        ):
            q = [
                [450 + i] * 4,
                [486 + i] * 4,
                [first + i] * 4,
                [a, b, b, b],
                [c, d, d, d],
                [774 + j] * 4,
            ]
            G = [[K[t] for t in s] for s in q]
            full = [pur.union(s) for s in G]
            if not all(
                reduce(int.__and__, s) & ~pur.union(full[:l] + full[l + 1 :])
                for l, s in enumerate(G)
            ):
                continue
            U = pur.union(full)
            outside = K.index(next(x for x in K if x & ~U))
            Q = reduce(operator.iadd, q, [])
            W = [K[k] for k in Q]
            background = pur.union(W[l] for l in range(24) if l not in (12, 16))
            if W[12] & W[16] & ~background and W[12] & ~(background | W[16]):
                yield agenda, Q, outside
                break


def replace(E, Q, outside):
    K = list(E)
    F = [K[i] for i in Q]
    assert len(hits(F, 4)) == 24 and K[outside] & ~pur.union(F)
    first = []
    for i, outgoing in enumerate(Q):
        # If retiring an A name, copy B. If retiring B copy A.
        x = Q[16 if 12 <= i < 16 else 12]
        G = F.copy()
        G[i] = K[x]
        names = hits(G, 3)
        assert len(names) >= 5
        choices = []
        for j in range(24):
            H = G.copy()
            for h in (0, 4, 12, 16):
                H[j] = F[h]
                active = hits(H, 2)
                if len(active) >= 2:
                    choices.append([j, Q[h], active])
                    break
            else:
                raise ValueError([i, j])
        # Every second arrival is inside the old union. The third
        # therefore has a private clause regardless of who retires.
        first.append([outgoing, x, names, choices])
    return {
        "markings": [E[K[i]][0] for i in Q],
        "outside": E[K[outside]][0],
        "masks": Q,
        "first": first,
    }


def repeated(E, L):
    F = tuple(L[t] for t in LETTERS)
    P = pur.private(F)
    U = pur.union(F)
    assert all(P)
    X = {x & ~U for x in E if x & ~U}
    gains = []
    for r, p in enumerate(P):
        tags = [
            (10, 2, 1) if r == 0 else (6, 2, 1) if r < 3 else (1, 2, 1),
            (21, 8, 9) if r < 3 else (10, 53, 1),
            (30, 23, 1),
        ]
        x, y, z = [L[t] for t in tags]
        assert p & ~x and all(pur.private(tuple(w & ~U for w in (x, y, z))))
        G = list(F * 4)
        counts = [len(hits(G, 4))]
        for i, k in enumerate([x, y, z]):
            G[(r + i) % 6] = k
            counts.append(len(hits(G, 3 - i)))
        gains.append([r, tags, counts])
    return [len(X), gains]


def run(times, inputs):
    result = {"orders": installation(), "lanes": lanes()}
    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    for mode in ("first", "recent"):
        E, L = pur.letters(mode, data, masks)
        panels = {str(a): replace(E, Q, t) for a, Q, t in crossed(E)}
        result[mode] = {"crossed": panels, "summary": partial(mode, E)}
        if mode == "recent":
            result["repeated"] = repeated(E, L)
    return result
