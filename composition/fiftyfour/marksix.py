"""Wire controls. Four separate legs, both orientations and the component counts."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from ..fiftythree.pairsets import example
from .common import old
from .contrasts import H


def eto():
    # Eto, Remark C.10. Read binary words with the left bit most significant.
    P = ((0, 1, 15), (8, 5, 3), (4, 12, 2, 9, 13), (10, 6, 14, 11, 7))
    Q = (
        {8: 6},
        {4: 6},
        {1: -6},
        {5: 6},
        {13: -6},
        {3: 6},
        {11: -6},
        {15: 6},
        {2: 2, 10: 2, 9: -2},
        {12: 3, 7: 3},
        {6: 3, 14: -3},
    )
    a = np.array([[int(x in g) for x in range(16)] for g in P])
    b = a * np.array([1, 1, -1, -1])[:, None]
    c = np.array([[int(x in g) for x in range(16)] for g in Q])
    d = np.array([[g.get(x, 0) for x in range(16)] for g in Q])
    target = np.einsum("ab,cd->abcd", np.eye(4, dtype=int), np.eye(11, dtype=int))
    for flip in range(2):
        signs = np.array(
            [
                [H(x ^ (15 * flip), y ^ (15 * flip)) for y in range(16)]
                for x in range(16)
            ]
        )
        x, y, z, t = (m[:, ::-1] if flip else m for m in (a, b, c, d))
        tensor = np.einsum("ai,bi,cj,dj,ij->abcd", x, y, z, t, signs)
        assert np.array_equal(tensor, 6 * target)
    return [int(target.size), int(target.sum())]


def profile(s):
    # Scalar components, or nonscalar rank r, span d, n slots.
    # A circuit with n=d+1 and a reducible component are handled in the proof.
    T = [
        (r, d, n)
        for r in range(1, 4)
        for d in range(2 * r - 1, r + 3)
        if r > 1 or d == 1
        for n in range(d + (2 if d > 1 else 0), 17)
    ]

    def extend(w, i, d, r, n):
        if r >= s:
            assert any(q[0] == 1 for q in w)
            if r == s and sum(q[2] == 1 for q in w) <= (1 if s == 6 else 6):
                yield w
            return
        for j in range(i, len(T)):
            x, y, z = T[j]
            if d + y <= s + 2 and n + z <= 16:
                yield from extend(w + (T[j],), j, d + y, r + x, n + z)

    for w in extend((), 0, 0, 0, 0):
        d = sum(t[1] for t in w)
        isolated = [n for r, dd, n in w if r == 1]
        yield d, isolated, [n for r, dd, n in w if r > 1]


def partitions(T):
    if not T:
        yield ()
        return
    a = min(T)
    for b in sorted(T - {a}):
        c = a ^ b
        if b < c and c in T:
            for z in partitions(T - {a, b, c}):
                yield ((a, b, c), *z)


def obstructions():
    # Incidence vectors on either side of the Walsh matrix.
    def check(H):
        supports = {}
        for i, j in combinations(range(1, 16), 2):
            B = tuple(y for y in range(16) if H[i][y] == H[j][y] == -1)
            assert all(
                H[i][y] + H[j][y] - H[i ^ j][y] == 1 - 4 * (y in B) for y in range(16)
            )
            supports[i, j] = B
        count = Counter()
        for P in partitions(set(range(1, 16))):
            for W in product(*(combinations(p, 2) for p in P)):
                Y = [set(supports[v]) for v in W]
                assert all(len(a & b) == 1 for a, b in combinations(Y, 2))
                for a, b, c in combinations(Y, 3):
                    if a & b & c:
                        killed = sum(v == 1 for v in Counter([*a, *b, *c]).values())
                        assert killed == 9
                        break
                else:
                    killed = sum(
                        v == 2 for v in Counter(y for A in Y for y in A).values()
                    )
                    assert killed == 10
                count[killed] += 1
        return count

    A = [[H(i, j) for j in range(16)] for i in range(16)]
    r = check(A)
    assert r == check(list(zip(*A)))
    return r


def run(times, inputs):
    # Projected construction on three pairs, independently at actual addresses.
    z = example()
    R = (0, 1, 2, 4, 3, 6)
    F = []
    for y in range(16):
        F.append(
            tuple(
                sum(H(x, y) * t for x, t in zip(R[j : j + 2], z["weights"][j : j + 2]))
                for j in (0, 2, 4)
            )
        )
    assert sorted(F) == sorted(z["readings"])
    assert z["group"] == old("pairsets")["positive"]["group"]
    profiles = {}
    for s in (6, 9):
        records = []
        for d, L, E in profile(s):
            k = L.count(1)
            if s == 9:
                assert k >= 2
                if k == 2:
                    assert d == 9 and L.count(2) == 7
                if k == 3:
                    assert L.count(2) >= 14 - d
            elif d == 8:
                assert len(L) >= 2
            elif not k and L.count(2) < 2:
                assert L == [2, 3, 3, 3] and E == [5]
            records.append([d, L, E])
        profiles[s] = records
    return {
        "contraction": eto(),
        "projected": z,
        "profiles": profiles,
        "orientations": 2,
        "killed": obstructions(),
    }
