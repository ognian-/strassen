"""One changed source transports a root name, not merely its loop type."""

from collections import Counter
from itertools import combinations
from math import factorial

from ..fiftyfour.fibrecost import intersections
from ..fiftyseven.rightsets import read
from ..fiftysix.oneslot import BITS, OUT, PHASE
from .rightsets_common import emit


def run():
    old = read("rightsets_service", 60)["fold"]
    contexts = read("dispatch", 24)["cells"]
    G, H = old["core"], old["fixed"]
    R = old["roots"]
    assert old["letters"] == BITS and len(G) == 221 and len(contexts) == 25
    assert [p for p, _ in R] == [2] * 14 + [256] * 14
    C = {x: i for i, g in enumerate(G) for x in g if x & 258 == 258}
    assert len(C) == 128
    for i, g in enumerate(G):
        assert all(intersections(g, contexts))
        for x in g:
            for a, b in (PHASE, PHASE[::-1]):
                t = H[i][BITS.index(a)]
                assert (x | a) in G[t] and H[t][BITS.index(b)] == C[x | 258]
    for x, s in C.items():
        assert all(H[s][j] == C[x | b] for j, b in enumerate(BITS))
        paths = []
        for O in (OUT, OUT[::-1]):
            u = C[258]
            used = set()
            for b in O:
                if x & b:
                    used.add((u, b))
                    u = H[u][BITS.index(b)]
            assert u == s
            paths.append(used)
        assert len(paths[0]) < 2 or paths[0].isdisjoint(paths[1])

    # Verify all 26 times 28 possible local assignments. Repetitions stay here
    # or inside the closed core, independent of the order of the other hosts.
    def row(j, v):
        p, q = R[v]
        return tuple(j + 221 if b == p else C[q[0] | 258] for b in PHASE)

    for j in range(26):
        replies = [row(j, v) for v in range(28)]
        assert len(set(replies)) == 28
        for v, (p, q) in enumerate(R):
            assert q[1] == q[0] | p and all(intersections(q, contexts))
            for x in q:
                for a, b in (PHASE, PHASE[::-1]):
                    t = replies[v][PHASE.index(a)]
                    if t == j + 221:
                        assert (x | a) in q
                        u = replies[v][PHASE.index(b)]
                    else:
                        assert (x | a) in G[t]
                        u = H[t][BITS.index(b)]
                    assert u == C[x | 258]

    names = set(range(28))
    states = {}
    for D, table in old["schedules"]:
        A = sorted(names - set(D))
        assert table == [list(row(j, v)) for j, v in enumerate(A)]
        states[frozenset(D)] = A
    assert len(states) == 378

    def change(A, v, u, dual):
        # Drop v, restore u. If a fixed-type slot cannot switch, move a donor
        # of its type and perform the switch there.
        X = A.copy()
        j = X.index(v)
        if not dual and j not in (12, 13) and R[v][0] != R[u][0]:
            h = next(h for h in (12, 13) if R[X[h]][0] == R[v][0])
            X[j] = X[h]
            j = h
        X[j] = u
        if not dual:
            assert max(X[:12]) < 14 <= min(X[14:])
        return X

    def differences(A, X):
        which = [j for j in range(26) if A[j] != X[j]]
        return (
            len(which),
            sum(
                a != b
                for j in which
                for a, b in zip(row(j, A[j]), row(j, X[j]), strict=True)
            ),
        )

    stats = Counter()
    for D, A in states.items():
        for v in A:
            for u in sorted(D):
                E = (D - {u}) | {v}
                for opt, X in (
                    ("sorted", states[E]),
                    ("dual", change(A, v, u, True)),
                    ("two", change(A, v, u, False)),
                ):
                    assert set(X) == names - E
                    n, k = differences(A, X)
                    assert opt == "sorted" or n <= 1 + (opt == "two")
                    stats[opt, n, k] += 1

    # Return walks inducing each possible transposition in a given service.
    triangles = []
    for start in ((0, 1), (0, 14), (14, 15)):
        A = states[frozenset(start)]
        x, y = start
        flips = Counter()
        for i, j in combinations(range(26), 2):
            a, b = A[i], A[j]
            X = change(A, a, y, True)
            X = change(X, b, a, True)
            X = change(X, y, b, True)
            assert X[i] == b and X[j] == a
            assert differences(A, X)[0] == 2
            # A different triangle, now with just one common changed source.
            Y = change(A, a, y, True)
            Y = change(Y, y, x, True)
            Y = change(Y, x, a, True)
            assert Y == A
            flips[R[a][0] != R[b][0]] += 1
        triangles.append([start, flips[False], flips[True]])

    slack = Counter()
    for L in combinations(range(28), 3):
        for D in states:
            slack[len(D - set(L))] += 1
    orbit = factorial(26)
    return {
        "roots": R,
        "mixed": [list(row(12, v)) for v in range(28)],
        "moves": [[*k, n] for k, n in sorted(stats.items())],
        "triangles": triangles,
        "orbit": orbit,
        "bits": [(i - 1).bit_length() for i in (52, 378, orbit, 378 * orbit)],
        "spare": sorted(slack.items()),
    }


if __name__ == "__main__":
    emit(run)
