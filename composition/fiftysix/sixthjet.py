"""The local pilot family on ambiguous phases and a derivative measurement."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from math import lcm

from ..fiftyfive.pairedstrips import HI, LO, coupling, proofpi, turns

DIGIT = {"E": 1, "N": -1, "D": 0}
DX = {"E": 1, "N": 0, "D": -1}
CLOCKS = ((1, -1), (1, 1, -1))
K = (8 + 4 * LO**2, 8 + 4 * HI**2)
C = (K[0] * (1 + LO / 2) - HI**3 / 12, K[1] * (1 + HI / 2) - LO**3 / 12)
UNIT = (K[0] * LO / 2 - HI**3 / 12, K[1] * HI / 2 - LO**3 / 12)


def pair(r):
    L = "E" * (1 + r) + "ND" * r
    R = "D" * (1 + r) + "NE" * r
    u, v = "EN", "ND"
    return L + u + R + u + L + v + R + v, L + u + R + v + L + v + R + u


def digit_readings(w, slope):
    ps = [Q(slope) ** j for j in range(len(w))]
    values = []
    for z in turns(w):
        a, b = [sum(t**k * DIGIT[d] ** k for t, d in zip(ps, z)) for k in (1, 2)]
        values.append((a, b))
    return values


def neutral(w):
    # Fourth coefficient modulo a common constant, in basis (c,1).
    x = y = z = q = 0
    for i, d in enumerate(map(DIGIT.get, w)):
        z += 2 * i * d + 3 * x
        q += d * (2 * y + x * x)
        y += 2 * x * d
        x += d
    return z, q


def wave(w, signs, origin):
    return tuple(
        DX[w[j % len(w)]] * signs[(origin + j) % len(signs)]
        for j in range(lcm(len(signs), len(w)))
    )


def profile(powers):
    total = 0
    bag = []
    U = V = P = T = 0
    for p in powers:
        bag.append((total, p))
        y = Q(2) ** (3 * total - p)
        P += U * y
        T += V * y
        U += Q(2) ** (2 * total - p)
        V += Q(2) ** (2 * total)
        total += p
    return total, U, V, tuple(sorted(bag)), P, T


def gap(a, b):
    x, y = a, b
    lo = min(x * z for z in C) - max(y * z for z in K)
    hi = max(x * z for z in C) - min(y * z for z in K)
    assert lo > 0 or hi < 0
    return min(abs(lo), abs(hi))


def edges(w, v, clock):
    left, right = (
        [profile(p) for j in range(len(clock)) for p in turns(wave(x, clock, j))]
        for x in (w, v)
    )
    remain = []
    third = []
    sixth = []
    for (i, L), (j, R) in product(enumerate(left), enumerate(right)):
        if L[0] != R[0]:
            continue
        if L[:3] != R[:3]:
            third.append(gap(L[1] - R[1], L[2] - R[2]))
            continue
        assert L[3] == R[3]
        sixth.append(gap(L[4] - R[4], L[5] - R[5]))
        remain.append([i, j, str(L[4] - R[4]), str(L[5] - R[5])])
    return {
        "phases": len(left),
        "same_multiplier": len(third) + len(sixth),
        "third_differences": len(third),
        "sixth": remain,
        "distinct_cubic_classes": [
            len({r[:3] for r in data}) for data in (left, right)
        ],
        "lower_millionths": [
            int(min(x) * 10**6) if x else None for x in (third, sixth)
        ],
    }


def fixed(w, v):
    counts = []
    for a in (Q(1, 2), Q(2), Q(3, 2)):
        A, B = (digit_readings(z, a) for z in (w, v))
        assert not set(A) & set(B)
        counts.append(
            [
                str(a),
                sum(x[0] == y[0] for x, y in product(A, B)),
                Counter(x[0] for x in A) == Counter(x[0] for x in B),
            ]
        )
    A, B = [sorted(set(map(neutral, turns(z)))) for z in (w, v)]
    for x, y in product(A, B):
        assert ((x[0] - y[0]) * UNIT[0] + x[1] - y[1]) * (
            (x[0] - y[0]) * UNIT[1] + x[1] - y[1]
        ) > 0
    return {"words": [w, v], "quadratic": counts, "neutral": [A, B]}


def fibre(n, clocks):
    groups = defaultdict(set)
    for t in product("END", repeat=n):
        if len({t.count(i) for i in "END"}) != 1:
            continue
        w = "".join(t)
        for q in product(*(range(len(c)) for c in clocks)):
            groups[tuple(wave(w, c, i) for c, i in zip(clocks, q))].add(w)
    return sorted(Counter(map(len, groups.values())).items())


def invert(w, clocks):
    ps = [wave(w, c, 0) for c in clocks]
    possibilities = []
    for p, c in zip(ps, clocks):
        letters = {x: k for k, x in DX.items()}
        group = []
        for i in range(len(c)):
            z = "".join(letters[j * c[(i + k) % len(c)]] for k, j in enumerate(p))[
                : len(w)
            ]
            if (
                set(z) == set("END")
                and len(set(Counter(z).values())) == 1
                and wave(z, c, i) == p
            ):
                group.append(z)
        possibilities.append(group)
    return [w, ps, possibilities, sorted(set.intersection(*map(set, possibilities)))]


def run(times, inputs):
    proofpi()
    old = []
    for kind in ("short", "ordinary"):
        w, v = [coupling(i, kind) for i in range(2)]
        old.append(
            [
                w,
                v,
                int(
                    10**6
                    * min(
                        gap(l[1] - r[1], l[2] - r[2])
                        for l, r in product(
                            map(profile, turns(w)), map(profile, turns(v))
                        )
                    )
                ),
            ]
        )
    return {
        "older": old,
        "fixed": [fixed(*pair(0)), fixed(*[w[::-1] for w in pair(0)])],
        "wave": [[r, [edges(*pair(r), clock) for clock in CLOCKS]] for r in range(3)],
        "catalogues": [
            [n, [fibre(n, c) for c in ((CLOCKS[0],), (CLOCKS[1],), CLOCKS)]]
            for n in (3, 6)
        ],
        "examples": [
            invert(w, CLOCKS) for w in ("END", "EENDDN", "EEDDNN", "EEEDDDNNN")
        ],
    }
