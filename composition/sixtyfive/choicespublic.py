"""Simultaneous priority tests with windows and their legal suffix domains."""

from functools import cache
from itertools import combinations, permutations

from pysat.solvers import Solver

from ..sixtyone.choicesboxes import bits, fork, past
from ._write import emit


def direct(n):
    duties = []
    labels = range(1, n)
    for k in range(2, n):
        rules = [(set(u), i) for u in combinations(labels, k) for i in u]
        choices = []
        for p in permutations(labels):
            choices.append(
                sum(
                    1 << j
                    for j, (u, i) in enumerate(rules)
                    if next(x for x in p if x in u) == i
                )
            )
        bad = 0
        for bans in range(1 << len(rules)):
            residual = set(labels)
            while residual:
                R = {
                    i
                    for j, (u, i) in enumerate(rules)
                    if bans >> j & 1 and u <= residual
                }
                if R == residual:
                    break
                residual = R
            assert bool(residual) == all(bans & d for d in choices)
            bad += bool(residual)
        duties.append([k, len(rules), bad])
    return duties


def formula(F, words):
    P, good, _W, A, maps = F
    G = list(bits(good))
    cells = {}
    serial = 1
    cacheG = {}
    S = Solver(name="g4")
    S.add_clause([1])
    for m in maps:
        required = []
        for i, y in enumerate(m):
            if i >= len(G):
                if (i, y) not in cells:
                    serial += 1
                    cells[i, y] = serial
                required.append(-cells[i, y])
        S.add_clause(required)

    @cache
    def gate(alt, args):
        nonlocal serial
        if len(args) == 1:
            return args[0]
        serial += 1
        if alt:
            S.add_clause([-serial, *args])
        else:
            for a in args:
                S.add_clause([-serial, a])
        return serial

    def conj(xs):
        if 0 in xs:
            return 0
        t = xs - {1}
        return gate(False, tuple(sorted(t))) if t else 1

    def disj(xs):
        if 1 in xs:
            return 1
        t = xs - {0}
        return gate(True, tuple(sorted(t))) if t else 0

    @cache
    def frame(T):
        if not T:
            return {x: [int(x == y) for y in G] for x in G}
        R = frame(T[1:])
        L = A[T[0]]
        if T[0] not in cacheG:
            cacheG[T[0]] = [list(bits(L[y] & good)) for y in G]
        adj = cacheG[T[0]]
        F0 = {x: [disj({r[j] for j in l}) for l in adj] for x, r in R.items()}
        Z = {}
        for x, m in enumerate(L):
            v = [F0[i] for i in bits(m) if i in F0]
            if v:
                Z[x] = [conj({cells.get((x, y), 1), *a}) for y, a in enumerate(zip(*v))]
        return Z

    records = []
    for T in words:
        R = frame(tuple(T))
        for row in R.values():
            v = disj(set(row))
            assert v
            S.add_clause([v])
        records.append([T, len(R)])
    tests = []
    for widths in ([2], [3], [4], [2, 3], [2, 4], [3, 4]):
        tests.append(
            [
                widths,
                S.solve(
                    assumptions=[
                        v for (x, y), v in cells.items() if P[x][0] not in widths
                    ]
                ),
            ]
        )
    print(tests, flush=True)
    sat = S.solve()
    bans = []
    if sat:
        model = set(S.get_model())
        z = [(i, j) for (i, j), v in cells.items() if v not in model]
        missing = [set(enumerate(m)) & set(z) for m in maps]
        for e in list(z):
            if all(y - {e} for y in missing):
                z.remove(e)
                for y in missing:
                    y.discard(e)
        bans = z
    S.delete()
    print(len(P), serial, len(words), sat, len(bans), flush=True)
    return [records, serial, sat, bans, tests]


def fail(F, bans, T):
    P, G, _W, A, _maps = F
    fees = [G] * len(P)
    for i, j in bans:
        fees[i] &= ~(1 << j)
    R = {i: 1 << i for i in bits(G)}
    counts = []
    for k in reversed(T):
        L = A[k]
        seen = {x: sum(1 << i for i in bits(G) if L[i] & m) for x, m in R.items()}
        Z = {}
        for x in range(len(P)):
            v = fees[x]
            found = False
            for y in bits(L[x]):
                if y in seen:
                    v &= seen[y]
                    found = True
            if found:
                Z[x] = v
        R = Z
        counts.append([len(R), sum(q.bit_count() for q in R.values())])
    return [sum(not q for q in R.values()), counts]


WORDS = [
    [5, 2, 0, 19, 16, 10, 0],
    [5, 2, 0, 16, 10, 0, 19, 16, 10, 0],
    [16, 19, 2, 3, 2, 3, 17, 5],
    [3, 1, 19, 3, 3, 1, 0, 16, 19, 5],
    [1, 3, 1, 19, 0, 16, 2, 16, 0, 17, 5],
    [3, 1, 19, 16, 0, 1, 16, 0, 19, 5],
    [4, 1, 19, 0, 3, 1, 16, 0, 19, 5],
    [4, 2, 0, 18, 2],
    [1, 16, 19, 2, 3, 2, 18, 2],
    [16, 19, 2, 4, 3, 17, 16, 0, 2],
    [4, 3, 1, 19, 0, 16, 1, 3, 17, 5],
    [4, 3, 1, 19, 0, 16, 2, 16, 0, 17, 5],
    [16, 19, 0, 2, 17, 17, 2, 17, 0, 1, 3, 6, 0, 7, 0],
    [16, 19, 0, 1, 17, 17, 0, 2, 17, 0, 1, 3, 6, 0, 7, 0],
    [16, 19, 0, 2, 17, 17, 0, 2, 17, 0, 1, 3, 6, 0, 7, 0],
    [16, 19, 2, 17, 17, 0, 2, 17, 0, 3, 3, 1, 3, 17, 5],
    [16, 19, 2, 17, 17, 0, 2, 17, 0, 1, 3, 2, 16, 17, 0, 5],
    [4, 1, 0, 3, 0, 19, 16, 2],
    [3, 1, 0, 19, 16, 19, 2, 3, 2, 16, 0, 17, 5],
    [2, 0, 18, 10, 0],
    [5, 2, 18, 10, 0],
    [5, 18, 10, 0],
    [5, 2, 19, 16, 10, 0],
    [5, 19, 16, 10, 0],
]


def run():
    T = [2, 0, 9, 6, 0]
    F = fork(4)
    small = formula(F, [T])
    assert not small[2]
    allsets = past(64, "choicesall")[1]
    profiles = [fail(F, ban, T)[0] for ban, _, _ in allsets]
    assert min(profiles) > 0
    F = fork(5)
    big = formula(F, WORDS)
    tails = []
    if big[2]:
        bans = big[3]
        assert all(any(m[i] == j for i, j in bans) for m in F[-1])
        tails = [fail(F, bans, T) for T in WORDS]
        assert not any(d for d, _ in tails)
    return {
        "direct": direct(5),
        "small": small,
        "residual": profiles,
        "big": big,
        "w": F[2],
        "tails": tails,
    }


if __name__ == "__main__":
    emit(run)
