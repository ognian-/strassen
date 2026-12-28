"""Common two-write forests at k+3. Keep the receiver's placement hidden."""

from collections import defaultdict
from random import Random

from ..fiftyfive.blindsuffix import assign, verify
from ..fiftyfour._clauses import pack_words
from ..fiftyfour._compass import BOARDS, packed, publics


def worlds():
    F = defaultdict(list)
    for b in BOARDS:
        for i in [1, 2, 3]:
            for (n, p, z), X in publics(b, 32, 0, i).items():
                F[n - len(p)].append(tuple(packed(x) for x in sorted(X)))
    return F


def orient(T, K, seed):
    T = sorted(set(T), key=lambda x: (-len(x), x))
    V = defaultdict(list)
    for i, row in enumerate(T):
        for x in row:
            V[x].append(i)
    rng = Random(seed + 56)
    k = sum(K)
    order = sorted(
        V,
        key=lambda x: (
            -max(len(T[j]) for j in V[x]),
            -sum(len(T[j]) for j in V[x]),
            rng.random(),
        ),
    )
    values = [[0] * 3 for _ in T]
    load = [0] * len(T)
    choice = {}

    def overload(i, a, d=0):
        return max(0, values[i][a] + d - K[a])

    for x in order:
        score = [
            sum(
                (values[j][a] * k - load[j] * lim) / (k + 1 - len(T[j])) ** 4
                for j in V[x]
            )
            for a, lim in enumerate(K)
        ]
        a = min(range(3), key=lambda a: (score[a], rng.random()))
        choice[x] = a
        for j in V[x]:
            values[j][a] += 1
            load[j] += 1
    for t in range(32):
        bad = [(j, a) for j in range(len(T)) for a in range(3) if overload(j, a)]
        if not bad:
            return choice, t
        i, a = rng.choice(bad)
        X, Y = min(
            ((x, b) for x in T[i] if choice[x] == a for b in range(3) if b != a),
            key=lambda pair: (
                sum(
                    overload(j, a, -1)
                    + overload(j, pair[1], 1)
                    - overload(j, a)
                    - overload(j, pair[1])
                    for j in V[pair[0]]
                ),
                rng.random(),
            ),
        )
        choice[X] = Y
        for j in V[X]:
            values[j][a] -= 1
            values[j][Y] += 1
    return None, bad


def encode(F, K, seed, seeds):
    T = sorted(set(F), key=lambda x: (-len(x), x))
    C, steps = orient(T, K, seed)
    assert C
    A = {}
    t = 0
    for i, k in enumerate(K):
        X = {tuple(x for x in f if C[x] == i) for f in T}
        assert max(map(len, X)) == k
        _, U = assign(X, k, seeds[i])
        assert U
        A.update({x: (t + a, t + b) for x, (a, b) in U.items()})
        t += k + 1
    return A, steps, T


def components(h, N, E):
    V = [{u} for u in range(N)]
    for x, y in E:
        if V[x] != V[y]:
            S = V[x] | V[y]
            for z in S:
                V[z] = S
    return sorted({tuple(sorted(v)) for v in V if len(v) > h})


def run(times, inputs):
    # A single alternative wire, selected by trying the largest
    # co-occurrence lists first at length one.
    turns = [(1, 7, 16), (66, 0, 108), (29761, 50, 365)]
    out = []
    for m, F in sorted(worlds().items()):
        k = max(map(len, F))
        K = (6, 5, 5) if m == 1 else (k // 3,) * 3
        assert sum(K) == k
        A, steps, T = encode(
            F, K, 10 if m == 1 else 0, (8, 4, 9) if m == 1 else (0, 0, 0)
        )
        N = k + 3
        x, u, v = turns[m - 1]
        Q = A.copy()
        Q[x] = (u, v)
        changed = [f for f in T if x in f]
        sizes = []
        for code in (A, Q):
            sizes.append([len(w) for w in components(0, N, code.values())])
        assert sizes[0] == sorted(a + 1 for a in K) or sorted(sizes[0]) == sorted(
            a + 1 for a in K
        )
        assert max(sizes[1]) > 1 + max(K)
        s = verify(F, A, N)
        t = verify(F, Q, N)
        assert s[0] == t[0] == max(K)
        data = pack_words(
            [x + (a << 15) + (b << 26) for x, (a, b) in sorted(A.items())], 5
        )
        out.append(
            [
                m,
                k,
                len(F),
                len(T),
                len(A),
                steps,
                s,
                t,
                sizes,
                [x, u, v, len(changed), len(changed[0])],
                data,
            ]
        )
    return {"readers": out}
