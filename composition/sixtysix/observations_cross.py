"""A second incidence at every destination, tested on two other geometries."""

from collections import Counter
from functools import lru_cache
from itertools import combinations as choose
from itertools import product

from ..sixtyfive.observations_walsh import columns, score, singular
from ..sixtyone.observations_glue import PARENTS, letters
from ._write import emit


def solve(top):
    C, U = columns(top)
    V = ((1 << len(C)) - 1) ^ U
    N = [
        sum((x in t[:2] or y in t[:2]) << i for i, t in enumerate(C)) for x, y, *_ in C
    ]

    @lru_cache(None)
    def ok(S, A, B):
        if not A:
            S &= V
        if not B:
            S &= U
        if (S & U).bit_count() < A or (S & V).bit_count() < B:
            return False
        if not A + B:
            return True
        h = S.bit_length() - 1
        return ok(S & ~N[h], A - ((U >> h) & 1), B - ((V >> h) & 1)) or ok(
            S ^ (1 << h), A, B
        )

    R = [[], [], []]
    for x, y in choose(range(3, 16), 2):
        for a, b in product([1, -1], repeat=2):
            t = (x, y, a, b)
            hi = sum((score(t, c) == 1) << i for i, c in enumerate(C)) & U
            lo = sum(
                (score(t, c) == 0 and singular(t, c)) << i for i, c in enumerate(C)
            )
            R[1].append(((1 << x) | (1 << y), hi | (lo & V), t))
            if a == 1:
                R[0].append(((1 << x) | (1 << y), lo, t))
    for x in range(3, 16):
        for a in (1, -1):
            t = (x, x, a, 0)
            H = sum((score(t, c) == 1) << i for i, c in enumerate(C))
            B = sum((score(t, c) == 0) << i for i, c in enumerate(C))
            R[2].append((1 << x, H & U | B & V, t))
            if not top:
                R[2].append((1 << x, B, t))
    M = [sum((x in t[:2]) << i for i, t in enumerate(C)) for x in range(16)]
    anchors = (
        [(3, 4, s, 1) for s in (1, -1)]
        + [(4, z, 1, s) for z in (5, 7) for s in (1, -1)]
        + [(4, 8, 1, 1)]
    )

    def test(m):
        return m.bit_count() >= 7 and sum(bool(m & v) for v in M) >= 14 - 2 * top

    def go(task, u, m, A, path, counts, matches):
        counts[len(task)] += 1
        if not task:
            wins = [d for d in range(5) if ok(m, 7 - d, d)]
            if wins:
                matches.append([path, wins, [c for i, c in enumerate(C) if m >> i & 1]])
            return
        k, *rest = task
        for i, (r, v, t) in enumerate(A[k]):
            if r & u or not test(m & v):
                continue
            D = A[:]
            D[k] = A[k][i + 1 :]
            go(rest, u | r, v & m, D, path + [t], counts, matches)

    answer = []
    for job in ([2, 2, 1, 1], [2, 2, 1, 0], [2, 2, 0, 0]):
        counts = [0] * (len(job) + 1)
        matches = []
        for t in anchors:
            ((u, m, _),) = [p for p in R[1] if p[2] == t]
            go(job, u, m, R, [t], counts, matches)
        answer.append([job, counts, matches])
    return {"results": answer, "anchors": anchors}


def double():
    A = sorted(
        {
            tuple(sorted(letters(o)))
            for p in PARENTS
            for o in choose(p, 3)
            if len(letters(o)) == 3
        }
    )
    U = sorted(set(sum(A, ())))
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    from pysat.solvers import Cadical195

    total = []
    for h in range(0, 10, 3):
        v = IDPool()
        slots = [(v.id((t, j)), Y) for t, Y in enumerate(A) for j in range(2)]
        clauses = []
        for y in U:
            clauses.extend(
                CardEnc.equals([i for i, Y in slots if y in Y], 2, vpool=v).clauses
            )
        clauses.extend(
            CardEnc.equals(
                [i for i, Y in slots if sum(len(t) == 2 for t in Y) == 1], h, vpool=v
            ).clauses
        )
        with Cadical195(bootstrap_with=clauses) as s:
            if s.solve():
                X = set(s.get_model())
                W = [Y for i, Y in slots if i in X]
                assert Counter(sum(W, ())) == Counter(U * 2)
                total.append([h, W])
            else:
                total.append([h, None])
    return [len(A), total]


def rank(X):
    R = {}
    for x in X:
        while x and x.bit_length() in R:
            x ^= R[x.bit_length()]
        if x:
            R[x.bit_length()] = x
    return len(R)


def squares(bad):
    A = range(5)
    T = list(choose(A, 3))
    B = [p for p in choose(A, 2) if p not in bad]
    E = [[i for i, t in enumerate(T) if set(p) <= set(t)] for p in B]
    for v in range(32):

        def row(t, j, v=v):
            return sum(
                1 << l
                for l, p in enumerate(B)
                if j in p and set(p) <= set(t) and v >> next(iter(set(t) - set(p))) & 1
            )

        choices = []
        for t in T:
            X = list(map(lambda j, t=t: row(t, j), t))
            choices.append(
                {
                    0: [0, 0, 0],
                    **{x: [int(i == j) for i in range(3)] for j, x in enumerate(X)},
                }
            )
        for om in product(*E):
            L = [
                sum(1 << j for j in range(len(B)) if i in E[j] and i != om[j])
                for i in range(10)
            ]
            if all(x in D for x, D in zip(L, choices, strict=True)) and rank(L) == 7:
                assert all(rank(L[:i] + L[i + 1 :]) == 7 for i in range(10))
                return [bad, v, L, [D[x] for x, D in zip(L, choices, strict=True)]]
    raise ValueError(bad)


def run():
    return {
        "walsh": solve(False),
        "pappus": double(),
        "squares": [
            squares([tuple(map(int, p)) for p in w.split()])
            for w in ["01 02 03", "01 12 23", "01 02 12", "01 02 34"]
        ],
    }


if __name__ == "__main__":
    emit(run)
