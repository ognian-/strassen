"""LX. Integral CD tables, image lattices, two-sided flags, and parentheses.

No parameters are inferred. All tests are in the displayed lattices at the
declared primes. Coordinates in the archive are integral basis coordinates
unless explicitly designated as doubled Euclidean coordinates.
"""

import argparse
import itertools as it
import json
from collections import Counter
from pathlib import Path

import numpy as np
from sympy import Matrix

PRIMES = (2, 3, 5, 7, 11, 13)
ORDERS = {
    "gauss": 2,
    "lipschitz": 4,
    "graves": 8,
    "hurwitz": 4,
    "double": 8,
    "octaves": 8,
}


def emit(panel):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    file = parser.parse_args().out
    file.write_text(
        json.dumps(panel(), sort_keys=True, indent=2, default=lambda x: x.tolist())
        + "\n"
    )


def hist(values):
    return {str(k): int(v) for k, v in sorted(Counter(values).items())}


def sign(i, j, n):
    if n == 1:
        return 1
    m = n // 2
    if i < m and j < m:
        return sign(i, j, m)
    if i < m:
        return sign(j - m, i, m)
    if j < m:
        return sign(i - m, j, m) * (-1 if j else 1)
    return sign(j - m, i - m, m) * (1 if j > m else -1)


def cd(n):
    table = np.zeros((n, n, n), dtype=np.int64)
    for i, j in it.product(range(n), repeat=2):
        table[i, j, i ^ j] = sign(i, j, n)
    return table


def echelon(matrices, p):
    """Batch RREF of row lists over F_p. Output padded with zero rows."""
    a = matrices % p
    n, m, d = a.shape
    ranks = np.zeros(n, dtype=int)
    lookup = np.array([0] + [pow(i, -1, p) for i in range(1, p)])
    for c in range(d):
        allowed = (a[:, :, c] != 0) & (np.arange(m) >= ranks[:, None])
        batch = np.flatnonzero(allowed.any(axis=1))
        if not len(batch):
            continue
        row = ranks[batch]
        hit = allowed[batch].argmax(axis=1)
        tmp = a[batch, hit].copy()
        a[batch, hit] = a[batch, row]
        tmp = tmp * lookup[tmp[:, c], None] % p
        a[batch, row] = 0
        a[batch] = (a[batch] - a[batch, :, c, None] * tmp[:, None, :]) % p
        a[batch, row] = tmp
        ranks[batch] += 1
    return a, ranks


def normalize(rows, p):
    x = rows % p
    assert (x != 0).any(axis=1).all()
    first = x[np.arange(len(x)), (x != 0).argmax(axis=1)]
    inv = np.array([0] + [pow(i, -1, p) for i in range(1, p)])
    return x * inv[first, None] % p


def codes(name, n):
    if name == "hurwitz":
        return np.array([[0] * 4, [1] * 4])
    if name == "double":
        return np.array([[i] * 4 + [j] * 4 for i, j in it.product(range(2), repeat=2)])
    if name in ("octaves", "hamming"):
        words = [
            w
            for w in it.product([0, 1], repeat=8)
            if sum(w) % 2 == 0
            and np.bitwise_xor.reduce(np.nonzero(w)[0], initial=0) == 0
        ]
        if name == "octaves":
            words = [(w[1], w[0], *w[2:]) for w in words]
        return np.array(sorted(words))
    return np.zeros((1, n), dtype=int)


def exact_divide(x, k):
    assert (x % k == 0).all()
    return x // k


def basis(name, n):
    code = codes(name, n)
    red, r = echelon(code[None, :, :], 2)
    U = 2 * np.eye(n, dtype=int)
    for row in red[0, : r[0]]:
        U[:, row.argmax()] = row
    V = np.array((2 * Matrix(U).inv()).tolist(), dtype=int)
    assert np.array_equal(U @ V, 2 * np.eye(n, dtype=int))
    assert 2 ** int(r[0]) == len(code)
    return code, U, V


def multtab(U, V):
    n = len(U)
    return np.einsum("ru,sv,rst,kt->uvk", U, U, cd(n), V, optimize=True)


def neg_control():
    _, U, V = basis("hamming", 8)
    T = multtab(U, V)
    i, j, k = np.argwhere(T % 4)[0]
    return {
        "a_twice": U[:, i],
        "b_twice": U[:, j],
        "4ab_in_basis": T[i, j],
        "violating_component": k,
    }


def halfrows(n, p):
    """Euclidean coordinate halves grouped by parity word and squared length."""
    bound = int(np.sqrt(4 * p))
    items = {}
    for point in it.product(range(-bound, bound + 1), repeat=n):
        size = sum(x * x for x in point)
        if size <= 4 * p:
            key = tuple(x % 2 for x in point)
            items.setdefault(key, {}).setdefault(size, []).append(point)
    return {w: {j: np.array(a) for j, a in sub.items()} for w, sub in items.items()}


class Order:
    def __init__(self, name):
        self.name = name
        self.n = n = ORDERS[name]
        self.code, self.U, self.V = basis(name, n)
        self.G = exact_divide(self.U.T @ self.U, 2)
        assert not np.any(np.diag(self.G) % 2)
        self.C = exact_divide(self.V @ np.diag([1] + [-1] * (n - 1)) @ self.U, 2)
        self.T = exact_divide(multtab(self.U, self.V), 4)
        self.e = self.V[:, 0]
        eye = np.eye(n, dtype=int)
        assert np.array_equal(self.L(self.e), eye) and np.array_equal(
            self.R(self.e), eye
        )
        b = np.concatenate((eye, (eye[:, None, :] + eye).reshape(-1, n)))
        for A in [self.L, self.R]:
            M = A(b)
            adj = A(b @ self.C.T)
            assert np.array_equal(adj @ M, self.N(b)[:, None, None] * eye)
            assert np.array_equal(adj.transpose(0, 2, 1) @ self.G, self.G @ M)
        self.units = self.shell(1)
        uv = self.units @ self.G @ self.units.T
        self.squares = int((uv == 0).sum()) // 8
        self.hexagons = int((abs(uv) == 1).sum()) // 24

    def L(self, x):
        return np.einsum("...i,ijk->...kj", x, self.T)

    def R(self, x):
        return np.einsum("...j,ijk->...ki", x, self.T)

    def N(self, x):
        return exact_divide(((x @ self.G) * x).sum(axis=-1), 2)

    def shell(self, p):
        n = self.n // 2
        halves = halfrows(n, p)
        rows = []
        for w in self.code:
            right = halves.get(tuple(w[n:]), {})
            for j, X in halves.get(tuple(w[:n]), {}).items():
                if 4 * p - j not in right:
                    continue
                Y = right[4 * p - j]
                rows.append(
                    np.column_stack(
                        (np.repeat(X, len(Y), axis=0), np.tile(Y, (len(X), 1)))
                    )
                )
        if not rows:
            return np.empty((0, self.n), dtype=int)
        result = exact_divide(np.concatenate(rows) @ self.V.T, 2)
        assert np.all(self.N(result) == p)
        return result

    def info(self):
        return {
            "dimension": self.n,
            "index_over_coordinate": len(self.code),
            "doubled_basis_columns": self.U,
            "polar_determinant": int(Matrix(self.G).det()),
            "units": len(self.units),
            "square_planes": self.squares,
            "hex_planes": self.hexagons,
        }


def image_labels(matrices, p):
    space, ranks = echelon(matrices.transpose(0, 2, 1), p)
    assert np.all(ranks == matrices.shape[1] // 2)
    indices = np.unique(
        space.reshape(len(space), matrices.shape[1] ** 2), axis=0, return_inverse=True
    )[1]
    return indices.ravel()


def summary(order, x, p):
    n = order.n
    lines, idx, mults = np.unique(
        normalize(x, p), axis=0, return_inverse=True, return_counts=True
    )
    idx = idx.ravel()
    left = image_labels(order.L(lines), p)[idx]
    right = image_labels(order.R(lines), p)[idx]
    assert len(set(left)) == len(set(right))
    counts = {
        "shell": len(x),
        "lattice_index": p ** (n // 2),
        "line_weights": hist(mults),
        "directions": len(lines),
        "left_weights": hist(Counter(left).values()),
        "right_weights": hist(Counter(right).values()),
        "pair_weights": hist(Counter(zip(left, right, strict=True)).values()),
        "left": len(set(left)),
        "right": len(set(right)),
        "pairs": len(set(zip(left, right, strict=True))),
    }
    if p > 2:
        sq = 2 if p % 4 == 1 else 0
        he = 2 if p == 3 else (4 if p % 3 == 1 else 0)
        expected = len(x) // 2 - order.squares * sq - order.hexagons * he
        assert expected == len(lines)
        assert len(lines) == counts["pairs"]
        assert counts["left"] == ({2: sq, 4: p + 1, 8: expected}[n])
        if n == 8 and order.name == "graves":
            assert len(x) == 16 * (p**3 + 1)
            lifts = x[mults[idx] > 2]
            assert ((lifts != 0).sum(axis=1) == 2).all()
            planes = Counter(tuple(np.flatnonzero(a)) for a in lifts)
            assert not sq or len(planes) == 28
            counts["extra_planes"] = hist(planes.values())
            counts["nonunital_planes"] = sum(int(0 not in v) for v in planes)
    elif order.name in ("gauss", "lipschitz", "graves"):
        assert counts["left"] == n - 1
        moves = np.array([np.bitwise_xor.reduce(np.flatnonzero(a)) for a in x])
        assert len(set(zip(left, moves, strict=True))) == n - 1
    if n == 8 and (p > 2 or order.name == "octaves"):
        assert counts["left"] == counts["directions"]
        tr = (order.e @ order.G @ lines.T) % p
        counts["trace_zero_directions"] = int((tr == 0).sum())
    return counts


def reassociate(order, x, p):
    """Literal index via inverse matrix on each pair, modulo independent signs."""
    signed = x[x[np.arange(len(x)), (x != 0).argmax(axis=1)] > 0]
    lines, idx, mults = np.unique(
        normalize(signed, p), axis=0, return_inverse=True, return_counts=True
    )
    m = mults[idx.ravel()]
    tr = (signed @ order.G @ order.e) % p
    all_pairs = order.name in ("graves", "lipschitz") and p == 3
    if all_pairs:
        probes = np.arange(len(signed))
    else:
        probes = np.unique(np.column_stack((m, tr == 0)), axis=0, return_index=True)[1]
    L = order.L(signed)
    D = order.L(signed @ order.C.T)
    cases = Counter()
    fail = None
    unit_example = None
    for j in probes:
        b = signed[j]
        ab = L @ b
        product = order.L(ab)
        first = D @ product
        inside = (first % p == 0).all(axis=(1, 2))
        equal = ((D[j] @ first) % (p * p) == 0).all(axis=(1, 2))
        assert not np.any(equal & ~inside)
        if order.n == 4:
            assert equal.all()
        else:
            assert int(equal.sum()) == m[j] * (1 + int(tr[j] != 0))
            assert int(inside.sum()) * 2 == len(order.units) * (1 + int(tr[j] != 0))
            zeroline = (ab % p == 0).all(axis=1)
            assert int((equal & zeroline).sum()) == m[j]
            assert np.array_equal(
                inside, zeroline | ((ab - signed * tr[j]) % p == 0).all(axis=1)
            )
            # Membership of b-line after right multiplication by a unit.
            candidates = order.L(b) @ order.units.T
            eligible = np.all(
                normalize(candidates.T, p) == lines[idx.ravel()[j]], axis=1
            )
            assert eligible.sum() == m[j] * 2
            if unit_example is None and not eligible.all():
                k = np.argwhere(~eligible)[0, 0]
                unit_example = {
                    "b": b,
                    "unit": order.units[k],
                    "b_times_unit": candidates[:, k],
                }
            if tr[j]:
                v = order.units[eligible] @ order.C.T
                good_second = -v @ order.R(b).T
                good_second = good_second[
                    good_second[np.arange(len(v)), (good_second != 0).argmax(axis=1)]
                    > 0
                ]
                assert set(map(tuple, good_second)) == set(
                    map(tuple, signed[equal & ~zeroline])
                )
        if fail is None and np.any(inside & ~equal):
            k = np.flatnonzero(inside & ~equal)[0]
            Q = exact_divide(D[j] @ first[k], p)
            i, h = np.argwhere(Q % p)[0]
            fail = {
                "a": signed[k],
                "b": b,
                "ab": ab[k],
                "bad_inverse_entry": [i, h, Q[i, h], p],
            }
        cases[
            (m[j] * 2, bool(tr[j] == 0), int(inside.sum()) * 2, int(equal.sum()) * 2)
        ] += 2
    return {
        "all_pairs": all_pairs,
        "tested_signed_b": 2 * len(probes),
        "signed_a_per_b": len(x),
        "cases": [
            [int(m), z, a, e, count] for (m, z, a, e), count in sorted(cases.items())
        ],
        "first_not_equal": fail,
        "unit_changes_image": unit_example,
    }


def projective2(X, p):
    """Normalized column generator of a rank-one direct summand, mod p or p²."""
    a = X % p
    n, m, d = a.shape
    valid = np.gcd(a, p) == 1
    assert valid.any(axis=(1, 2)).all()
    i, j = np.unravel_index(valid.reshape(n, m * d).argmax(axis=1), (m, d))
    ids = np.arange(n)
    v = a[ids, :, j]
    scale = np.array([pow(int(k), -1, p) for k in a[ids, i, j]], dtype=int)
    v = v * scale[:, None] % p
    assert np.array_equal(a, v[:, :, None] * a[ids, i, :][:, None, :] % p)
    return v


def stable_lines(c, p):
    J = np.array([[0, -c * c], [1, 0]])
    lines = np.array([[1, y] for y in range(p)] + [[0, 1]])
    Jlines = lines @ J.T
    hit = (lines[:, 0] * Jlines[:, 1] - lines[:, 1] * Jlines[:, 0]) % p == 0
    return lines[hit]


def neighbours(order, X, p):
    J = np.array([[0, -1], [1, 0]])
    m = p * p
    a, b = next(
        (x, y)
        for x, y in it.product(range(m), repeat=2)
        if (x * x + y * y + 1) % m == 0
    )
    K = np.array([[a, b], [b, -a]])
    basis = np.array([np.eye(2, dtype=int), J, K, J @ K])
    B = np.einsum("ic,ijk->cjk", order.U, basis) * pow(2, -1, m) % m
    assert np.array_equal(
        B[:, None] @ B[None, :] % m, (order.T @ B.reshape(4, 4)).reshape(4, 4, 2, 2) % m
    )
    assert int(Matrix(B.reshape(4, 4)).det()) % p
    Q = (X @ B.reshape(4, 4)).reshape(-1, 2, 2) % m
    u = projective2(Q, p)
    v = projective2(Q.transpose(0, 2, 1), p)
    lines, first, inv = np.unique(u, axis=0, return_index=True, return_inverse=True)
    assert len(lines) == p + 1
    # Compare literal spaces in the order basis, not just totals.
    for marked, read in [(u, order.L), (v, order.R)]:
        label = image_labels(read(X), p)
        obj = np.unique(marked, axis=0, return_inverse=True)[1].ravel()
        assert len(set(zip(obj, label, strict=True))) == p + 1
    pairs = (
        inv.ravel()[:, None] * (p + 1)
        + np.unique(v, axis=0, return_inverse=True)[1].reshape(-1, 1)
    ).ravel()
    mult = np.bincount(pairs, minlength=(p + 1) ** 2).reshape(p + 1, p + 1)
    # Choose one lift per first line. One backward edge, p forward edges.
    reps = Q[first]
    F = reps[:, None] @ reps[None, :] % m
    returns = (F % p == 0).all(axis=(2, 3))
    assert np.all(returns.sum(axis=1) == 1)
    forward = F[~returns]
    W = projective2(forward, m)
    assert len(np.unique(W, axis=0)) == p * (p + 1)
    assert np.array_equal(normalize(W, p), np.repeat(lines, p, axis=0))
    second = np.einsum("ij,nj->ni", J, W)
    stable = (W[:, 0] * second[:, 1] - W[:, 1] * second[:, 0]) % m == 0
    gauss = stable_lines(1, p)
    assert {tuple(w) for w in normalize(W[stable], p)} == set(map(tuple, gauss))
    assert int(stable.sum()) == len(gauss)
    return {
        "splitting": [a, b],
        "label_order": lines,
        "left_right_weights": mult,
        "return_index": returns.argmax(axis=1),
        "cyclic": len(W),
        "stable_depth_two": W[stable],
        "first_lifts": X[first],
    }


def conductor(p, c):
    stable = stable_lines(c, p)
    bound = int(np.sqrt(p))
    vec = np.array(
        [
            (x, y)
            for x, y in it.product(range(-bound, bound + 1), repeat=2)
            if x * x + (c * y) ** 2 == p
        ],
        dtype=int,
    ).reshape(-1, 2)
    M = np.array([[[x, -c * c * y], [y, x]] for x, y in vec], dtype=int).reshape(
        -1, 2, 2
    )
    actual = np.unique(projective2(M, p), axis=0)
    assert set(map(tuple, actual)) <= set(map(tuple, stable))
    if c == 1:
        assert np.array_equal(np.unique(stable, axis=0), actual)
    # J's normalizer maps the two lines to one another, a shear need not.
    reflected = normalize(stable * np.array([1, -1]), p)
    sheared = normalize(stable @ np.array([[1, 0], [1, 1]]), p)
    assert set(map(tuple, reflected)) == set(map(tuple, stable))
    return {
        "c": c,
        "p": p,
        "stable": stable,
        "principal": actual,
        "reduced_trace": len(stable) - 1,
        "reflection": reflected,
        "shear": sheared,
    }


def unit_orbits(order, X, p):
    """Equivalence generated by right multiplication, not a purported group of units."""
    if not len(X):
        return {}
    radix = 2 * int(np.max(abs(X))) + 1
    key = radix ** np.arange(order.n)
    addr = X @ key
    assert len(set(addr)) == len(X)
    sorted_idx = addr.argsort()
    T = order.R(order.units)
    out = np.arange(len(X))
    # Scan units one at a time. Never materialize the full orbit graph.
    for U in T:
        f = sorted_idx[np.searchsorted(addr[sorted_idx], X @ (U.T @ key))]
        assert np.array_equal(X[f], X @ U.T)
        if np.array_equal(out, out[f]):
            continue
        hi = np.maximum(out, out[f])
        lo = np.minimum(out, out[f])
        np.minimum.at(out, hi, lo)
        while not np.array_equal(out, out[out]):
            out = out[out]
        # Multiple proposed links can have the same head.
        while not np.array_equal(out, out[f]):
            np.minimum.at(out, np.maximum(out, out[f]), np.minimum(out, out[f]))
            while not np.array_equal(out, out[out]):
                out = out[out]
    sizes = np.bincount(out)[out]
    if order.name == "graves" and p > 2:
        subsets, ix = np.unique(X != 0, axis=0, return_inverse=True)
        predictions = []
        for supp in subsets:
            S = np.flatnonzero(supp)
            shifts = {0}
            for h in S ^ S[0]:
                shifts |= {s ^ h for s in shifts}
            predictions.append(16 * len(shifts))
        assert np.array_equal(sizes, np.array(predictions)[ix.ravel()])
    labels = image_labels(order.L(X), p)
    assert len(set(zip(labels, out, strict=True))) == len(set(labels))
    if order.n <= 4:
        assert len(set(labels)) == len(set(out))
    ans = {"components": len(set(out)), "component_sizes": hist(Counter(out).values())}
    if max(sizes) > len(T):
        a = X[sizes.argmax()]
        neighbors = T @ a
        two_steps = T @ neighbors.T
        missing = ~np.isin((key @ two_steps), neighbors @ key)
        j, i = np.argwhere(missing)[0]
        ans["two_steps_needed"] = {
            "a": a,
            "u": order.units[i],
            "v": order.units[j],
            "au_v": two_steps[j, :, i],
        }
    return ans


def run():
    from ..lvi_pilot.transport import mul

    e = np.eye(8, dtype=int).tolist()
    assert np.array_equal(
        cd(8), np.array([[mul(tuple(x), tuple(y)) for y in e] for x in e])
    )
    data = {}
    for name in ORDERS:
        order = Order(name)
        entry = data[name] = order.info()
        for p in PRIMES:
            if name in ("octaves", "double") and p > 7:
                continue
            X = order.shell(p)
            cell = entry[str(p)] = summary(order, X, p)
            if name not in ("double", "octaves") or p <= 3:
                cell["unit_moves"] = unit_orbits(order, X, p)
            if p > 2 and order.n == 4:
                cell["tree"] = neighbours(order, X, p)
            if (
                order.n >= 4
                and (p > 2 or name == "octaves")
                and (p <= 5 or name == "graves" and p <= 7)
            ):
                cell["bracket"] = reassociate(order, X, p)
    return {
        "orders": data,
        "rejected_hamming_product": neg_control(),
        "gaussian_lines": [conductor(p, c) for p in PRIMES for c in (1, 3)],
    }


if __name__ == "__main__":
    emit(run)
