"""Integral three-turn price without a hypothesis on either cycle."""

from collections import Counter
from itertools import product

from ..fortyseven.common import past
from ..sixty.choicesbase import emit


def rank(rows):
    pivots = {}
    for v in rows:
        while v:
            lead = v & -v
            if lead not in pivots:
                pivots[lead] = v
                break
            v ^= pivots[lead]
    return len(pivots)


def binary(d):
    # Three matching matrices in column form.
    return [
        [(1 << (i ^ j)) | (((d >> (4 * (j - 1) + i)) & 1) << i) for i in range(4)]
        for j in (1, 2, 3)
    ]


def flatten(A, B, C):
    return (
        [b << 4 | c << 8 for b, c in zip(A, B, strict=True)]
        + [b | c << 8 for b, c in zip(A, C, strict=True)]
        + [b | c << 4 for b, c in zip(B, C, strict=True)]
    )


def matrix(d):
    # Signs matter even though we are studying the first binary layer.
    R = [[0] * 12 for _ in range(12)]
    for s, (k, l) in enumerate(((0, 1), (0, 2), (1, 2))):
        for i in range(4):
            j = i ^ (s + 1)
            M = (-1 if i > j else 1) * (-1 if s == 1 and i & 1 else 1)
            b = d >> (4 * s + i) & 1
            R[4 * k + i][4 * l + j] = M
            R[4 * l + i][4 * k + j] = -M
            R[4 * k + i][4 * l + i] = b
            R[4 * l + i][4 * k + i] = -b
    return R


def kernel(A):
    piv = {}
    null = []
    for i, row in enumerate(A):
        v = sum((a & 1) << j for j, a in enumerate(row))
        g = 1 << i
        while v:
            bit = v & -v
            if bit not in piv:
                piv[bit] = (v, g)
                break
            c, d = piv[bit]
            v ^= c
            g ^= d
        else:
            null.append([j for j in range(len(A)) if g >> j & 1])
    return null


def first(d):
    R = matrix(d)
    K = kernel(R)
    n = len(K)
    W = [[sum(R[i][j] for i in I for j in J) for J in K] for I in K]
    assert all(v % 2 == 0 for row in W for v in row)
    W = [[v // 2 for v in row] for row in W]
    q = sum(
        sum(W[i][j] for i in range(n) for j in range(n) if (v >> i) & (v >> j) & 1) % 2
        for v in range(1 << n)
    )
    polar = rank(
        sum(((a + W[j][i]) & 1) << j for j, a in enumerate(row))
        for i, row in enumerate(W)
    )
    return W, K, q, polar


def lifts(W, K):
    n = len(K)
    z = sum(
        (v & 1) << (i * n + j) for i, row in enumerate(W) for j, v in enumerate(row)
    )
    span = {z}
    for lo, hi in ((0, 1), (0, 2), (1, 2)):
        for t in range(4):
            p, r = 4 * lo + t, 4 * hi + t
            add = sum(
                (int(p in I and r in J) ^ int(p in J and r in I)) << (a * n + b)
                for a, I in enumerate(K)
                for b, J in enumerate(K)
            )
            span |= {x ^ add for x in span}
    return sorted(
        Counter(
            rank((v >> (i * n)) & ((1 << n) - 1) for i in range(n)) for v in span
        ).items()
    )


def project(d):
    def apply(M, u):
        y = 0
        for i, v in enumerate(M):
            if (u >> i) & 1:
                y ^= v
        return y

    a, b, c = binary(d)
    totals = [
        rank([apply([a[i], b[i], c[i]], v) for i in range(4)]) for v in range(1, 8)
    ]
    assert 4 in totals
    base = [16, 32]
    groups = {t: [] for t in range(256)}
    for u in range(16):
        x, y, z = apply(a, u), apply(b, u), apply(c, u)
        z ^= x ^ y
        if rank((x, y, z)) <= 1:
            base.append(u)
        for i, j in product(range(2), repeat=2):
            key = (x ^ i * z) + 16 * (y ^ j * z)
            groups[key].append(u + 64 + 16 * i + 32 * j)
    histogram = sorted(
        Counter(rank([*base, *group]) for group in groups.values()).items()
    )
    assert histogram[-1][0] < 7
    return [d, totals, base, histogram]


def controls():
    from ..sixty.lieproducts import P

    prime = past(60, "lieproducts")["public"]["example"]
    lower = past(60, "lienine")["example"]
    out = []
    for cert, terms in [(prime, prime["integral_three"]), (lower, lower["terms"])]:
        J, K = [P[tuple(key)] for key in cert["axes"]]
        for M, row in zip([J, K, -J @ K], terms["read"], strict=True):
            for a, b in product(range(8), repeat=2):
                v = sum(
                    x[a] * y[b] * l
                    for x, y, l in zip(
                        terms["x"], terms["y"], row["terms"], strict=True
                    )
                )
                if a == b:
                    v += row["coordinate_terms"][a]
                assert v == int(M[a, b]) * row["divisor"]
        out.append([len(terms["x"]), [r["divisor"] for r in terms["read"]]])
    return out


def run():
    ranks = Counter()
    first_cuts = Counter()
    special = []
    carry = []
    for d in range(4096):
        r = rank(flatten(*binary(d)))
        ranks[r] += 1
        if r >= 10:
            continue
        W, K, q, polar = first(d)
        assert len(K) == 12 - r
        first_cuts[r, polar, q] += 1
        if r == 8 and (polar, q) not in [(0, 8), (2, 4)]:
            # At rank <=1 the quadratic is zero or a product of two linear forms.
            assert q and (polar, q) not in [(0, 8), (2, 4)]
            continue
        H = lifts(W, K)
        assert r + H[0][0] == 9
        carry.append([d, H])
        if r == 8:
            special.append(project(d))
        else:
            assert d == 4095
    assert len(special) == 13 and all(sum(v[1]) >= 20 for v in special)
    return {
        "ranks": sorted(ranks.items()),
        "polar": sorted(first_cuts.items()),
        "survivors": special,
        "carry": carry,
        "control": controls(),
    }


if __name__ == "__main__":
    emit(run)
