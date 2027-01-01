"""Spare dyads at actual unused Walsh addresses, with all scalar demands."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import gcd, lcm, prod

import numpy as np

from ..fortyseven.common import past
from ..sixty.bridgewalk import sign_tables
from ._write import emit


def walsh(n):
    return np.asarray(
        [[(-1) ** ((i & j).bit_count()) for i in range(n)] for j in range(n)]
    )


def key(v):
    vals = tuple(map(int, v))
    g = gcd(*vals)
    if not g:
        return ()
    if next(t for t in vals if t) < 0:
        g = -g
    return tuple(y // g for y in vals)


def system(rows):
    pivot = {}
    for row in rows:
        v = list(map(Q, row))
        for j in range(3):
            if not v[j]:
                continue
            if j in pivot:
                v = [a - v[j] * b for a, b in zip(v, pivot[j])]
            else:
                pivot[j] = [z / v[j] for z in v]
                break
        else:
            if v[3]:
                return None
    h = [Q(0)] * 3
    for j in sorted(pivot, reverse=True):
        h[j] = pivot[j][3] - sum(x * y for x, y in zip(h, pivot[j]))
    return h


def proof(C, I, w, additional, xy, pqr):
    # x,y are coordinates of the two new columns in the old column chart.
    x, y = xy
    p, q, r = pqr
    U = [p, 1, 0, 0]
    V = [0, 0, p * q - r, q]
    if not q and not r:
        V = [0] * 4
    ops = [[t - a * p, -a, -b * (p * q - r), t - b * q] for t, a, b in zip(w, x, y)]
    ops.extend([U, V][: len(additional)])
    for a, b, c, d in ops:
        assert a * d == b * c
    data = []
    for row in C:
        v = sum(z * int(row[k]) for k, z in zip(I, w))
        assert [
            sum(u * int(row[k]) for k, u in zip([*I, *additional], t))
            for t in zip(*ops)
        ] == [v, 0, 0, v]
    for a, b, c, d in ops:
        if a:
            s = [[a, c], [1, b / a]]
        elif b:
            s = [[b, d], [0, 1]]
        else:
            s = [[0, 1], [c, d]]
        assert [x * y for x in s[0] for y in s[1]] == [a, b, c, d]
        data.append([[str(t) for t in row] for row in s])
    return [[*I, *additional], data]


def audit(C, I, W, available, base, free, hard=False):
    w = list(map(Q, W))
    # base selects independent rows. free is a left inverse after chart restriction.
    X = free @ C[base, :]
    d = int(X[0, I[0]])
    assert d and np.array_equal(X[:, I], d * np.eye(len(I), dtype=int))
    outside = d * C - C[:, I] @ X
    used = [i for i, t in enumerate(w) if t]
    z = used[0]
    target = np.asarray([int(v * lcm(*(t.denominator for t in w))) for v in w])
    pivot = target[z]
    residual = X[used, :] * pivot - target[used, None] * X[z]
    count = Counter()
    witness = {}
    direct = []
    groups = defaultdict(list)
    for k in available:
        rem = key(outside[:, k])
        if not rem:
            direct.append(k)
            if X[z, k] and not residual[:, k].any():
                count["single"] += 1
                if "single" not in witness:
                    # Use a diagonal matrix on the new slot.
                    t = w[z] * d / int(X[z, k])
                    h = [Q(int(v), d) for v in X[:, k]]
                    witness["single"] = diagonal(C, I, w, [k], [t], h, t)
        else:
            groups[rem].append(k)
    for K in groups.values():
        u = next(i for i, v in enumerate(outside[:, K[0]]) if v)
        for i, j in combinations(K, 2):
            a, b = int(outside[u, j]), -int(outside[u, i])
            if not X[z, i] * a + X[z, j] * b:
                continue
            if (residual[:, i] * a + residual[:, j] * b).any():
                continue
            count["outside"] += 1
            if "outside" not in witness:
                h = [Q(int(t), d) for t in X[:, i] * a + X[:, j] * b]
                t = w[z] / h[z]
                witness["outside"] = diagonal(C, I, w, [i, j], [a * t, b * t], h, t)
    for i, j in combinations(direct, 2):
        x, y = [[Q(int(t), d) for t in X[:, k]] for k in (i, j)]
        rows = [[a * t, b * t, -a * b, t * t] for t, a, b in zip(w, x, y)]
        ans = system(rows)
        if ans is None:
            continue
        count["inside"] += 1
        if "inside" not in witness:
            witness["inside"] = proof(C, I, w, [i, j], [x, y], ans)
    if hard:
        assert len(available) == 184 and C.shape[0] == 17 and not direct
        assert Counter(map(len, groups.values())) == {1: 140, 2: 22}
        pairs = []
        for r in groups.values():
            if len(r) != 2:
                continue
            i, j = r
            u = next(k for k, v in enumerate(outside[:, i]) if v)
            a, b = int(outside[u, j]), -int(outside[u, i])
            g = gcd(a, b)
            a //= g
            b //= g
            h = [Q(int(t), d) for t in X[:, i] * a + X[:, j] * b]
            pairs.append([i, j, a, b, h])
        count["pair_trials"] = len(pairs) * (len(pairs) - 1) // 2
        for (i, j, a, b, x), (k, l, f, g, y) in combinations(pairs, 2):
            rows = [[p * t, q * t, -p * q, t * t] for t, p, q in zip(w, x, y)]
            ans = system(rows)
            if ans is None:
                continue
            count["pairing"] += 1
            if "pairing" not in witness:
                A = np.column_stack(
                    [C, a * C[:, i] + b * C[:, j], f * C[:, k] + g * C[:, l]]
                )
                witness["pairing"] = [
                    [i, j, a, b],
                    [k, l, f, g],
                    proof(A, I, w, [256, 257], [x, y], ans),
                ]
    return [len(available), len(direct), dict(count), witness]


def diagonal(C, I, w, J, z, h, t):
    # First answer remains w. Second is w-th plus the complementary slot(s).
    a = [*w, *([Q(0)] * len(J))]
    b = [*(c - t * d for c, d in zip(w, h)), *z]
    assert all(x * y == 0 for x, y in zip(a, b))
    assert all(sum((u - v) * int(r[k]) for u, v, k in zip(a, b, I + J)) == 0 for r in C)
    return [I + J, list(map(str, a)), list(map(str, b))]


def pentagons():
    table = sign_tables()
    H = walsh(256)

    def marks(side, i, j):
        return [16 * x + y for x, y in product(table[side][i], table[side][j])]

    data = []
    for n, panel in enumerate(past(61, "pivotmixed")["masks"]):
        for side, g, tests, prev in panel["tests"]:
            if len(tests) != 4:
                continue
            own, other = panel["groups"][side], panel["groups"][1 - side]
            slots = [k for i, j, _ in own for k in marks(side, i, j)]
            avail = sorted(set(range(256)) - set(slots))
            C = np.array(
                [np.asarray(v) @ H[marks(1 - side, i, j)] for i, j, v in other]
            )
            old = [(i, j) for i, j, v in other]
            base = [old.index(tuple(e[:2] if side else e[2:])) for _, e, _, _ in tests]
            I = marks(side, *g)
            W = [Q(x, 4) for x in next(a for i, j, a in own if [i, j] == g)]
            D = C[base][:, I]
            assert D.tolist() == [t[2][:4] for t in tests]
            data.append([n, side, *audit(C, I, W, avail, base, D.T, side and n == 21)])
            if side and not data[-1][-1]:
                assert all(W) and not data[-1][3]
                y = (C[:, I] @ np.asarray([int(2 * v) for v in W])) // 2
                assert (abs(y) == 4).all() and (abs(C) == 4).all()
                masks = {}
                for k in avail:
                    for sign in (-1, 1):
                        z = sum(
                            1 << int(i) for i in np.flatnonzero(C[:, k] * sign != y)
                        )
                        masks.setdefault(z, (k, sign))
                allset = (1 << len(C)) - 1
                hits = [
                    [masks[i], masks[j], masks[allset ^ i ^ j]]
                    for i, j in combinations(masks, 2)
                    if not i & j and allset ^ i ^ j in masks
                ]
                if hits:
                    choices = hits[0]
                    den = 1
                else:
                    pairs = {}
                    for i, j in combinations(masks, 2):
                        if not i & j:
                            pairs[i | j] = (masks[i], masks[j])
                    four = [
                        [*v, *pairs[allset ^ k]]
                        for k, v in pairs.items()
                        if allset ^ k in pairs
                    ]
                    if not four:
                        # A single heavy term plus three singles. Exactly two
                        # of the three single masks must cover each residual row.
                        for u, v in combinations(masks, 2):
                            h = allset ^ (u | v)
                            if h in masks and u ^ v in masks:
                                choices = [
                                    (masks[h][0], 2 * masks[h][1]),
                                    masks[u],
                                    masks[v],
                                    masks[u ^ v],
                                ]
                                break
                        else:
                            pair = {
                                (u | v, u & v): (u, v)
                                for u, v in combinations(masks, 2)
                            }
                            hit = None
                            for h in masks:
                                for (e, f), (u, v) in pair.items():
                                    if h & f:
                                        continue
                                    other = pair.get(
                                        (allset ^ (f | (h & e)), allset ^ (h | e))
                                    )
                                    if other:
                                        hit = [masks[k] for k in (h, u, v, *other)]
                                        break
                                if hit:
                                    break
                            assert hit
                            choices = hit
                        den = 1
                    else:
                        choices = four[0]
                        den = 2
                assert len({k for k, t in choices}) == len(choices)
                assert np.array_equal(sum(t * C[:, k] for k, t in choices), den * y)
                data[-1][-1]["partition"] = [den, choices]
    return data


def rational():
    H = walsh(16)
    data = []
    for n, panel in enumerate(past(60, "batchdistance")["partial"]):
        for side in range(2):
            own, other = [panel[s] for s in ("PQ" if not side else "QP")]
            slots = [k for i, j, *_ in own for k in (i, j)]
            avail = sorted(set(range(16)) - set(slots))
            D = lcm(*(Q(v).denominator for _, _, *vs in other for v in vs))
            C = np.asarray(
                [int(Q(a) * D) * H[i] + int(Q(b) * D) * H[j] for i, j, a, b in other]
            )
            for i, j, a, b in own:
                I = [i, j]
                assert all(Q(a) * int(x) + Q(b) * int(y) == D for x, y in C[:, I])
                for base in combinations(range(3), 2):
                    T = C[list(base)][:, I]
                    if T[0, 0] * T[1, 1] != T[0, 1] * T[1, 0]:
                        break
                else:
                    data.append([n, side, I, None])
                    continue
                inverse = np.array([[T[1, 1], -T[0, 1]], [-T[1, 0], T[0, 0]]])
                data.append(
                    [n, side, I, *audit(C, I, [a, b], avail, list(base), inverse)]
                )
    return data


def cramer(n):
    ps = [
        (p, (-1) ** sum(a > b for a, b in combinations(p, 2)))
        for p in permutations(range(n))
    ]

    def det(A, k=-1):
        return sum(s * prod(A[i][j] for i, j in enumerate(p) if j != k) for p, s in ps)

    spectra = set()
    for sub in combinations(list(product((-1, 1), repeat=n))[:-1], n - 1):
        A = ((1,) * n, *sub)
        d = det(A)
        if not d:
            continue
        x = sorted(abs(Q(det(A, k), d)) for k in range(n))
        if x[0]:
            spectra.add(tuple(map(str, x)))
    return sorted(spectra)


def cuts():
    H = walsh(16)
    panel = past(60, "batchdistance")["partial"][1]
    C = np.asarray(
        [
            [Q(a) * int(H[i, t]) + Q(b) * int(H[j, t]) for t in (0, 4, 8, 12)]
            for i, j, a, b in panel["P"]
        ]
    )
    assert C.tolist() == [[1] * 4, [1] * 4, [2, -2, -22, 22]]
    out = []
    for k in (1, 2, 3):
        left = [0, k]
        pairs = []
        values = []
        for i, j in [left, sorted(set(range(4)) - set(left))]:
            t = (1 - C[2, j]) / (C[2, i] - C[2, j])
            assert all(a * t + b * (1 - t) == 1 for a, b in C[:, [i, j]])
            pairs.append([4 * i, 4 * j, str(t), str(1 - t)])
            values.extend((t, 1 - t))
        out.append(
            [
                pairs,
                max(max(abs(t.numerator), t.denominator) for t in values),
                lcm(*(t.denominator for t in values)),
            ]
        )
    return out


def run():
    return {
        "mixed": pentagons(),
        "parts": rational(),
        "cramer": [cramer(n) for n in (3, 4)],
        "split": cuts(),
    }


if __name__ == "__main__":
    emit(run)
