"""Integer Jones and octonion instruments, including single-erasure certificates."""

import argparse
import json
from collections import Counter
from itertools import combinations, permutations
from math import comb, gcd
from pathlib import Path

import numpy as np
import sympy as sp

from ..context.irreducibility_check import mask, square_roles

N = 70
STATES = ["".join(s) for s in combinations("01234567", 4)]
ROLES = ["".join(s) for s in permutations("01234567", 4) if s[2] < s[3]]
FIRST = """

-3201 -4012 -1205 -6201 +1027 -4013 -3105 +0136 -3701 +1504
-0614 -4701 -6105 +1705 -7016 +2304 -5203 +0623 +0327 -2045
+0426 +0247 -5602 -5702 +0627 +0435 -0634 -3407 +0356 +0735
-3706 +4605 -4507 -4607 -6507 +1234 +1325 +1623 -7213 +2514
-6214 -7412 +6215 +5712 -7126 -5413 +1346 +3147 -6315 -5713
+1736 -6415 -7145 +7416 -5167 +4523 -4236 +7324 +6523 +2735
-6723 +2645 -7524 +2467 +5726 -4635 +3745 +4367 +3657 +6457
""".split()  # noqa: SIM905


ADVANCED = """
-1302 +1024 -5102 +0612 +0712 -0314 +3015 +3106 -7013 -4015
-6014 -7014 +6105 -7501 +0716 -4203 -2503 +3602 +2037 -4025
-2046 +0247 -6502 +2507 -6027 -5034 -6304 +4037 +3056 -3057
+3067 +4056 +5047 +0647 -7605 +4213 -2513 -6312 -3127 -2415
+2146 -7412 -6125 +2517 +1726 +3145 -6134 +4317 -6513 +1537
+1367 -5146 -7145 +6147 +1567 -5423 +2436 -4327 +6325 +2735
+2367 +5426 -7245 -6247 +2657 -6345 -4735 +6347 -6735 +5746
""".split()  # noqa: SIM905


def jones(roles):
    return sp.Matrix(
        [[mask(*(int(i in s) for i in role)) for s in STATES] for role in roles]
    )


def dimensions():
    return sp.Matrix(
        [
            [1 + comb(len(set(t) & set(s)), 2) + int(t == s) for t in STATES]
            for s in STATES
        ]
    )


def integers(a):
    assert all(t.is_Integer for t in a)
    return np.array(a.tolist(), dtype=np.int64)


def bezout(v):
    u = []
    g = 0
    for z in v:
        a, b, g = map(int, sp.gcdex(g, int(z)))
        u = [x * a for x in u] + [b]
    assert sum(a * int(b) for a, b in zip(u, v)) == g
    return g, u


def section(B, p):
    """One primitive relation on 71 instruments and an integral section."""
    d = int(B.det(method="domain-ge"))
    assert d
    C = B.col_join(p)
    A = d * B.inv(method="DM")
    v = (p * A).row_join(sp.Matrix([[-d]]))
    assert v * C == sp.zeros(1, N)
    g, h = bezout(list(v))
    assert g == 1
    t = A * sp.Matrix(h[:N])
    shift = t.applyfunc(lambda x: (x + abs(d) // 2) % abs(d) - abs(d) // 2)
    L = (A.row_join(sp.zeros(N, 1)) - shift * v) / d
    assert L * C == sp.eye(N)
    return integers(L), integers(v)[0], integers(A), d


def price(mat, relation):
    """Minimize max entry and maximum absolute row sum independently."""
    peak = np.max(np.abs(mat), axis=1)
    mass = np.sum(np.abs(mat), axis=1)
    radius = max(
        2 * int(max(peak)) // int(max(abs(relation))),
        2 * int(max(mass)) // int(sum(abs(relation))),
    )
    assert int(max(peak)) + radius * int(max(abs(relation))) < 2**62 // N
    for k in range(-radius, radius + 1):
        m = np.abs(mat + k * relation)
        peak = np.minimum(peak, m.max(axis=1))
        mass = np.minimum(mass, m.sum(axis=1))
    return [int(peak.max()), int(mass.max())]


def trade(words):
    assert ["".join(sorted(w[1:])) for w in words] == STATES
    sig = np.array([1 if w[0] == "+" else -1 for w in words] + [-1, 1])
    B = jones([w[1:] for w in words])
    O = dimensions()
    C = B.col_join(O[[0, -1], :])
    assert sp.Matrix([sig.tolist()]) * C == sp.zeros(1, N)
    L, v, A, d = section(B, O[0, :])
    L = np.column_stack((L, np.zeros(N, dtype=np.int64)))
    v = np.r_[v, 0]
    A = np.column_stack((A, np.zeros((N, 2), dtype=np.int64)))
    data = integers(C)
    assert max(map(int, np.abs(L).flat)) < 2**61 // (8 * (N + 2))
    assert max(map(int, np.abs(v))) < 2**61 // (8 * (N + 2))
    assert max(map(int, np.abs(A).flat)) < 2**61 // (8 * (N + 2))
    sym = 2 * v[:N] - sig[:N] * d
    assert np.array_equal(sym, (data[-2] + data[-1]) @ A[:, :N])
    assert min(abs(sym)) > 1
    assert len(set(words)) == N and all(w[0] in "+-" for w in words)
    assert np.all(sig[:N] + sig[:N][::-1] == 0)
    counts = [sum(w[0] == "+" and i in w for w in words) for i in "01234567"]
    ans = []
    for j in range(N + 2):
        f = sig * sig[j]
        m = L - L[:, [j]] * f
        z = v - v[j] * f
        assert np.all(m[:, j] == 0) and np.array_equal(m @ data, np.eye(N, dtype=int))
        assert not z[j] and np.all(z @ data == 0) and gcd(*z) == 1
        a = np.abs(A - A[:, [j]] * f)
        ans.append([*price(m, z), int(a.max()), int(max(a.sum(axis=1)))])
    return {
        "det": d,
        "signed": " ".join(words),
        "positions": counts,
        "hidden_order_index": list(map(int, abs(sym))),
        "relation": list(map(int, v)),
        "prices": ans,
        "worst": list(map(max, zip(*ans))),
        "best": list(map(min, zip(*ans))),
        "role_changes": sum(w[1:] != x for w, x in zip(words, square_roles())),
    }


def indices(Y):
    u, v = np.triu_indices(N, 1)
    return u, v, np.gcd(Y[u], (Y[v] - Y[u]) // 19)


def histogram(data):
    return {str(k): int(v) for k, v in sorted(Counter(data).items())}


def evidence(B, P, Q, expected):
    """Independently pivot the readings in reverse order, keeping the supplements."""
    A = B.col_join(P).col_join(Q)
    idx = list(reversed(range(N + 2)))
    ix = A[idx, :].T.rref()[1]
    piv = [idx[j] for j in ix]
    assert piv != list(range(N)) and len(piv) == N
    p, q = sorted(set(idx) - set(piv))
    base = A[piv, :]
    d = abs(base.det(method="domain-ge"))
    U = A[[p, q], :] * base.inv(method="DM")
    assert U * base == A[[p, q], :]
    M = sp.zeros(2, N + 2)
    for j, k in enumerate(piv):
        M[:, k] = U[:, j]
    M[:, p] = -sp.eye(2)[:, 0]
    M[:, q] = -sp.eye(2)[:, 1]
    assert M * A == sp.zeros(2, N)
    minors = integers(d * (M[0, :].T * M[1, :] - M[1, :].T * M[0, :]))
    orders = np.gcd.reduce(minors, axis=0)
    assert np.array_equal(orders, np.r_[expected, 1, 1])
    i = int(np.argmax(orders))
    k = int(next(z for z in range(N + 2) if z != i and minors[z, i]))
    assert abs(
        A[[l for l in idx if l not in (i, k)], :].det(method="domain-ge")
    ) == abs(minors[i, k])
    return [int(d), int(abs(minors[i, k])), int(orders[i])]


def exchanges(Y, Q, roles):
    """Exact parity pruning and integer rank-one updates for all unit exchanges."""
    best = 70
    records = []
    tried = 0
    same = 0
    candidate_pairs = 0
    u, v = np.triu_indices(N, 1)
    for k, j in zip(*np.where(abs(Q) == 1)):
        if ROLES[k] in roles:
            continue
        tried += 1
        same += int(sorted(ROLES[k]) == sorted(roles[j]))
        y = Y - Y[:, [j]] * Q[k, j] * Q[k]
        y[:, j] = Y[:, j] * Q[k, j]
        even = np.packbits(y % 2 == 0, axis=1)
        # Discard an exchange-pair only with a certified lower bound.
        lo = POPCOUNT[(even[u] & even[v])].sum(axis=1)
        a, b = u[lo <= best], v[lo <= best]
        if len(a) == 0:
            continue
        candidate_pairs += len(a)
        counts = np.sum(np.gcd(y[a], (y[b] - y[a]) // 19) != 1, axis=1)
        n = int(counts.min())
        if n > best:
            continue
        if n < best:
            best = n
            records = []
        for i in np.where(counts == best)[0]:
            records.append([roles[j], ROLES[k], STATES[a[i]], STATES[b[i]]])
    return {
        "tried": tried,
        "same": same,
        "checked": candidate_pairs,
        "best": best,
        "examples": records,
    }


POPCOUNT = np.array([i.bit_count() for i in range(256)], dtype=np.uint8)


def base(rows, modern):
    B = jones(rows)
    O = dimensions()
    inv = B.inv(method="DM")
    assert B.det(method="domain-ge") == 19
    Y = integers(19 * O * inv)
    assert np.all(Y.sum(axis=1) == 161) and np.all((Y - Y[0]) % 19 == 0)
    u, v, g = indices(Y)
    bad = np.sum(g != 1, axis=1)
    worst = int(np.argmax(g) // N)
    best = int(np.argmin(bad))
    hist = Counter()
    triple = None
    for a in range(N - 2):
        i, j = np.triu_indices(N - a - 1, 1)
        h = (Y[a + 1 :] - Y[a]) // 19
        t = np.gcd(np.gcd(Y[a], h[i]), h[j])
        c = (t != 1).sum(axis=1)
        hist.update(c)
        k = int(c.argmin())
        if triple is None or c[k] < triple[0]:
            triple = (int(c[k]), a, int(a + 1 + i[k]), int(a + 1 + j[k]), t[k])
    _nb, i, j, k, d = triple
    x = np.where(np.all(np.gcd(d, (Y - Y[i]) // 19) == 1, axis=1))[0]
    pair = [STATES[u[best]], STATES[v[best]]]
    minors = []
    for ix in [best, worst]:
        minors.append(evidence(B, O[u[ix], :], O[v[ix], :], g[ix]))
    late = np.zeros((N, N), dtype=bool)
    np.logical_or.at(late, u, g == 1)
    np.logical_or.at(late, v, g == 1)
    a = integers(19 * sp.ones(1, N) * inv)[0]
    # Use the known total as an unerasable anchor. 8*70 == 161 mod 19.
    assert np.all((Y - 8 * a) % 19 == 0)
    known = np.gcd(a, (Y - 8 * a) // 19)
    z = np.gcd(known[u], known[v])
    out = {
        "best": pair,
        "orders": {rows[h]: int(t) for h, t in enumerate(g[best]) if t != 1},
        "pair_defects": histogram(bad),
        "repeats": histogram(np.sum(abs(Y) != 1, axis=1)),
        "rank_losses": histogram(np.sum(g == 0, axis=1)),
        "triples": {str(k): int(v) for k, v in sorted(hist.items())},
        "example3": [STATES[z] for z in [i, j, k]],
        "fourth": [STATES[q] for q in x],
        "independent_minors": minors,
        "late1": int(np.sum(np.any(abs(Y) == 1, axis=0))),
        "late2": int(np.sum(np.any(g == 1, axis=0))),
        "early1_late1": histogram(late.sum(axis=1)),
        "known1": histogram((known != 1).sum(axis=1)),
        "known2": histogram((z != 1).sum(axis=1)),
        "known_lost": histogram(np.sum((g != 1) & (np.gcd(g, a) != 1), axis=1)),
        "total_only": int(np.sum(abs(a) == 1)),
    }
    # With one more dimension bought, its own loss leaves the original pair.
    if modern:
        adj = integers(19 * inv)
        change = integers(O - B)
        assert change.min() == 1
        weight = (change * np.maximum(-adj.T, 0)).sum(axis=1)
        assert min(weight) > 19
        out["hidden_type_mass"] = list(map(int, weight))
        out["replacement_dets"] = list(map(int, 19 + (change * adj.T).sum(axis=1)))
        out["total_silent"] = [rows[i] for i in np.flatnonzero(a == 0)]
        Q = integers(jones(ROLES) * inv)
        out["swaps"] = exchanges(Y, Q, rows)
        assert np.all(Q.sum(axis=1) == 1)
        matches = []
        for r, i, j in zip(g, u, v):
            pos = np.flatnonzero(r != 1)
            for h in np.where(np.all(np.gcd(r[pos, None], Q[:, pos].T) == 1, axis=0))[
                0
            ]:
                matches.append([STATES[i], STATES[j], ROLES[h]])
        out["extra_role"] = matches
        changed = rows.copy()
        changed[2] = ROLES[5]
        T = integers(19 * O * jones(changed).inv(method="DM"))
        assert abs(jones(changed).det(method="domain-ge")) == 19
        assert np.all(
            np.gcd(np.gcd(T[0], (T[45] - T[0]) // 19), (T[63] - T[0]) // 19) == 1
        )
        out["swap_triple"] = [rows[2], ROLES[5], STATES[0], STATES[45], STATES[63]]
    return out


def run():
    old = [{"5304": "4305", "5314": "4315"}.get(w, w) for w in square_roles()]
    return {
        "first": trade(FIRST),
        "advanced": trade(ADVANCED),
        "base": base(square_roles(), True),
        "prior": base(old, False),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
