"""Pay the fifth change separately on both marked rival histories."""

from itertools import combinations, pairwise, product

import numpy as np

from ..sixtyone import movement_keep as k
from ..sixtyone import movement_nineteen as p
from ._write import emit


def intervals(word, j):
    w = [p.C[d][j] for d in word]
    pairs = [(x, y) for x, y in combinations(range(len(word)), 2) if w[x] == w[y]]
    return [
        (u, v, x, y)
        for (u, v), (x, y) in combinations(pairs, 2)
        if v <= x and v - u - 1 + y - x - 1 <= 8
    ]


def illegal():
    seq = p.W + (2,)
    reports = set()
    stats = []
    for j, (a, b) in enumerate(p.RIVALS):
        assert not intervals(p.W, j)
        hits = intervals(seq, j)
        assert hits == intervals(seq + (11,), j)
        for u, v, x, y in hits:
            assert y == 14 and v - u + y - x >= 9
        if not hits:
            continue
        for L in (7, 8):
            count = 0
            for u, v, x, y in hits:
                banned = set(range(u + 1, v)) | set(range(x + 1, y))
                if len(banned) > L:
                    continue
                for extra in combinations(
                    sorted(set(range(15)) - banned - {u, v, x, y}), L - len(banned)
                ):
                    lies = sorted(banned | set(extra))
                    truth = sorted(set(range(15)) - set(lies))
                    switches = [
                        (s, t)
                        for s, t in pairwise(truth)
                        if p.C[seq[s]][j] != p.C[seq[t]][j]
                    ]
                    assert len(switches) == 12 - L
                    for dates in product(*(range(s + 1, t + 1) for s, t in switches)):
                        for sides in product(range(2), repeat=len(switches)):
                            g, h = 1, p.C[seq[truth[0]]][j]
                            A = []
                            B = []
                            for i, d in enumerate(seq):
                                if i in dates:
                                    r = dates.index(i)
                                    val = p.C[seq[switches[r][1]]][j]
                                    if sides[r]:
                                        h = g * val % 13
                                    else:
                                        g = h * pow(val, -1, 13) % 13
                                A.append(p.Q[d][a] * g % 13)
                                B.append(p.Q[d][b] * h % 13)
                            assert [i for i in range(15) if A[i] == B[i]] == truth
                            for q in range(L - 4, 5):
                                for bad in combinations(lies, q):
                                    y0 = B[0] if 0 in bad else A[0]
                                    inv = pow(y0, -1, 13)
                                    reports.add(
                                        tuple(
                                            ((B[i] if i in bad else A[i]) * inv) % 13
                                            for i in range(14)
                                        )
                                    )
                                    count += 1
            stats.append([j, L, count])
    return np.array(sorted(reports), dtype=np.uint8), stats


def risky(Y):
    H = p.prefix_states(Y, p.Q, 5, p.W)
    costs = []
    for a, b in p.RIVALS:
        cases = [[0] * 13 for _ in range(3)]
        for t in (12, 13):
            for i, j, h in product(range(6), range(5), range(6)):
                e = t - i - j - h
                if not 0 <= e <= 4:
                    continue
                A = H[a][i][j]
                B = H[b][h][e]
                if not any(A) or not any(B):
                    continue
                for g, u in enumerate(A, 1):
                    for z, v in enumerate(B, 1):
                        r = z * pow(g, -1, 13) % 13
                        if t == 12:
                            cases[0][r] |= u & v
                            if j + e < 8:
                                cases[1][r] |= u & v
                        else:
                            cases[2][r] |= u & v
        costs.append(cases)
    return costs


def fail(costs, a, b):
    # distinct successive ratios for every pair
    bad = 0
    for j, (first, second, _) in enumerate(costs):
        x, y = p.C[a][j], p.C[b][j]
        assert x != y
        bad |= first[x] | second[y]
    return bad


def run():
    Y, stats = illegal()
    H = risky(Y)
    full = (1 << len(Y)) - 1
    assert fail(H, 2, 11) == full
    tails = [
        (i, j)
        for i, j in product(range(14), repeat=2)
        if all(a != b for a, b in zip(p.C[i], p.C[j]))
    ]
    used = []
    while full:
        n, i, j = min(((full & fail(H, i, j)).bit_count(), i, j) for i, j in tails)
        used.append([i, j, n])
        if n == full.bit_count():
            break
        full &= fail(H, i, j)
    earlier = p.read("movement_nineteen", 61)
    tied = p.read("movement_seventeen_pool", 60)["unresolved"]
    old = risky(np.asarray(tied, dtype=np.uint8))
    wagers = [
        [i, j, fail(old, i, j).bit_count()]
        for i, j in [(2, 11), *((i, j) for i, j, n in used)]
    ]
    controls = []
    for f in earlier["lower"]["receipts"]:
        a, b = f["pair"]
        c = p.RIVALS.index((a, b))
        open = f["word"]
        row = np.asarray([f["replies"]], dtype=np.uint8)
        g = p.prefix_states(row, p.Q, 5, open)
        assert all(g[t][5][4].count(1) > 0 for t in (a, b))
        controls.append([open, sorted({w[c] for w in p.C} - set(f["seen"]))])
    assert len(controls) == 8 and len(tied) == 36
    return {
        "stats": stats,
        "count": len(Y),
        "pairs": used,
        "first": Y[0].tolist(),
        "eight": controls,
        "old": wagers,
        "fails": full.bit_count(),
        "original": k.read("movement_phase", 60)["first_failure"]["order"],
    }


if __name__ == "__main__":
    emit(run)
