"""Common column equations. Linear necessary tests in lifted coordinates."""

from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

I = np.eye(18, dtype=np.int64)
Z = I[0] * 0


@cache
def types(sig):
    sizes = {"123": (1, 2, 3), "222": (2, 2, 2), "24": (2, 4)}[sig]
    blocks = np.repeat(range(len(sizes)), sizes)
    moves = [
        p
        for p in permutations(range(6))
        if all(
            (blocks[p[i]] == blocks[p[j]]) == (blocks[i] == blocks[j])
            for i, j in combinations(range(6), 2)
        )
    ]

    @cache
    def apply(t, p):
        return sum(((t >> k) & 1) << i for i, k in enumerate(p))

    M = [sum(1 << j for j in c) for c in combinations(range(6), 4)]
    T = [
        (63,),
        *((x,) for x in M),
        *(tuple(sorted((x, y, x ^ y))) for x, y in combinations(M, 2) if x ^ y in M),
    ]
    return sorted(
        {min(tuple(sorted(apply(t, p) for t in s)) for p in moves) for s in T}
    )


def signs(rel):
    A = [
        tuple((-1) ** (x >> j & 1) for j in range(6))
        for x in range(0, 64, 2)
        if all((x & t).bit_count() % 2 == 0 for t in rel)
    ]
    assert len(A) in (8, 16)
    return A * (16 // len(A))


def cross(x, y):
    return [x[i - 2] * y[i - 1] - x[i - 1] * y[i - 2] for i in range(3)]


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def row(v):
    pts = np.flatnonzero(v)
    return " ".join([str(len(pts)), *(f"{i} {v[i]}" for i in pts)])


def sys(V):
    return f"{len(V)} " + " ".join(map(row, V))


def nonzero(conditions):
    return f"{len(conditions)} " + " ".join(map(sys, conditions))


@cache
def pairtest(sig, x, y):
    if sig == "123":
        # X_ij = p_i lambda_j, Y_ij = p_i (t cross lambda)_j, p=(1,a,b).
        X = I[:9].reshape((3, 3, 18))
        H = I[9:].reshape((3, 3, 18))
        w, v = (-1, *x[1:3]), (-1, *y[1:3])
        u, j = x[3:], y[3:]

        def part(t, h):
            return [a - b for a, b in zip(cross(h, dot(t, X)), dot(t, H))]

        eq = [a - b for a, b in zip(part(w, j), part(v, u))]
        eq += [dot(cross(u, j), X[0]) - dot(np.subtract(u, j), H[0])]
        # Equal signed values force that component to be at the target.
        if w == v:
            eq.extend(dot(w, X))
        if u == j:
            for i in range(3):
                eq.extend([a - b for a, b in zip(cross(u, X[i]), H[i])])
        # Distinct readings, since in this branch there is no central slot.
        bad = [[*dot(np.subtract(w, v), X), *cross(np.subtract(u, j), X[0])]]
        return eq, bad
    assert sig == "24"
    # First four coordinates lambda, next 12 for a,b times t wedge lambda.
    lam = I[:4]
    T = np.zeros((2, 4, 4, 18), dtype=np.int64)
    for k, (i, j) in enumerate(combinations(range(4), 2)):
        for f in (0, 1):
            T[f, i, j] = I[4 + 6 * f + k]
            T[f, j, i] = -T[f, i, j]
    u, v = x[2:], y[2:]
    B = dot(x[:2], T)
    C = dot(y[:2], T)
    eq = []
    bad = []
    for r in combinations(range(4), 3):
        value = Z
        for h in range(3):
            i, j, k = r[h], r[h - 2], r[h - 1]
            value = (
                value
                + (u[i] * v[j] - u[j] * v[i]) * lam[k]
                + v[i] * B[j, k]
                - u[i] * C[j, k]
            )
        eq.append(value)
        if u == v or u == tuple(-j for j in v):
            for D in T:
                eq.append(sum(u[r[h]] * D[r[h - 2], r[h - 1]] for h in range(3)))
    if u == v or u == tuple(-j for j in v):
        bad.append(
            [u[i] * lam[j] - u[j] * lam[i] for i, j in combinations(range(4), 2)]
        )
    return eq, bad


def prepare(sig, rel, cap=10000):
    A = signs(rel)
    ids = [A.index(x) for x in A]
    nz = {"123": 9, "24": 4}[sig]
    base = []
    tests = []
    if sig == "123":
        tests.append(I[9:12])
    if sig == "24":
        for v in (4, 10):
            for s in combinations(range(4), 3):
                tests.append(
                    [
                        I[v + k]
                        for k, (i, j) in enumerate(combinations(range(4), 2))
                        if i in s and j in s
                    ]
                )
    out = [f"{len(A)} 8 {nz} {cap}", " ".join(map(str, ids)), sys(base), nonzero(tests)]
    for x, y in combinations(A, 2):
        if x == y:
            out.append("0")
            continue
        eq, cond = pairtest(sig, x, y)
        out.extend(["1", sys(eq), nonzero(cond)])
    return "\n".join(out) + "\n"


def invoke(work):
    with TemporaryDirectory() as d:
        exe = Path(d) / "moments"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-fsanitize=signed-integer-overflow",
                "-fno-sanitize-recover=all",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        yield from check_output([exe], input=work, text=True).splitlines()


def triple_center(x, y):
    # normalize at zero. variables lambda, a*lambda, b*lambda.
    D = I[:9].reshape((3, 3, 18))

    def components(x):
        return tuple((1 - i) // 2 for i in x)

    a = components(x)
    b = components(y)
    t, u = a[3:], b[3:]
    p, q = a[1:3], b[1:3]
    if bool(any(p)) != bool(any(q)) or bool(any(t)) != bool(any(u)):
        return None
    if (p == q and any(p)) or (t == u and any(t)):
        return None
    if t and any(t) and any(not (r or s) for r, s in zip(t, u)):
        return None
    eq = [dot(cross(t, u), D[0])]
    eq.extend(np.subtract(cross(t, dot(q, D[1:])), cross(u, dot(p, D[1:]))))
    return eq, [[*dot(np.subtract(p, q), D[1:]), *cross(np.subtract(t, u), D[0])]]


def quadval(x):
    return I[:4] if x[1] == 1 else I[4:8]


def wedge(a, b):
    return [a[i] * b[j] - a[j] * b[i] for i, j in combinations(range(len(a)), 2)]


def fourcenter(x, y):
    u, v = x[2:], y[2:]
    B, C = quadval(x), quadval(y)
    K = I[:4]
    # u wedge v wedge lambda + (p v-q u) wedge 1 wedge lambda
    eq = []
    for r in combinations(range(4), 3):
        value = Z
        for h in range(3):
            i, j, k = r[h], r[h - 2], r[h - 1]
            value = (
                value
                + (u[i] * v[j] - u[j] * v[i]) * K[k]
                + (v[i] - v[j]) * B[k]
                - (u[i] - u[j]) * C[k]
            )
        eq.append(value)
    bad = [np.subtract(wedge(v, B), wedge(u, C))]
    return eq, bad


def case(sig, rel, cuts=(), reserve=5):
    A = signs(rel)
    x0 = A[0]
    eq = []
    forbid = []
    active = []
    if sig == "123":
        nz = 9
        eq.extend(I[:3] - I[3:6] - I[6:9])
        forbid.append(cross((1, 1, 1), I[:3]))
        active = [x0]
    else:
        nz = 4
        for i, j, k in combinations(range(4), 3):
            forbid.append([I[i] - I[j], I[j] - I[k]])
        for direction in (-1, 1):
            forbid.append(I[:4] + direction * I[4:8])
        for x in dict.fromkeys(A):
            cond = np.subtract(wedge(x[2:], I[:4]), wedge((1,) * 4, quadval(x)))
            if x == x0 or x in cuts:
                eq.extend(cond)
                active.append(x)
            else:
                forbid.append(cond)
    # Omit singleton columns when required. For now impose only the number of pairs.
    S = [x for x in A if x not in active]
    ids = [S.index(x) for x in S]
    needed = reserve
    out = [
        f"{len(S)} {needed} {nz} 20000",
        " ".join(map(str, ids)),
        sys(eq),
        nonzero(forbid),
    ]
    for x, y in combinations(S, 2):
        test = (triple_center if sig == "123" else fourcenter)(x, y)
        if test is None or x == y:
            out.append("0")
            continue
        eq2, cond = test
        out.extend(["1", sys(eq2), nonzero(cond)])
    return "\n".join(out) + "\n"


def system(sig, rel, L):
    import sympy as sp

    S = signs(rel)
    data = [pairtest(sig, S[p // 16], S[p % 16]) for p in L]
    N = 18 if sig == "123" else 16
    M = sp.Matrix([u[:N].tolist() for rows, _ in data for u in rows])
    K = M.nullspace()
    ns = sp.symbols("z:" + str(len(K)))
    T = sp.Matrix.hstack(*K) * sp.Matrix(ns)
    E = [T[0] - 1]
    V = []
    if sig == "123":
        Z = sp.Matrix(3, 3, T[:9]).row_join(sp.Matrix(3, 3, T[9:]))
        for i, j in product((1, 2), range(1, 6)):
            E.append(Z[i, j] - Z[i, 0] * Z[0, j])
        E += [dot(T[:3], T[9:12])]
        V = T[:9]
    else:
        X, Y = T[4:10], T[10:16]
        E += [(X[i] * Y[j] - X[j] * Y[i]) for i, j in combinations(range(6), 2)]
        for V1 in (X, Y):
            v = dict(zip(combinations(range(4), 2), V1))
            E += [
                T[i] * v[j, k] - T[j] * v[i, k] + T[k] * v[i, j]
                for i, j, k in combinations(range(4), 3)
            ]
        V = T[:4]
    G = sp.groebner(E, *ns, domain=sp.QQ)
    H = [p.as_expr() for p in G.polys]
    if 1 in H:
        return ["empty", len(K)]
    if any(G.reduce(q)[1] == 0 for q in V):
        return ["coord", len(K)]
    Z = [G.reduce(q)[1] for q in T]
    assert sig == "24" and not any(Z[4:])
    return ["zeroTarget", len(K)]


def outputs(inputs):
    rows = []
    for s in invoke("".join(inputs)):
        if s.startswith("="):
            _, visits, passed, *hist = s.split()
            assert len(rows) == int(passed)
            yield [int(visits), int(passed), hist], rows
            rows = []
        else:
            _, mask, dim, *codes = s.split()
            rows.append([int(mask), int(dim), list(map(int, codes))])
    assert not rows


def run(times, inputs):
    requests = [(sig, r) for sig in ("123", "24") for r in types(sig)]
    info = []
    for (sig, r), (log, cases) in zip(
        requests, outputs(prepare(*q) for q in requests), strict=True
    ):
        nonlinear = []
        for mask, dim, L in cases:
            assert not mask
            reason, n = system(sig, r, L)
            assert n + dim == (18 if sig == "123" else 16)
            nonlinear.append([L, reason, n])
        info.append([sig, r, log, nonlinear])
    alt = []
    for r, (log, cases) in zip(
        types("123"), outputs(case("123", r) for r in types("123")), strict=True
    ):
        assert not cases
        alt.append([r, log])
    return {"unseen": info, "centered": alt}
