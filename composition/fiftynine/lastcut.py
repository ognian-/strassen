"""A cheaper way to deliver the four spares, and exact conditional lists."""

from collections import Counter
from itertools import combinations, product

from ..fiftyeight._observations_six import pieces
from ..fiftyseven.observations_paths import six_design
from ..fiftysix.firstballs import audit, ball, send
from ..fortyseven.common import past


def change(x, read):
    F = six_design()
    b = read(x not in F[0][0] | F[0][2])
    H, old, C, extra, cs, T = F[b]
    if read(x in H, True):
        i = next(i for i, c in enumerate(old) if x in ball(6, c))
        return old[send(i, lambda v: read(v, True), 2)], 1
    if not read(x in C | T):
        assert x in extra
        i = next(i for i, c in enumerate(cs) if x in ball(6, c))
        return cs[send(i, read, 2)], 1
    if read(x in C, True):
        return sorted(C)[send(sorted(C).index(x), lambda v: read(v, True), 2)], 0
    return sorted(T)[send(sorted(T).index(x), read, 3)], 0


def hall():
    F = six_design()
    old = F[0][1] + F[1][1]
    spares = F[0][2] | F[1][2]
    B = tuple(ball(6, j) for j in range(64))
    counter = Counter()
    failures = {}
    exact = []

    def completions(G):
        H = set.union(*(B[c] for c in G))
        return {x: sorted(c for c in B[x] if not B[c] & H) for x in spares}

    def options(T, edges):
        # Original holes form a distance-three code.
        M = tuple(product(*(edges[x] for x in T)))
        assert all(len(set(R)) == 4 for R in M)
        return M, tuple(R for R in M if len(set.union(*(B[x] for x in R))) == 28)

    for g in combinations(old[1:], 3):
        A = (old[0], *g)
        Z = tuple(c for c in old if c not in A)
        E, J = completions(A), completions(Z)
        for X in combinations(sorted(spares), 4):
            Y = sorted(spares - set(X))
            M, P = options(X, E)
            N, Q = options(Y, J)
            i, j = len(M) * len(N), len(P) * len(Q)
            counter[i, j] += 1
            if j:
                exact.append([A, Z, X, Y, P, Q])
            elif i:
                failures.setdefault(i, [A, Z, X, Y, M, N])
    return {
        "spectrum": [[i, j, k] for (i, j), k in sorted(counter.items())],
        "first": list(failures.values()),
        "exact": exact,
    }


def residual(C, S):
    live = C | S
    assert len(live) == 11 and len(C) == 3 and len(S) == 8
    for v in range(64):
        H = ball(6, v)
        if C <= H and len(H & S) >= 3:
            return 48, v, sorted(H & S)[:3]
    for v in range(64):
        for j in range(6):
            if live <= ball(6, v) | ball(6, v ^ (1 << j)):
                return 51, v, j
    best = (54, None, None)
    for v in range(64):
        W = live - ball(6, v)
        if len(W) > 6:
            continue
        if any(W <= ball(6, j) for j in range(64)):
            return 52, v, sorted(W)
        if len(W) == 4:
            for a, b, c, d in (
                (i, j, *sorted(W - {i, j})) for i, j in combinations(sorted(W), 2)
            ):
                if (a ^ b).bit_count() == 1 and (
                    (c ^ d).bit_count() == 1 or {c, d} <= S
                ):
                    if (
                        (a ^ b) == (c ^ d)
                        and (a ^ c).bit_count() <= 2
                        and (a ^ d).bit_count() <= 2
                    ):
                        return 52, v, sorted(W)
                    best = (53, v, [a, b, c, d])
    return best


def run(times, inputs):
    prev = past(58, "observations")["paths"]
    assert prev["defects"] == [[[18, 12, 17, 102], 66]]
    tariff = ((1, 4, 2), (3, 1, 2), (4, 2, 0), (2, 5, 0))
    done, miss = pieces(False, (tariff,))
    assert not miss and max(n for n, v in done) < 64
    samples = []
    V = sorted(ball(6, 0) | ball(6, 1))[:-1]
    options = [
        ({0, 1, 2}, set(V) - {0, 1, 2}),
        ({2, 5, 8}, set(V) - {2, 5, 8}),
        ({0, 1, 62}, (ball(6, 0) | {30, 31, 62, 63}) - {0, 1, 62}),
        ({0, 1, 62}, (ball(6, 0) | {14, 15, 62, 63}) - {0, 1, 62}),
        ({0, 1, 63}, set(range(2, 10))),
    ]
    for C, S in options:
        samples.append([sorted(C), sorted(S), residual(C, S)])
    return {
        "audit": audit(6, change),
        "pieces": done,
        "matching": hall(),
        "samples": samples,
    }
