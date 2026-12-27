"""Joint takeover, and survival or loss of each upgraded Fox reading."""

from functools import cache
from itertools import combinations, pairwise, product

from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ..fiftyfour._takeover import (
    bank,
    decimal,
    dot,
    order,
    primitive,
    tops,
    upper,
    vertices,
)
from ..fiftyfour.gainchoice import at, curve
from ..fiftythree.foxfaces import formula
from ..fortyseven.common import past

ROWS = (15, 23, 26, 35)


@cache
def both(a, b):
    # Split the mandatory top polygons by equality of the two raw magnitudes.
    # Their derivatives have the same normalized addition on either side.
    A = bank()[1]
    pool = set(vertices(1))
    for sign in (-1, 1):
        h = tuple(x + sign * y for x, y in zip(A[a], A[b], strict=True))
        assert any(h)
        for *_, P in tops():
            for j, u in enumerate(P):
                v = P[j - 1]
                x, y = dot(h, u), dot(h, v)
                if x * y < 0:
                    pool.add(
                        primitive(
                            tuple(
                                abs(x) * r + abs(y) * s
                                for r, s in zip(v, u, strict=True)
                            )
                        )
                    )
    return sorted(pool)


def joint(a, b, side, tie):
    K, A, _ = bank()
    V = both(a, b)
    idx = [
        i for i, u in enumerate(V) if not tie or abs(dot(A[a], u)) == abs(dot(A[b], u))
    ]
    L = [
        (
            Q(max(0, (u[1] - u[2]) * side) * (-K[8][0]), order(u, 1)),
            Q(min(abs(dot(A[a], u)), abs(dot(A[b], u))), order(u, 1)),
        )
        for u in V
    ]
    E = upper([L[i] for i in idx])
    out = []
    for t, j in E:
        i = idx[j]
        m, h = L[i]
        assert all(m * t + h >= L[d][0] * t + L[d][1] for d in idx)
        out.append((t, i, m, h))
    assert out[-1][2] == max(L[i][0] for i in idx)
    return out


def segment(k, r, side, t, w, i, j):
    # Changes of the original order k or visibility occur at a signed
    # crossing with one of the four possible affine numerators.
    K, A, _ = bank()
    u, v = [vertices(k)[z] for z in (i, j)]
    scale = -K[8][0] * side * t
    cuts = {Q(0), Q(1)}
    for f, a, b, c in product(K + A, (-1, 1), (0, 1), (-1, 1)):
        x, y = [
            a * dot(A[r], z) + b * scale * (z[1] - z[2]) - w * c * dot(f, z)
            for z in (u, v)
        ]
        if x * y < 0:
            cuts.add(x / (x - y))
    flags = set()
    for q in (cuts - {0, 1}) | {(a + b) / 2 for a, b in pairwise(sorted(cuts))}:
        z = tuple(
            a * (q.denominator - q.numerator) + b * q.numerator
            for a, b in zip(u, v, strict=True)
        )
        den = order(z, k)
        n = abs(dot(A[r], z)) + max(0, scale * (z[1] - z[2]))
        assert n <= w * den
        flags.add(n == w * den)
        if k == 4 and n == w * den:
            assert sum(abs(dot(f, z)) > den for f in K) == 3
            assert all(abs(dot(f, z)) < den for f in A)
    assert len(flags) == 1
    return int(flags.pop())


def single(k, r, side):
    K, A, _ = bank()
    V = vertices(k)
    W = [
        (
            Q(max(0, (u[1] - u[2]) * side) * (-K[8][0]), order(u, k)),
            Q(abs(dot(A[r], u)), order(u, k)),
        )
        for u in V
    ]
    C = curve(r, k, "plus" if side == 1 else "minus")
    out = []
    for z, (t, i, m, h) in enumerate(C):
        w = m * t + h
        ties = {d for d, (a, b) in enumerate(W) if a * t + b == w}
        assert W[i] == (m, h) and all(a * t + b <= w for a, b in W)
        assert ties == ({i, C[z - 1][1]} if z else {i})
        if k == 4:
            u = V[i]
            p = order(u, k)
            assert sum(abs(dot(f, u)) > p for f in K) == 3 and all(
                abs(dot(f, u)) < p for j, f in enumerate(A) if j != 1
            )
        seg = segment(k, r, side, t, w, i, C[z - 1][1]) if z else None
        out.append([decimal(t), i, decimal(1 / w), seg])
    assert C[-1][2] == max(m for m, h in W)
    return out


def loss(a, b, p, purchase, bank_id):
    # Construct a surviving tight contact when both fourth bounds bind.
    # The other upgrade must be lost at the tested point if high there.
    K, A, B = bank()
    base = {j for j in range(36) if B[bank_id] >> j & 1}
    n = high = hit = 0
    for side in ("plus", "minus"):
        for t in (0, 100, 300, 1200):
            ma, i, *_ = at(curve(a, 4, side), t)
            mb = at(curve(b, 4, side), t)[0]
            ga, gb = 1 / (p * ma), 1 / (p * mb)
            assert min(ga, gb) > 1
            u = vertices(4)[i]
            extra = -K[8][0] * t * max(0, (u[1] - u[2]) * (1 if side == "plus" else -1))
            den = order(u, 4)
            large = gb * (abs(dot(A[b], u)) + extra) > den
            high += int(large)
            for x, y in combinations(purchase, 2):
                live = set(purchase) - {x, y}
                if a not in live:
                    continue
                O = base | live
                can = not (1 in O and abs(dot(A[1], u)) > den or b in live and large)
                for scale in [Q(999, 1000), Q(1), Q(1001, 1000)]:
                    H = [abs(dot(f, u)) for f in K]
                    H.extend(
                        (ga if j == a else gb) * scale * (abs(dot(A[j], u)) + extra)
                        if j in {a, b} and j in live
                        else abs(dot(A[j], u))
                        for j in O
                    )
                    H.sort(reverse=True)
                    assert H[0] == den * scale / p
                    if scale == 1:
                        assert (H[4] == den) == can
                        hit += int(can)
                    assert H[4] >= den
                    n += 1
                if b not in live and 1 not in O:
                    assert can
    return [n, high, hit]


def purchase():
    K, A, B = bank()
    old = past(53, "fox")
    out = []
    for face in past(53, "foxfaces")["active"]:
        j = face["level"]
        p = Q(old["levels"][j][0])
        u = tuple(Z(z) for z in face["point"])
        h = p * order(u, 1)
        assert sum(abs(dot(f, u)) > h for f in K) == 4
        M = {i for i, f in enumerate(A) if abs(dot(f, u)) > h}
        assert sorted(M) == face["higher"]
        forced = {}
        for ban, i, n, core, _, plan in old["bans"]:
            if i != j:
                continue
            r, f, _, v = formula(set(ban))
            L = M - set(ban)
            assert (
                i == r
                and v == n
                and f >= L
                and len(L) == 2
                and set(ROWS) >= L
                and L <= set(plan)
                and sorted(f) == core
            )
            assert any(all(not mask >> a & 1 for a in M) for mask in B)
            a, b = sorted(L)
            p0 = forced.setdefault((a, b), [0, 0, plan])
            p0[0] += 1
            p0[1] += n
        cut = next(i for i, v in enumerate(B) if not v & 2)
        for (a, b), (m, n, plan) in sorted(forced.items()):
            out.append(
                [j, [a, b], m, n, loss(a, b, p, plan, cut), loss(b, a, p, plan, cut)]
            )
    assert sum(r[2] for r in out) == 667 and sum(r[3] for r in out) == 2588383
    return out


def prior():
    # Both gains compulsory. Choose which row bears an added derivative.
    def pay(i, j, side):
        return 1 / (100 * max(at(curve(i, 4, side), 100)[0], at(curve(j), 0)[0]))

    p = Q(past(53, "fox")["levels"][100][0])
    S = [[pay(i, j, s) for i, j in [(15, 26), (26, 15)]] for s in ("plus", "minus")]
    assert max(map(max, S)) < p
    (a, b), (c, d) = S
    assert a > b and d > c
    return {
        "scores": [[decimal(v) for v in row] for row in S],
        "threshold": decimal((d - c) / (a - b + d - c)),
    }


def run(times, inputs):
    S = []
    for k, r in product((1, 4), ROWS):
        for side in (1, -1):
            C = single(k, r, side)
            if side == 1:
                old = past(54, "takeover")["D" if k == 1 else "P"]["rows"][r]["events"]
                assert all(
                    [i, t, d] == ev[:3] and (s is None or s == ev[4][0][0])
                    for (t, i, d, s), ev in zip(C, old, strict=True)
                )
            S.append([k, r, side, C])
    for r in ROWS:
        C, D = (curve(r, 4, s) for s in ("plus", "minus"))
        T = sorted({t for t, *_ in C + D})
        assert all(at(C, t)[0] < at(D, t)[0] for t in T[1:]) and C[-1][2] < D[-1][2]
    J = []
    for a, b in combinations(ROWS, 2):
        paths = []
        for tie in (0, 1):
            C, D = [joint(a, b, s, tie) for s in (1, -1)]

            def label(cur):
                return [[decimal(t), j, decimal(1 / (t * m + h))] for t, j, m, h in cur]

            g = 1 / min(at(C, 100)[0], at(D, 100)[0])
            paths.append([label(C), label(D), decimal(max(1, g))])
        tiepoints = [
            j
            for j, u in enumerate(both(a, b))
            if abs(dot(bank()[1][a], u)) == abs(dot(bank()[1][b], u))
        ]
        J.append([[a, b], len(both(a, b)), tiepoints, *paths])
    return {"single": S, "pair": J, "bans": purchase(), "decision": prior()}
