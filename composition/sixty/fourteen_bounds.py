"""Dyadic Hall certificates and necessary incidence bounds for a damaged prefix."""

from functools import cache
from itertools import combinations
from math import comb

from .fourteen_faces import code, moment, read


def ceil_ratio(a, b):
    return -(-a // b)


@cache
def ball(n, k):
    return sum(comb(n, j) for j in range(k + 1))


def touching(n, i, k):
    return sum(comb(i, j) * ball(n - j, k) for j in range(i + 1))


def local(n):
    v = 1 << n
    d = n.bit_length()
    count = [0] * d
    price = [0] * d
    for h in range(d, n + 1):
        cap = v
        for a in range(h + 1):
            lower = n + 1 - (1 << h) + ball(h, a)
            if lower > 0:
                cap = min(cap, (n + 1) * ball(n, a) // lower)
        assert cap >= count[-1]
        count.append(cap)
        price.append(
            sum((count[j] - count[j - 1]) * ball(n - j, h - j) for j in range(d, h + 1))
        )
    return count, price


def certify(n):
    v = 1 << n
    seats = 1 << ((3**n).bit_length() - 1 - n)
    deficit = 3**n - v * seats
    d = n.bit_length()
    count, price = local(n)
    out = []
    for i in range(n):
        best = None
        threshold = None
        for k in range(d - 1, n + 1):
            global_cost = min(deficit, v * ball(n - d, k - d))
            for which in ("local", "global"):
                cand = []
                for j in (i, i + 1):
                    r = 1 << j
                    removed = price[k] * r if which == "local" else global_cost
                    cand.append(touching(n, j, k) - removed - seats * r)
                worst = min(cand)
                if threshold is None or worst > threshold:
                    threshold = worst
                    best = [k, which, *cand]
                if worst >= 0:
                    break
            if threshold >= 0:
                break
        out.append(best)
    return {
        "n": n,
        "seats": seats,
        "deficit": deficit,
        "intervals": out,
        "misses": [i for i, p in enumerate(out) if min(p[2:]) < 0],
        "local": count[d:],
    }


def overlaps(t):
    # Three simultaneous bounds. D is the number of used neighbours.
    v = 1 << 14
    u = 15 * t
    j, r = divmod(u, v)
    integral = ceil_ratio(v * j * (j - 1) + 2 * r * j, 4)
    spectral = ceil_ratio(112 * t * t - 7 * t * v, 2 * v)
    z = 112 * t % v
    lifted = ceil_ratio(84 * (112 * t * t - 7 * t * v) + z * (v - z), 2 * v * 84)
    return [integral, spectral, lifted]


def excess(t):
    return ceil_ratio(7 * max(overlaps(t)), 12)


def m4(m):
    return next(
        (t for t in range(m + 1) if 46 * m + 130 * t - excess(t) >= 313088), None
    )


def pressure():
    h = [0]
    for v in range(1, 17):
        h.append(max(h[v - x] + h[x] + x for x in range(1, v // 2 + 1)) if v > 1 else 0)
    possible = [v for v in range(2, 17) if 15 * v - 2 * h[v] <= 128]
    assert max(possible) == 10
    assert all(7 * h[i] <= 12 * (i - 1) for i in possible)
    assert h[8] == 12
    # A local attainment for the duplicate constant. The permitted endpoints in
    # the two transverse partitions are indexed to miss opposite partners.
    G = [1 << 14 ^ sum(3 << (2 * j) for j in range(3) if v >> j & 1) for v in range(8)]
    row = {v: i for i, v in enumerate(y for y in range(8) if not y.bit_count() % 2)}
    col = {v ^ 7: i for v, i in row.items()}
    J = []
    for v in range(8):
        if v in row:
            a = row[v]
            J.append(
                {a + 8 * b + 64 * t for b in range(8) for t in range(2) if b != a or t}
            )
        else:
            b = col[v]
            J.append(
                {
                    a + 8 * b + 64 * t
                    for a in range(8)
                    for t in range(2)
                    if a != b or not t
                }
            )
    edges = 0
    for i, j in combinations(range(8), 2):
        inc = (G[i] ^ G[j]).bit_count() == 2
        assert len(J[i] & J[j]) == 2 * inc
        edges += inc
    assert edges == 12 and len(set.union(*J)) == 96
    # Scalar limits when an axis is globally variable at every opposite word.
    assert all(excess(t + 1) - excess(t) <= 130 for t in range(3000))
    one = next(m for m in range(2300, 3000) if 176 * m - excess(m) >= 423590)
    # Charges per constant forward coordinate, with and without four-hulls.
    quad = []
    for q in (13, 14):
        first = next(
            t
            for t in range(2301)
            if 176 * t - excess(t) + 46 * (q * 4096 - (q - 4) * t) // (q - 5) >= 313088
        )
        quad.append([q, first])
    return {
        "contact": h,
        "sharp": G,
        "at_2300": overlaps(2300),
        "m4": [
            [m, m4(m)] for m in [2300, 2400, 2500, 3000, 3500, 4000, 5000, 6000, 6807]
        ],
        "one_axis": one,
        "quadratic": quad,
    }


def alignment():
    # Complete test on the 3-bit syndrome quotient. s is the secondary
    # syndrome. A candidate orientation is valid only on s != v.
    good = []
    for s in range(3):
        for v in range(8):
            if s == v:
                continue
            j = s ^ v
            for h in range(8):
                r = h ^ moment(j) ^ moment(s) ^ moment(v)
                indices, val = read(v, r)
                assert val == sum(code(s, h)[a] << i for i, a in enumerate(indices))
                good.append([s, v, h])
    # Is there any three-coordinate test for each slot if the fourth
    # syndrome is active? Permit the tested triple to depend on the target.
    tries = []
    for m in (3, 4):
        for v in range(8):
            valid = []
            for h in range(8):
                packet = [
                    code(s, h ^ moment(s ^ v) ^ moment(s) ^ moment(v))
                    for s in range(m)
                    if s != v
                ]
                constants = [i for i in range(6) if len({X[i] for X in packet}) == 1]
                good_axes = []
                for axes in combinations(constants, 3):
                    other = [
                        code(s, J ^ moment(s ^ v) ^ moment(s) ^ moment(v))
                        for s in range(m)
                        if s != v
                        for J in range(8)
                        if J != h
                    ]
                    if not any(
                        all(row[i] == packet[0][i] for i in axes) for row in other
                    ):
                        good_axes.append(axes)
                valid.append(len(good_axes))
            tries.append([m, v, valid])
    # Check the two possible affine types of a quartet by common functions.
    # An admissible test bit shared by slots I has to be constant along
    # the classes generated by every demanded equality of corrected labels.
    return {
        "checks": len(good),
        "alignments": tries,
        "quartets": [quartet(S) for S in combinations(range(8), 4)],
    }


def quartet(S):
    complement = sorted(set(range(8)) - set(S))
    blocks = []
    for v in range(8):
        blocks.append(
            [
                sum(
                    1 << (8 * i + (h ^ moment(s) ^ moment(v) ^ moment(s ^ v)))
                    for i, s in enumerate(S)
                    if s != v
                )
                for h in range(8)
            ]
        )

    def cells(*ids):
        A = [1 << i for i in range(32)]
        for i in ids:
            for d in blocks[i]:
                rest = [x for x in A if x & d]
                A = [x for x in A if not x & d] + [sum(rest)]
        return tuple(sorted(A))

    pairs = [cells(v, w) for v, w in combinations(complement, 2)]
    if not S[0] ^ S[1] ^ S[2] ^ S[3]:
        assert len(set(pairs)) == 1 and len(pairs[0]) == 4
        assert all(
            len(cells(*p, v)) == 1 for p in combinations(complement, 2) for v in S
        )
        assert all(
            len(cells(*p, v)) == 1 for p in combinations(S, 2) for v in complement
        )
        return [S, 4, 0]
    assert all(len(P) == 2 for P in pairs)
    # A two-cell partition forces a binary bit up to complementation.
    best = []
    for v in S:
        reachable = []
        for B in blocks[v]:
            candidates = [i for i, (a, b) in enumerate(pairs) if not a & B or not b & B]
            legal = 0
            for u in combinations(candidates, 3):
                test = (1 << 32) - 1
                for i in u:
                    a, b = pairs[i]
                    test &= a if a & B else b
                if all(not test & d for d in blocks[v] if d != B):
                    legal += 1
            reachable.append(legal)
        best.append(max(reachable))
    assert not any(best)
    return [S, 2, max(best)]


def run():
    data = [certify(n) for n in range(1, 24)]
    assert not any(d["misses"] for d in data[:-1])
    return {"hall": data, "pressure": pressure(), "alignment": alignment()}
