"""Integral cycles of the six-line degeneration and the two markings.

Every reported basis is a kernel with the displayed free coordinates, or its
image under a recorded inclusion. Smith forms are taken over the integers.
"""

from itertools import combinations, permutations
from math import prod

from sympy import ZZ, Matrix, diag, eye, ones, zeros
from sympy.matrices.normalforms import smith_normal_form

from . import segre as s

V = s.V
E = s.EDGES


def smith(A):
    return [abs(int(x)) for x in smith_normal_form(A, domain=ZZ).diagonal() if x]


def basis(A):
    R, piv = A.rref()
    free = [j for j in range(A.cols) if j not in piv]
    K = eye(A.cols)[:, free]
    for i, j in enumerate(piv):
        K[j, :] = -R[i, free]
    assert A * K == zeros(A.rows, len(free))
    assert K[free, :] == eye(len(free))
    assert all(x.is_Integer for x in K)
    return K, free


def incidence(n, edges, signed):
    return Matrix(
        [
            [int(i == u) + (-1 if signed else 1) * int(i == v) for (u, v) in edges]
            for i in range(n)
        ]
    )


UNSIGNED = incidence(6, E, False)


def deleted(i):
    idx = [j for j, e in enumerate(E) if i not in e]
    K, _ = basis(UNSIGNED[:, idx])
    return eye(15)[:, idx] * K


def forget(i):
    return Matrix(
        [[int(set(t) == {i, *e} and i not in e) for t in s.TRIPLES] for e in E]
    )


def star(i):
    return Matrix([[int(set(e) == {i, j}) for e in E] for j in V if j != i])


def complete(edges, n):
    boundary = incidence(n, edges, True)
    h, r = basis(boundary)
    gram = h.T * h
    assert [x for x in smith(gram) if x > 1] == [
        x for x in smith((boundary * boundary.T)[:-1, :-1]) if x > 1
    ]
    return h, r, smith(gram)


def graph():
    k, _, base = complete(E, 6)
    crown = list(permutations(V, 2))
    h, free, total = complete([(i, j + 6) for i, j in crown], 12)
    tau = Matrix([[-int((a, b) == (j, i)) for a, b in crown] for i, j in crown])
    L, f = basis(UNSIGNED)
    plus = Matrix.vstack(
        *[(1 if i < j else -1) * k[E.index(tuple(sorted((i, j)))), :] for i, j in crown]
    )
    minus = Matrix.vstack(*[L[E.index(tuple(sorted(e))), :] for e in crown])
    assert tau * plus == plus and tau * minus == -minus
    placement = plus.row_join(minus)
    assert h * placement[free, :] == placement
    assert smith(placement[free, :]) == [1] * 10 + [2] * 9
    assert placement.T * placement == diag(2 * k.T * k, 2 * L.T * L)
    idx = [crown.index(E[j]) for j in f]
    image = (eye(30) - tau) * h
    assert minus * image[idx, :] == image and smith(image[idx, :]) == [1] * 9
    assert prod(total) == 6635520
    assert smith(L.T * L) == [1] * 4 + [2] + [4] * 3 + [20]

    bridge = [(i, j) for i in (0, 1) for j in range(2, 8)]
    b, _, end = complete(bridge, 8)
    flip = Matrix([[int(a == 1 - i and j == v) for a, v in bridge] for i, j in bridge])
    assert flip * b == -b
    return {
        "zero": {
            "plane": base,
            "ordered": total,
            "splitting": smith(placement[free, :]),
            "prym": smith(L.T * L),
            "anti": smith(minus.T * minus),
        },
        "infinity_after_12": {
            "ordered": end,
            "prym": smith(2 * b.T * b),
            "image_index": 2**b.cols,
        },
    }


def inner_data():
    H = Matrix(s.H)
    L, f = basis(UNSIGNED)
    D = Matrix([[int(e in s.M[s.OUT.index(a)]) for a in E] for e in E])
    assert UNSIGNED * D.T * L == UNSIGNED * D * L == zeros(6, 9)
    assert D.T * D * L == D * D.T * L == 4 * L
    assert smith((D.T * L)[f, :]) == [1] * 4 + [2] + [4] * 4
    K = [deleted(i) for i in V]
    P = [star(i) for i in V]
    Z = Matrix(s.Z)
    assert P[1] * K[1] == zeros(5)
    assert smith(Z) == [1] * 5

    def merge(sites):
        return smith(Matrix.hstack(*(K[i] for i in sites))[f, :])

    for n, r in ((1, 5), (2, 8), (3, 9)):
        for S in combinations(V, n):
            assert merge(S) == [1] * r

    def star_lift(i):
        # Three times the orthogonal lift of the standard A4 basis.
        remaining = [v for v in V if v != i]
        Z5 = eye(5)[:, :4]
        Z5[4, :] = -ones(1, 4)
        A = Matrix.vstack(
            *[
                3 * Z5[remaining.index(a if b == i else b), :]
                if i in (a, b)
                else -Z5[remaining.index(a), :] - Z5[remaining.index(b), :]
                for a, b in E
            ]
        )
        assert P[i] * A == 3 * Z5 and A.T * A == 12 * Z5.T * Z5
        assert A.T * K[i] == zeros(4, 5) and UNSIGNED * A == zeros(6, 4)
        return A

    Xall = []
    for i in V:
        F = forget(i)
        X = F * H
        Xall.append(X)
        assert 2 * (F * Z).T * (F * Z) == Z.T * Z and UNSIGNED * F * Z == zeros(6, 15)
        assert smith(F * Z) == [1] * 5 and P[i] * F * Z == zeros(5, 15)
        assert X.T * X == 12 * eye(6) - 2 * ones(6, 6) and smith(X) == [1] + [2] * 4
        assert smith((D.T * K[i])[f, :]) == [1] * 4 + [2]
        assert smith(K[i].row_join(star_lift(i))[f, :]) == [1] * 5 + [3] * 4
        for j in V:
            T = D.T * K[i]
            assert smith(P[j] * T) == [1] * 3 + [5]
            assert smith(T.row_join(K[j])[f, :]) == [1] * 8 + [5]
            target = D.T * X[:, j]
            assert P[j] * target == zeros(5, 1) and smith(target) == [2]
            # Squared principal cosines of the two five-planes.
            J = K[j]
            B = (T.T * T).inv() * T.T * J * (J.T * J).inv() * J.T * T
            assert 9 * B.trace() == 25
            assert (B - eye(5)) * (9 * B - 4 * eye(5)) == zeros(5)
    X = Matrix.hstack(*Xall)
    assert X * X.T * L == 40 * L
    assert smith(X[f, :]) == [1] * 5 + [2] * 4
    assert (D.T * X / 2).applyfunc(lambda n: int(n.is_Integer)) == ones(15, 36)
    G = X.T * X
    for i, j in combinations(range(36), 2):
        a, b = divmod(i, 6)
        c, d = divmod(j, 6)
        if a == c or b == d:
            assert G[i, j] == -2
        else:
            assert G[i, j] == (
                -6 if (a, c) in s.M[s.OUT.index(tuple(sorted((b, d))))] else 2
            )
    C = X.T * L / 2
    assert all(v.is_Integer for v in C)
    assert X * C == 20 * L
    assert smith(C) == [1] * 5 + [2] * 3 + [10]
    assert smith(G) == [2] + [4] * 7 + [20]

    def layer(test):
        return G.applyfunc(lambda x: int(x == test))

    A, B, R = [layer(h) for h in (-6, 2, -2)]
    assert A * A == 5 * eye(36) + B
    assert A * B == 4 * A + 2 * B + 4 * R and A * R == 2 * B + R
    assert A * G == -3 * G
    assert A * ones(36, 1) == 5 * ones(36, 1)
    return {
        "decoder": smith(C),
        "frame_gram": smith(G),
        "sylvester": [[5, 4, 2], [1, 1, 4]],
        "outer_map": smith((D.T * L)[f, :]),
        "marked_T": smith((D.T * K[0])[f, :]),
        "ordinary_star": smith(P[0] * L),
        "two_marked": smith((K[0].row_join(D.T * K[0]))[f, :]),
        "same_labels": [merge(tuple(range(i + 1))) for i in range(3)],
        "orthogonal_sum": smith(K[0].row_join(star_lift(0))[f, :]),
        "common_lines": smith(X[f, :]),
        "frame_constant": 40,
        "pair_counts": {
            str(x): sum(G[i, j] == x for i, j in combinations(range(36), 2))
            for x in (-6, -2, 2)
        },
        "angle_tests": 36,
    }


def tame():
    from collections import Counter

    # Finite generator on non-graph H^1 in powers of a primitive 12th root.
    M = Counter({4: 4, 8: 4})
    tails = Counter({3: 6, 9: 6})
    anti = Counter({2: 4, 10: 4})
    plus = M + tails

    def fixed(rep, d):
        return sum(m for j, m in rep.items() if not (j * d) % 12)

    out = []
    for d in (1, 2, 3, 4, 6, 12):
        invariant = fixed(plus, d)
        sign = fixed(anti, d) + 5 * (d % 2 == 0)
        assert invariant == 8 * (d % 3 == 0) + 12 * (d % 4 == 0)
        assert sign == 8 * (d % 6 == 0) + 5 * (d % 2 == 0)
        out.append(
            {
                "d": d,
                "degree": [invariant, sign],
                "conductor": [20 - invariant, 18 - sign],
            }
        )
    return out


def run():
    return {"graph": graph(), "mixed": inner_data(), "tame": tame()}
