"""Integral order-three averages on the three K3 models.

Basis vectors are columns. Glue first at two, then at three, using
equivariant anti-isometries of discriminant forms. Calculations use only
integer/rational arithmetic. The construction certifies lattice data,
without prescribing a geometric graph on all of H^2.
"""

from collections import Counter
from itertools import product
from math import comb

from sympy import ZZ, Matrix, diag, eye, zeros
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form


def integer(M):
    assert all(v.is_Integer for v in M)
    return M


def order(G, t):
    e = eye(G.rows)
    assert t**3 == e and t.T * G * t == G
    assert G == G.T and all(x % 2 == 0 for x in G.diagonal())


def extend(G, t, words, p):
    d = G.rows
    H = hermite_normal_form(Matrix.hstack(p * eye(d), *words)) / p
    inv = integer(H.inv())
    assert all(integer(inv * w / p) is not None for w in words)
    g = integer(H.T * G * H)
    s = integer(inv * t * H)
    order(g, s)
    return g, s, int(abs(inv.det()))


def y():
    U = Matrix([[0, 1], [1, 0]])
    D = -2 * eye(4)
    for i in [1, 2, 3]:
        D[0, i] = D[i, 0] = 1
    C = eye(4)[:, [0, 2, 3, 1]]
    R = -2 * eye(6)
    for i, j in [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5)]:
        R[i, j] = R[j, i] = 1
    A = R[:2, :2]
    G = diag(U, D, D, A, R)
    t = diag(eye(2), C, C, eye(8))
    order(G, t)
    assert G.det() == -144
    return G, t


def kummer():
    G = diag(Matrix([[0, 6], [6, 0]]), -2 * eye(16))
    h = eye(18)
    e = [h[:, i + 2] for i in range(16)]
    perm = [0, 1] + [2 + (i // 4) * 4 + [0, 2, 3, 1][i % 4] for i in range(16)]
    t = h[:, perm]
    order(G, t)
    words = [sum(e, zeros(18, 1))]
    words.extend(
        sum((e[i] for i in range(16) if i >> j & 1), zeros(18, 1)) for j in range(4)
    )
    words.extend(
        h[:, j] - sum((e[i] for i in inds), zeros(18, 1))
        for j, inds in enumerate(([0, 4, 8, 12], [0, 1, 2, 3]))
    )
    g, s, index = extend(G, t, words, 2)
    assert index == 128 and g.det() == -144
    return g, s


def tensor():
    J = Matrix([[0, 1], [-1, 0]])
    from sympy import kronecker_product

    V = -kronecker_product(J, J)
    t = kronecker_product(eye(2), Matrix([[1, -3], [1, -2]]))
    H = diag(3, 3, 3, 1)
    G = integer(2 * H.T * V * H / 3)
    s = integer(H.inv() * t * H)
    assert G.det() == 144 and (eye(4) + s + s * s).is_zero_matrix
    order(G, s)
    return G, s


def kernel(A, p):
    a = [[int(x) % p for x in row] for row in A.tolist()]
    piv = []
    for j in range(A.cols):
        k = len(piv)
        h = next((i for i in range(k, A.rows) if a[i][j]), None)
        if h is None:
            continue
        a[k], a[h] = a[h], a[k]
        inv = pow(a[k][j], -1, p)
        a[k] = [x * inv % p for x in a[k]]
        for i in range(A.rows):
            if i == k or not a[i][j]:
                continue
            u = a[i][j]
            a[i] = [(x - u * y) % p for x, y in zip(a[i], a[k], strict=True)]
        piv.append(j)
    free = [j for j in range(A.cols) if j not in piv]
    K = zeros(A.cols, len(free))
    for j, f in enumerate(free):
        K[f, j] = 1
        for i, pivot in enumerate(piv):
            K[pivot, j] = -a[i][f] % p
    assert (A * K % p).is_zero_matrix
    return K, free


def disc(G, t, p):
    K, f = kernel(G, p)
    assert len(f) == (4 if p == 2 else 2)
    t0 = t[f, :] * K % p
    assert (t * K - K * t0) % p == zeros(*K.shape)
    h = integer(K.T * G * K / p)
    assert h.det() % p
    return K, h, t0


def glue(G, t, R, w, p):
    K, H, T = disc(G, t, p)
    L, B, W = disc(R, w, p)
    n = H.rows
    target = [v for v in product(range(p), repeat=n) if any(v)]

    def dot(u, v):
        return sum(u[i] * int(B[i, j]) * v[j] for i in range(n) for j in range(n))

    gram = {(u, v): dot(u, v) for u in target for v in target}

    def images(S):
        k = len(S)
        if k == n:
            A = Matrix(S).T
            assert A.det() % p
            if (A * T - W * A) % p == zeros(n):
                yield A
            return
        for v in target:
            if (gram[v, v] + H[k, k]) % (2 * p):
                continue
            if any((gram[v, u] + H[k, j]) % p for j, u in enumerate(S)):
                continue
            yield from images(S + [v])

    valid = list(images([]))
    assert valid
    # N and rank-four summands are both primitive in the resulting lattice.
    A = valid[0]
    return (
        Matrix.vstack(K, L * A),
        len(valid),
        [list(map(int, row)) for row in A.tolist()],
    )


def assemble(N, n):
    V, v = tensor()
    G = diag(N, V)
    t = diag(n, v)
    info = {}
    code = []
    for p in (2, 3):
        F, count, s = glue(N, n, V, v, p)
        info[p] = {"maps": count, "first": s}
        code.extend((6 // p) * F[:, i] for i in range(F.cols))
    B, a, det = extend(G, t, code, 6)
    assert det == 144 and B.det() == -1
    return B, a, info


def summary(G, t):
    R = eye(t.rows) + t + t * t
    assert R * R == 3 * R
    S = smith_normal_form(R, domain=ZZ)
    C = Counter(abs(int(i)) for i in S.diagonal())
    n = t.rows
    a, f = C[1], C[3]
    assert n == 3 * a + f and C[0] == 2 * a
    J = t - eye(n)
    assert n - kernel(J, 3)[0].cols == 2 * a
    assert n - kernel(J * J, 3)[0].cols == a
    return {"rank": a + f, "units": a, "threes": f, "zeros": 2 * a}


def profile(a, f, n, mode):
    d = 3 * a + f
    if mode == "tensor":
        size, single = d**n, f**n
    elif mode == "exterior":
        size = comb(d, n)
        single = sum(comb(a, h) * comb(f, n - 3 * h) for h in range(n // 3 + 1))
    elif mode == "symmetric":
        size = comb(d + n - 1, n)
        single = sum(
            comb(a + h - 1, h) * comb(f + n - 3 * h - 1, n - 3 * h)
            for h in range(n // 3 + 1)
        )
    else:
        raise ValueError(mode)
    assert single <= size and (size - single) % 3 == 0
    return {
        "units": (size - single) // 3,
        "threes": single,
        "zeros": 2 * (size - single) // 3,
    }


def check_permutation(a, f, power, mode):
    from itertools import combinations, combinations_with_replacement

    tau = [3 * i + (x + 1) % 3 for i in range(a) for x in range(3)] + list(
        range(3 * a, 3 * a + f)
    )
    V = range(len(tau))
    seq = {
        "tensor": lambda: product(V, repeat=power),
        "symmetric": lambda: combinations_with_replacement(V, power),
        "exterior": lambda: combinations(V, power),
    }[mode]()
    singles = total = 0
    for I in seq:
        v = tuple(tau[i] for i in I)
        if mode == "exterior" and tuple(sorted(v)) == I:
            assert sum(x > y for i, x in enumerate(v) for y in v[i + 1 :]) % 2 == 0
        singles += (v if mode == "tensor" else tuple(sorted(v))) == I
        total += 1
    h = profile(a, f, power, mode)
    assert singles == h["threes"] and total == sum(h.values())


def compute(k):
    G, t = k()
    N = summary(G, t)
    B, s, glue_info = assemble(G, t)
    H = summary(B, s)
    powers = {}
    for mode in ("tensor", "exterior", "symmetric"):
        a, f = H["units"], H["threes"]
        for n in range(5 if mode != "tensor" else 4):
            check_permutation(a, f, n, mode)
        powers[mode] = {n: profile(a, f, n, mode) for n in (1, 2, 3, 4, 7, 10, 22)}
    return {"geometric_submodule": N, "full": H, "glue": glue_info, "diagonal": powers}


def run():
    Y, K = compute(y), compute(kummer)
    assert [Y["full"]["units"], K["full"]["units"]] == [4, 6]
    assert [Y["geometric_submodule"]["units"], K["geometric_submodule"]["units"]] == [
        2,
        4,
    ]
    return {"Y_or_Ytw": Y, "K": K}
