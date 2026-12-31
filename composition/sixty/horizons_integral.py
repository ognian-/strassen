"""Rank-four congruences, physical four-loss panels and an odd obstruction."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from ..fiftyeight.calibrations_joint import past, receiver
from ..fiftyfive import _oddminor as om


def rank_four():
    """Track all 64 linear choices from the seven frequencies into two bits."""
    allbits = (1 << 64) - 1
    maps = list(product(range(4), repeat=3))
    # A missing nonzero member of a triple is as admissible as a missing zero.
    options = [1, 3, 5, 9, 7, 11, 13, 14, 15]
    F = Counter({(allbits, 0, allbits, False, 0): 1})
    for r in range(1, 8):
        cols = []
        for m in maps:
            h = 0
            for i, v in enumerate(m):
                if r >> i & 1:
                    h ^= v
            cols.append(1 << h)
        G = Counter()
        for B in options:
            present = sum(1 << i for i, x in enumerate(cols) if B & x)
            available = allbits if B.bit_count() >= 3 else present
            for (A, D, P, slack, n), w in F.items():
                G[
                    A & available,
                    (D ^ (allbits ^ present)) & A & available,
                    P & present,
                    slack or B == 15,
                    n + int(B.bit_count() == 3),
                ] += w
        F = G
    records = Counter()
    for (A, D, P, slack, n), w in F.items():
        assert A
        records[
            n, "pairing" if P else "doubled" if D == A and not slack else "integral"
        ] += w
    assert sum(records.values()) == 9**7
    return [[n, k, v] for (n, k), v in sorted(records.items())]


def odd_null(A):
    """Row elimination over F_3 using the positive and negative masks."""
    pairs = list(zip(om.enc((A % 3) == 1), om.enc((A % 3) == 2), strict=True))
    P = {}
    for x, y in pairs:
        while x or y:
            i = (x | y).bit_length() - 1
            if y >> i:
                x, y = y, x
            if i not in P:
                P[i] = x, y
                break
            u, v = P[i]
            z = ~(x | y)
            w = ~(u | v)
            x, y = x & w | v & z | y & u, y & w | u & z | x & v
    if len(P) == A.shape[1]:
        return None
    h = 1 << next(i for i in range(A.shape[1]) if i not in P)
    k = 0
    for i, (x, y) in sorted(P.items()):
        r = (
            (x & h).bit_count()
            + (y & k).bit_count()
            - (x & k).bit_count()
            - (y & h).bit_count()
        ) % 3
        if r == 1:
            k |= 1 << i
        elif r == 2:
            h |= 1 << i
    null = [(h >> i & 1) - (k >> i & 1) for i in range(A.shape[1])]
    assert not np.any((A @ null) % 3)
    return null


def pair_ids(sig):
    """List of the 0-, 1- and 2-subsets. Their sums must be distinct."""
    n = len(sig)
    a, b = np.triu_indices(n + 1, 1)
    a = np.append(a, n)
    b = np.append(b, n)
    return a, b


def panel(p):
    U, installed = receiver(p)
    n = len(installed)
    en = past(57, "binthree")[str(p)]["anchors"]["entrants"]
    stock = installed + en
    spare = sorted(set(range(len(U))) - set(stock))
    inv = om.inverse(U[installed], bits=2)
    S = np.zeros((len(spare) + 2, len(stock) + 1), np.int8)
    S[:, :n] = om.exact(U[en + spare], inv) & 1
    S[0, n] = S[1, n + 1] = 1
    # Fix a short actual prefix, then add physical rows on the residual pairs.
    initial = [v[1] for v in past(59, "binboth")[p - 6]["binary"]]
    selected = [0, 1] + [2 + spare.index(x) for x in initial]
    count = [9, 13, 21][p - 6]
    for j in np.argsort(-S.sum(1), kind="stable").tolist():
        if len(selected) >= count + 2:
            break
        if j not in selected:
            selected.append(j)
    a, b = pair_ids(stock)

    def values(ids):
        mask = (1 << np.arange(len(ids), dtype=np.int64)) @ S[ids]
        return mask[a] ^ mask[b]

    x = values(selected)
    order = x.argsort(kind="stable")
    eq = np.flatnonzero(np.diff(x[order]) == 0)
    # Pairs tied after the prefix. Generate all pairs within a collision class.
    left = eq.copy()
    right = eq + 1
    lines = []
    while len(left):
        lines.append(
            np.stack(
                (a[order[left]], b[order[left]], a[order[right]], b[order[right]]),
                axis=1,
            )
        )
        right = right + 1
        keep = (right < len(x)) & (
            x[order[left]] == x[order[np.minimum(right, len(x) - 1)]]
        )
        left = left[keep]
        right = right[keep]
    M = np.unique(np.sort(np.vstack(lines), axis=1), axis=0)
    stages = []
    assert not any(len(set(t)) < 4 for t in M)
    while len(M):
        score = np.zeros(len(S), np.int64)
        for t in range(0, len(M), 2048):
            i, j, k, l = M[t : t + 2048].T
            score += (S[:, i] ^ S[:, j] ^ S[:, k] ^ S[:, l]).sum(1)
        w = int(score.argmax())
        stages.append([len(M), int(score[w]), (en + spare)[w]])
        if not score[w]:
            break
        selected.append(w)
        i, j, k, l = M.T
        M = M[(S[w, i] ^ S[w, j] ^ S[w, k] ^ S[w, l]) == 0]
    if not len(M):
        assert len(selected) < 63
        assert len(np.unique(values(selected))) == len(a)
    out = {
        "states": n,
        "entrants": en,
        "floor": [12, 15, 19][p - 6],
        "chosen": [(en + spare)[z] for z in selected[2:]],
        "stages": stages,
        "unrepaired": len(M),
        "example": M[:2].tolist(),
    }
    # A different clock. Drop four from the square and add two named stock
    # members after disclosure. Independently test for an actual odd loss.
    if p <= 7:
        slots = [*en, *out["chosen"][:2]]
        for cut in combinations(range(n), 4):
            if len(om.binary(S[selected[:4]][:, list(cut)])[0]) < 4:
                continue
            A = U[[v for i, v in enumerate(installed) if i not in cut] + slots]
            v = odd_null(A)
            if v is not None:
                assert np.any((U @ v) % 3)
                out["index_three_divisor"] = [list(cut), slots, v]
                break
        assert "index_three_divisor" in out
    return out


def run():
    return {"congruences": rank_four(), "stocks": [panel(p) for p in (6, 7, 8)]}
