"""Binary tests by simultaneous unit increases on six labelled axes."""

from functools import lru_cache
from itertools import combinations, permutations
from math import prod

EDGES = list(combinations(range(6), 2))
QUESTIONS = [
    vertices for size in (4, 5, 3, 2, 6) for vertices in combinations(range(6), size)
]
YES = [
    sum(1 << i for i, (a, b) in enumerate(EDGES) if a in S and b in S)
    for S in QUESTIONS
]
# Bit 15 means that there is no edge. The possible letters are read as
# "strictly below the diagonal prediction" and "equal".
ALL = (1 << 16) - 1


def determinant(A):
    total = 0
    for p in permutations(range(len(A))):
        inv = sum(p[i] > p[j] for i, j in combinations(range(len(A)), 2))
        total += (-1) ** inv * prod(A[i][u] for i, u in enumerate(p))
    return total


def matching(M, V):
    if not V:
        return 1
    i, *rest = V
    return M[i][i] * matching(M, rest) - sum(
        M[i][j] ** 2 * matching(M, [q for q in rest if q != j]) for j in rest if M[i][j]
    )


def checks():
    # Literal unary increases and a diagonal control. For one edge set C_ii=1
    # and C_ab=-3/5. Then 16 C^{-1} is integral, with edge block (25,15,25).
    n = 6
    pinsets = [()] + [(i,) for i in range(n)] + QUESTIONS
    m = [[16 * int(i == j) for j in range(n)] for i in range(n)]
    m[0][0] = m[1][1] = 25
    m[0][1] = m[1][0] = 15
    L = determinant(m)
    ratios = {}
    for S in pinsets:
        mat = [r.copy() for r in m]
        for j in S:
            mat[j][j] += 16
        T = determinant(mat)
        assert T == matching(mat, list(range(n)))
        assert (T < L * (1 << len(S))) == (0 in S and 1 in S)
        assert T * 25 == L * (
            (25 << len(S)) - (9 << (len(S) - 2) if 0 in S and 1 in S else 0)
        )
        ratios[S] = T
    # All labelled forests through five vertices with signed widths.
    counts = []
    for d in range(1, 6):
        E = list(combinations(range(d), 2))
        c = 0
        for g in range(1 << len(E)):
            ids = [1 << i for i in range(d)]
            M = [[0] * d for _ in range(d)]
            for k, (i, j) in enumerate(E):
                if not (g >> k & 1):
                    continue
                if ids[i] == ids[j]:
                    break
                u = ids[i] | ids[j]
                ids = [u if x & u else x for x in ids]
                M[i][j] = M[j][i] = 1 + (k + g) % 3
            else:
                for i in range(d):
                    M[i][i] = (g + 3 * i) % 9 - 4
                assert determinant(M) == matching(M, list(range(d)))
                c += 1
        counts.append(c)
    tri = [[0, 2, 3], [2, 0, 5], [3, 5, 0]]
    assert matching(tri, [0, 1, 2]) == 0 and determinant(tri) == 60
    return {"by_size": counts, "unit_patterns": len(ratios), "triangle_formal": 60}


def weight(untouched, spent, remain):
    return (remain + 1) * untouched.bit_count() + spent.bit_count()


def build():
    # Shared subtrees are addressed by their surviving candidates and budget.
    tree = {}

    @lru_cache(None)
    def possible(u, v, t):
        assert not (u & v)
        if (u | v).bit_count() <= 1:
            return True
        if not t or weight(u, v, t) > 1 << t:
            return False
        options = []
        for i, Q in enumerate(YES):
            truth = (u & Q, (v & Q) | (u & ~Q))
            false = (u & ~Q, (v & ~Q) | (u & Q))
            a, b = [weight(*s, t - 1) for s in (truth, false)]
            if max(a, b) <= 1 << (t - 1):
                options.append((abs(a - b), i, truth, false))
        for _, i, truth, false in sorted(options):
            if possible(*truth, t - 1) and possible(*false, t - 1):
                tree[(u, v, t)] = i
                return True
        return False

    for size in (15, 16):
        assert not possible((1 << size) - 1, 0, 7)
    assert possible(ALL, 0, 8)
    return tree


def replay(tree):
    # Independent histories of errors. Recompute the public state from
    # disagreement counts, with no calls to the construction recursion.
    used = set()
    depth = [0] * 9
    for actual in range(16):
        for lie in range(9):  # 8 is a truthful history
            mismatches = [0] * 16
            steps = 0
            while sum(k <= 1 for k in mismatches) > 1:
                assert steps < 8
                u, v = [
                    sum(1 << j for j, x in enumerate(mismatches) if x == k)
                    for k in (0, 1)
                ]
                addr = u, v, 8 - steps
                used.add(addr)
                group = QUESTIONS[tree[addr]]
                predictions = [i in group and j in group for i, j in EDGES] + [False]
                result = predictions[actual] ^ (lie == steps)
                mismatches = [
                    t + int(a != result) for t, a in zip(mismatches, predictions)
                ]
                steps += 1
            assert mismatches[actual] <= 1
            depth[steps] += 1
    return depth, sorted([u, v, t, list(QUESTIONS[tree[u, v, t]])] for u, v, t in used)


def fixed():
    # Complements of the edges of K_{3,3}.
    panel = [
        tuple(q for q in range(6) if q not in (i, j))
        for i in range(3)
        for j in range(3, 6)
    ]
    words = [
        sum((YES[QUESTIONS.index(S)] >> i & 1) << j for j, S in enumerate(panel))
        for i in range(16)
    ]
    d = min((u ^ v).bit_count() for u, v in combinations(words, 2))
    assert (
        d == 3
        and len({u ^ e for u in words for e in [0, *[1 << i for i in range(9)]]}) == 160
    )
    # Six incident bits per vertex force at least 36 total vertex appearances.
    # Each query separates k(k-1)(6-k) pairs of incident edges.
    table = [k * (k - 1) * (6 - k) for k in range(7)]
    assert all(4 * k + table[k] <= 40 for k in range(7))
    assert 8 * 40 < 4 * 36 + 3 * 60
    return {"panels": panel, "words": words, "distance": d, "incident": table}


def run():
    depth, tree = replay(build())
    return {
        "controls": checks(),
        "fixed": fixed(),
        "adaptive": {"trials": sum(depth), "depth": depth, "nodes": tree},
    }
