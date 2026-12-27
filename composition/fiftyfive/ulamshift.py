"""Separate changes of marks, changes of measurements, and wave conditioning."""

from collections import defaultdict
from functools import cache
from math import factorial, prod
from time import perf_counter

import mpmath as mp
import numpy as np
from sympy import ZZ, Matrix, Rational
from sympy.polys.matrices.normalforms import smith_normal_decomp

from ._ulamsites import counts, primes, rings
from .ulamfreq import BANDS, NAMES, read
from .ulamodd import incidence, mask, offsets
from .ulamrank import diagrams, smith

REQUIRES = ("ulamfreq",)

S, D = incidence(3)
B = D.col_join(offsets(3, S))
ALL = tuple(range(len(S)))
MASKS = [mask(t) for t in S]
SHIFTS = ("none", "six", "six_floor", "two", "four", "half")


def changes(k):
    return {
        key: delta
        for key, delta in zip(
            SHIFTS, (0, -6, -6 * (k // 3), -2, -4, -2 * k), strict=True
        )
    }


def sites(k, delta):
    return tuple(i * 4 * k + delta * int(i == 5) for i in range(6))


def support(d):
    return tuple(i for i, t in enumerate(S) if len({d[j] % 3 for j in t}) < 3)


def product(d):
    return Matrix([[prod(d[j] for j in t) for t in S]])


def fixed(A):
    """First physical changes on one unchanged population."""
    line = product(range(6))
    moved = product([0, 1, 2, 3, 4, 6])
    U = Matrix(
        [[int(bool(set(q) & set(t))) for t in S] for q in [(0, 2, 4), (0, 1, 3)]]
    )
    L = Matrix.hstack(*B.nullspace())
    assert abs((U * L).det()) == 1
    assert (line.col_join(moved) * L).det() != 0
    H = Matrix(A)
    assert min(H) > 0
    # Ground integer coordinates in counts, choose the directions adaptively
    # from the two union tests, then price the product menu independently.
    V = L * (U * L).inv()
    assert all(v.is_Integer for v in V)
    products = line.col_join(moved)
    base = products * H
    assert all(min(H + v) >= 0 for v in V.columnspace())
    assert (B * V).is_zero_matrix
    Q = products * V
    assert abs(Q.det()) == 4
    return {
        "population": A,
        "union_decoded_changes": [list(map(int, t)) for t in V.T.tolist()],
        "union_responses": list(map(int, U * H)),
        "probe_products": list(map(int, base)),
        "product_changes": [list(map(int, t)) for t in Q.tolist()],
    }


def table_menu(A, I, union, integral):
    """First available independent measurement at each step. No division for integral."""
    R = Matrix.ones(len(I)) - Matrix.eye(len(I)) if union else Matrix.eye(len(I))

    def dimension(M):
        diagonal = smith(M)
        return diagonal.count(1) if integral else len(diagonal)

    q = len(I) - dimension(A)
    M = A
    chosen = []
    for j in range(len(I)):
        if len(chosen) == q:
            break
        Y = M.col_join(R[j, :])
        if dimension(Y) > len(I) - q + len(chosen):
            M = Y
            chosen.append(I[j])
    assert len(chosen) == q
    diag = smith(M)
    assert len(diag) == len(I) and (not integral or diag[-1] == 1)
    E, U, V = (v.to_Matrix() for v in smith_normal_decomp(M.to_DM().convert_to(ZZ)))
    price = diag[-1]
    L = V * Matrix.diag(*(price / z for z in E.diagonal())) * U[: len(I), :]
    assert L * M == price * Matrix.eye(len(I)) and all(x.is_Integer for x in L)
    return chosen, diag, M, L


@cache
def menus(I):
    details = {}
    for title, M in (("pairs", D), ("with_offsets", B)):
        A = M[:, I]
        item = details[title] = {"smith": smith(A)}
        for family, union in (("product", False), ("union", True)):
            for mode, integral in (("unique", False), ("linear", True)):
                sel, diag, _, _ = table_menu(A, I, union, integral)
                item[f"{family}_{mode}"] = [sel, diag[-1]]
    return details


def populations(a, b, c, p):
    result = {
        name: defaultdict(lambda: np.zeros(len(S), dtype=np.int64)) for name in SHIFTS
    }
    for r, h in rings(a, b, 3):
        k = h // 4
        starts = np.arange(2 * k) + (2 * r - 1) ** 2 + c
        for name, delta in changes(k).items():
            d = sites(k, delta)
            assert all(d[i] + 2 * k <= d[i + 1] for i in range(5))
            assert d[-1] + 2 * k <= 8 * r
            raw = counts(p[starts + np.array(d)[:, None]])[MASKS]
            allowed = support(d)
            assert all(raw[i] == 0 for i in ALL if i not in allowed)
            result[name][(k % 3, allowed)] += raw
    return result


def detail(rows):
    out = {}
    for name, pairs in rows.items():
        total = np.zeros(len(S), dtype=np.int64)
        item = out[name] = []
        for (residue, allowed), v in sorted(pairs.items()):
            item.append([residue, list(allowed), v.tolist()])
            total += v
        assert len(item) == 3
        assert min(total) > 0
        item.append(["pooled", list(ALL), total.tolist()])
    return out


def matching(labels, gamma):
    # Removing a common complex phase from each row leaves a real matrix.
    x = list(map(mp.log, labels))
    return mp.matrix(
        [
            [prod(2 * mp.sin(g * (x[i] - x[j]) / 2) for i, j in M) for M in diagrams(3)]
            for g in gamma
        ]
    )


def condition(labels, freq, dps=74):
    with mp.workdps(dps):
        W = matching(labels, list(map(mp.mpf, freq[:5])))
        s = mp.svd_r(W, compute_uv=False)
        return float(mp.nstr(s[0] / s[4], 10))


def limiting(delta, half=False):
    """Exact nonvanishing via reduction of the site polynomials at a primitive 48th root."""
    p = 97
    z = 25
    assert pow(z, 48, p) == 1 and pow(z, 16, p) != 1 and pow(z, 24, p) != 1
    rows = []
    for j in range(1, 6):
        x = [pow(z, j * (2 * i - int(half and i == 5)), p) for i in range(6)]
        v = [j * (9 * delta * int(i == 5) - 2 * i * i) * x[i] for i in range(6)]

        def pair(M, mark, x=x, v=v):
            return prod(
                (v[a] - v[b] if t == mark else x[a] - x[b])
                for t, (a, b) in enumerate(M)
            )

        raw = [pair(M, -1) for M in diagrams(3)]
        if not half:
            assert raw[1] % p == raw[2] % p
            raw[2] = sum(
                pair(diagrams(3)[2], t) - pair(diagrams(3)[1], t) for t in range(3)
            )
        rows.append([q % p for q in raw])
    det = int(Matrix(rows).det()) % p
    assert det
    return det


def small(delta, half=False):
    """Fixed-frequency moment rows up to order 11, including one deformation."""
    x = [Rational(2 * i - int(half and i == 5), 2) for i in range(6)]
    v = [Rational(9 * delta * int(i == 5) - 2 * i * i, 36) for i in range(6)]

    def term(M, q, derivative=False):
        y = 0
        for a in range(q + 1):
            for b in range(q - a + 1):
                e = (2 * a + 1, 2 * b + 1, 2 * (q - a - b) + 1)
                f = prod(
                    (x[i] - x[j]) ** r / (factorial(r) * 2 ** (r - 1))
                    for (i, j), r in zip(M, e, strict=True)
                )
                if derivative:
                    f *= sum(
                        (v[i] - v[j]) * r / (x[i] - x[j])
                        for (i, j), r in zip(M, e, strict=True)
                    )
                y += f
        return y

    def cell(q, index):
        if not half and index == 2:
            return term(diagrams(3)[2], q, True) - term(diagrams(3)[1], q, True)
        return term(diagrams(3)[index], q)

    A = Matrix([[cell(q, j) for j in range(5)] for q in range(5)])
    minor = A[:4, [0, 1, 3, 4]].det()
    assert minor and A.det()
    return [str(A.det()), str(minor)]


def run(times, inputs):
    result = {}
    data = read(inputs)
    p = primes((2 * BANDS[-1][1] + 1) ** 2 + 1)
    sets = set()
    for a, b in BANDS:
        stamp = perf_counter()
        x = detail(populations(a, b, 1, p))
        assert x == detail(populations(a, b, 2, p))
        result[str(a)] = x
        for rows in x.values():
            for _, allowed, observed in rows:
                sets.add(tuple(allowed))
                sets.add(tuple(i for i, v in enumerate(observed) if v))
        times[f"masks{a}"] = perf_counter() - stamp
    result["fixed_table"] = fixed(result[str(BANDS[0][0])]["none"][-1][2])
    stamp = perf_counter()
    result["menus"] = [{"support": I, **menus(I)} for I in sorted(sets)]
    times["inversion"] = perf_counter() - stamp
    stamp = perf_counter()
    result["conditions"] = {}
    for a, b in BANDS:
        r, h = next(rings(a, b, 3))
        k = h // 4
        group = result["conditions"][str(r)] = {}
        first = (2 * r - 1) ** 2 + 2
        for name, delta in changes(k).items():
            labels = [first + v for v in sites(k, delta)]
            group[name] = {
                key: [
                    condition(labels, data[key]["panels"][family]) for family in NAMES
                ]
                for key in ("fixed", str(a))
            }
    result["limit_certificate"] = {str(d): limiting(d) for d in (0, -2, -4, -6)}
    result["limit_certificate"]["half"] = limiting(0, True)
    result["moment_certificate"] = {str(d): small(d) for d in (0, -2, -4, -6)}
    result["moment_certificate"]["half"] = small(0, True)
    result["panel_order"] = NAMES
    times["conditions"] = perf_counter() - stamp
    return result
