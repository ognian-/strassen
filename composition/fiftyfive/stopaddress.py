"""One damaged bit across the whole private interrogation and variable reply."""

from itertools import combinations, permutations, product

from ..fiftyfour.common import past
from ..fiftythree.queries import outcome, relations


def games():
    S = past(54, "reassign")
    for shape, panel in [
        ([4, 2, 2], "timingwords"),
        ([3, 3, 2], "thirdlie"),
        ([4, 4], "namedcuts"),
        ([4, 4, 0], "namedcuts"),
    ]:
        if shape[-1] == 0:
            K = past(54, "shelves")[3][0]
            Q = next(V[-1] for V in past(54, "shortshelf") if V[:3] == [3, 0, 14335])
            V = [
                (w, relations(w) | (int(w[0] == 0) << 28), r)
                for w, r in zip(sorted(set(permutations(K))), Q, strict=True)
            ]
        else:
            V = next(Z for J, R, Z in S if J == shape)
        if panel == "namedcuts":
            _, _, A, B, T = past(54, panel)["programs"][2 if shape[-1] == 0 else 0]
            game = [r for r, z in T]
        else:
            _, A, B, game = past(54, panel)[0]
        assert A == B
        yield shape, A, V, game[1][1]


def paths(A, V, T):
    P = [0] * len(A)
    L = [0] * len(A)
    truth = set()
    noisy = []
    allpaths = []
    forced = set()
    for i, (_, x, D) in enumerate(V):
        F = outcome(D, (0, 1), "pick")
        if len(F) == 1:
            forced.update(F)
        for j in range(len(T)):
            p = t = 0
            while T[p][0] >= 0:
                k, b, c = T[p]
                t += 1
                p = c if (((x >> k) & 1) ^ (t == j)) else b
            a = T[p][1]
            assert tuple(A[a]) in F
            if j == 0:
                P[a] = max(P[a], t)
                truth.add(p)
                top = t
            else:
                noisy.append((p, a, t))
            allpaths.append((p, a, t, j, i, F))
            if j == top:
                break
    for p, a, t in noisy:
        if p not in truth:
            L[a] = max(L[a], t)
    assert forced == set(map(tuple, A)) and min(P) > 0 and min(L) == max(L)
    return P, L[0], truth, allpaths


def centres(n):
    W = []
    for i in range(1 << n):
        if all((i ^ j).bit_count() >= 3 for j in W):
            W.append(i)
    assert len(W) == [1, 1, 1, 2, 2, 4, 8, 16][n]
    return W


def solve(P, D, width, bits, separate=False):
    """Minimize the worst total depth plus reply, or sum of the two maxima."""
    group = sorted(range(len(P)), key=lambda i: (-P[i], i))
    size = min(2**bits, width + 1)
    H = [centres(k) for k in range(width + 1)]
    for cap in range(D, D + width + 1):
        m = cap - D
        for menu in combinations(range(width + 1), size):
            # For each possible packing count in each allowed length, assign
            # the shortest protected words to the longest honest depths.
            for counts in product(*(range(min(len(P), len(H[k])) + 1) for k in menu)):
                if sum(counts) != len(P):
                    continue
                books = [
                    (k, w) for k, v in zip(menu, counts, strict=True) for w in H[k][:v]
                ]
                if any(
                    k + (D if separate else P[i]) > cap
                    for i, (k, w) in zip(group, books, strict=True)
                ):
                    continue
                left = [
                    (k, t)
                    for k in menu
                    if k <= m
                    for t in range(1 << k)
                    if all(n != k or (t ^ w).bit_count() > 1 for n, w in books)
                ]
                if len(left) < sum(k > m for k, w in books):
                    continue
                protect = [None] * len(P)
                spent = protect.copy()
                for i, (k, w) in zip(group, books, strict=True):
                    protect[i] = (k, w)
                    spent[i] = (k, w) if k <= m else left.pop()
                return cap, menu, protect, spent
    raise AssertionError


def replay(A, truth, rows, solution):
    cap, menu, protect, spent = solution
    heard = {}
    cost = 0
    for p, a, t, j, i, F in rows:
        k, w = (protect if p in truth else spent)[a]
        assert k in menu
        cost = max(cost, t + k)
        for r in [w] + ([w ^ (1 << h) for h in range(k)] if not j else []):
            z = heard.setdefault((k, r), [a, set(F), 0])
            z[1].intersection_update(F)
            z[2] += 1
            assert z[0] == a and tuple(A[a]) in z[1]
    assert cost <= cap
    return [
        cost,
        len(heard),
        sum(r[2] for r in heard.values()),
        min(len(r[1]) for r in heard.values()),
    ]


def run(times, inputs):
    S = past(54, "latecodes")
    out = []
    for row, (shape, A, V, T) in zip(S, games(), strict=True):
        assert row[:2] == [shape, A]
        P, D, truth, rows = paths(A, V, T)
        h, width = row[2][1][:2]
        assert h == D and len(centres(width)) >= len(P)
        result = []
        for separate in [True, False]:
            table = []
            for b in range(width.bit_length() + 1):
                q = solve(P, D, width, b, separate)
                table.append([b, *q, replay(A, truth, rows, q)])
            assert table[0][1] == D + width
            result.append(table)
        out.append(
            {
                "counts": shape,
                "depth": D,
                "honest": P,
                "received": [len(V), len(rows)],
                "separate": result[0],
                "combined": result[1],
            }
        )
    return out
