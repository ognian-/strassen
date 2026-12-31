"""LX. The same six sign sites with new frame or directed braid links."""

from functools import reduce
from itertools import combinations, product
from operator import matmul

import numpy as np

from ..fiftynine._edge import PILOT, I, adj, determinant, times, tr
from ..fiftynine.closures import expand, matrix
from ..lvi_pilot.transport import E, act, automorphism, mul
from .walkcells import save

G = (-3, -7, -4, -5, -6, -2, 1)
H = (-6, -2, 4, 7, 1, 5, 3)
ID = np.eye(8, dtype=np.int64)
J = [np.array([mul(E[k], v) for v in E], dtype=np.int64).T for k in range(8)]


def frame(g):
    assert automorphism(g)
    return np.array([act(g, v) for v in E], dtype=np.int64).T


def prod(letters):
    return reduce(matmul, letters, ID)


def pack(s):
    return sum(int(x < 0) << i for i, x in enumerate(s))


def chain(s, links, operators):
    return prod(
        [links[i].T @ (ID - x * operators[i]) for i, x in reversed(list(enumerate(s)))]
    )


def cuts():
    return [[t[i:] + t[:i] for i in range(6)] for t in (PILOT, PILOT[::-1])]


def char(P):
    traces = []
    T = ID
    ans = [1]
    for k in range(1, 9):
        T = T @ P
        traces.append(int(np.trace(T)))
        v = -sum(a * b for a, b in zip(ans, reversed(traces), strict=True))
        assert not v % k
        ans.append(v // k)
    return ans


def loop():
    g, h = frame(G), frame(H)
    links = [g] * 5 + [h]
    ops = [J[1]] * 6
    witnesses = [idx for k in range(4) for idx in combinations(range(1, 8), k)]
    inter = [prod([J[k] for k in vals]) for vals in witnesses]
    R = chain((1,) * 6, links, ops)
    assert np.array_equal(prod([R] * 7), 8**7 * ID)
    assert char(R) == [1, -8, 0, 0, 0, 0, 0, -(8**7), 8**8]
    results = []
    for mask in range(64):
        x = [(mask >> j) & 1 for j in range(6)]
        s = [1 - 2 * u for u in x]
        # Boolean quadratic on the six signs, before any choice of origin.
        a, b, c, d, e, f = x
        bit = ((a ^ c) & (b ^ c)) ^ ((c ^ e) & (d ^ f)) ^ b ^ e ^ f
        P = chain(s, links, ops)
        sign = 1 - 2 * bit
        assert int(np.trace(P)) == 8 * sign
        index = next(
            i for i, U in enumerate(inter) if np.array_equal(U @ R, sign * P @ U)
        )
        results.append([bit, list(witnesses[index])])
    assert len({tuple(v) for _, v in results}) == 64
    readouts = [[results[pack(t)][0] for t in S] for S in cuts()]
    assert readouts == [[1] * 6, [0] * 6]
    blind = [
        k
        for k in range(64)
        if all(results[n][0] == results[n ^ k][0] for n in range(64))
    ]
    assert len(blind) == 2
    # Count the shifts with constant first difference, including 1.
    radical = [
        k
        for k in range(64)
        if len({results[n][0] ^ results[n ^ k][0] for n in range(64)}) == 1
    ]
    assert len(radical) == 4
    # Fixed oriented link at each end of the edge, including the final one.
    frames = [ID, g, h, g.T, h.T, h @ g]
    moved = [U @ ops[i] @ U.T for i, U in enumerate(frames)]
    gauges = [U @ links[i] @ frames[(i + 1) % 6].T for i, U in enumerate(frames)]
    fault = [*gauges]
    fault[0] = frames[0] @ links[0]
    wrong = []
    for S in cuts():
        vals = []
        for t in S:
            actual = chain(t, links, ops)
            assert np.array_equal(chain(t, gauges, moved), actual)
            vals.append(sum(char(chain(t, fault, moved))))
        wrong.append(vals)
    assert wrong != [[18874377] * 6, [14680057] * 6]
    return {
        "bits_and_conjugators": results,
        "det": [18874377, 14680057],
        "kernel": blind,
        "radical": radical,
        "missing_destination": wrong,
    }


def marks(C):
    def lift(t):
        return matrix(expand("".join("+" if x > 0 else "-" for x in t), *C))

    P = [[lift(t) for t in S] for S in cuts()]
    assert all(
        tr(m) == 30
        and determinant(m) == 1
        and all((x - y) % 2 == 0 for x, y in zip(m, I, strict=True))
        for S in P
        for m in S
    )
    N = tuple((a - b) % 7 for a, b in zip(P[0][0], I, strict=True))
    assert not any(v % 7 for v in times(N, N))

    def slot(M):
        return next(
            t
            for t in range(1, 7)
            if all(not (x - u - t * y) % 7 for x, u, y in zip(M, I, N, strict=True))
        )

    def label(M, T):
        mat = times(M, T)
        D = 2 - tr(mat)
        full = all(not (x - u) % 7 for x, u in zip(mat, I, strict=True))
        return 7 if D % 7 else 343 if full else 49

    coeffs = [[slot(m) for m in S] for S in P]
    assert [set(row) for row in coeffs] == [{1, 2, 4}, {3, 5, 6}]
    openings = sorted(["aB", "ba", "Ab"])
    three = [[[label(m, matrix(w)) for w in openings] for m in S] for S in P]
    assert all(v == [7, 7, 7] for v in three[0]) and all(
        sorted(v) == [7, 7, 49] for v in three[1]
    )
    move = next(
        w for w in openings if all(label(m, matrix(w)) == 49 for m in P[1][1::2])
    )
    twins = [
        [i, j] for i, M in enumerate(P[0]) for j, T in enumerate(P[1]) if M == adj(T)
    ]

    def test(w):
        T = matrix(w)
        if not tr(T) % 2:
            return None
        values = [[abs(2 - tr(times(m, T))) for m in S] for S in P]
        doubled = [
            set(row) | {abs(2 - tr(times(m, adj(T)))) for m in S}
            for row, S in zip(values, P, strict=True)
        ]

        def threshold(U, V):
            if set(U) & set(V):
                return None
            return next(
                k
                for k in range(1, 25)
                if not {x % 2**k for x in U} & {x % 2**k for x in V}
            )

        return [w, threshold(*values), threshold(*doubled), values]

    short = [q for t in product("abAB", repeat=2) if (q := test("".join(t)))]
    assert len(short) == 8 and sum(bool(row[1]) for row in short) == 6
    assert not any(row[2] for row in short)
    robust = []
    if not twins:
        robust = [
            q for t in product("abAB", repeat=4) if (q := test("".join(t))) and q[2]
        ]
        assert len(robust) == 18
    return {
        "blocks": list(C),
        "matrices": P,
        "line": N,
        "coordinates": coeffs,
        "count_suffixes": openings,
        "one_move": move,
        "inverse_cuts": twins,
        "two_crossings": short,
        "immune": sorted(robust, key=lambda row: (row[2], row[0])),
    }


def brackets():
    # A positive but unknown scale cancels in the normalized projection.
    # Work with integer multiples of each instrument.
    rows = []
    for T in (ID, frame(G), frame(H)):
        for t in (3, 4):
            u, v, w = (T[:, k] for k in (1, 2, t))

            def left(x):
                return sum(int(a) * M for a, M in zip(x, J, strict=True))

            uv = left(u) @ v
            direct = left(uv) @ w
            other = left(u) @ (left(v) @ w)
            response = []
            for a, b in ((4, 1), (9, 2), (385, 88)):

                def pulse(x, y, a=a, b=b):
                    raw = 3 * (a * y + b * (left(x) @ y))
                    perp = raw - (raw @ y) * y
                    assert np.array_equal(perp, 3 * b * left(x) @ y)
                    return perp // (3 * b)

                Q = pulse(u, pulse(v, w))
                assert np.array_equal(Q, other)
                tail = Q.copy()
                tail[0] = 0
                assert np.array_equal(direct - other, -2 * tail)
                assert np.array_equal(direct - other, (0 if t == 3 else 2) * T[:, 7])
                response.append((direct - other).tolist())
            rows.append(response)
    return rows


def run():
    return {
        "cycles": loop(),
        "brackets": brackets(),
        "braids": [marks(C) for C in (("ab", "baBa"), ("ab", "aaaabb"))],
    }


if __name__ == "__main__":
    save(run())
