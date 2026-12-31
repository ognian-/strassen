"""Common degree flags, all omission sizes, and the scaled-chart pole tests."""

from collections import Counter
from itertools import combinations, combinations_with_replacement

from .addressjets import old

GOALS = {5: "aaeeee", 6: "aayy", 7: "aarryyyy", 9: "aall", 11: "dduuuuuuuuyy"}
PRIORITIES = ("udylera", "yudlera")


def key(w, order):
    return tuple([len(w)] + [w.count(x) for x in order])


def words(pool, k):
    return Counter(
        "".join(sorted("".join(U))) for U in combinations_with_replacement(pool, k)
    )


def allows(order, actual, needed):
    # Every genuinely new pivot must consume a distinct duplicate or lower row.
    missing = sorted((key(x, order) for x in needed if x not in actual), reverse=True)
    spare = sorted(
        (key(x, order) for x, n in actual.items() for _ in range(n - 1)), reverse=True
    )
    return len(missing) <= len(spare) and all(t < g for t, g in zip(missing, spare))


def join(old, labels):
    pool = ["", *PRIORITIES[0], *old]
    P = words(pool, 2)
    T = words(pool, 3)
    records = []
    for d in range(1, min(5, len(labels)) + 1):
        possible = [{} for _ in PRIORITIES]
        for z in combinations(labels, d):
            need = {"".join(sorted(x + y)) for x in z for y in pool}
            for i, order in enumerate(PRIORITIES):
                if not allows(order, P, z):
                    continue
                for omit in combinations(GOALS, d):
                    if allows(
                        order, T, need | {w for j, w in GOALS.items() if j not in omit}
                    ):
                        possible[i].setdefault(
                            (tuple(sorted(map(len, z))), omit), []
                        ).append(z)
        common = sorted(set(possible[0]) & set(possible[1]))
        records.append(
            [
                d,
                len(possible[0]),
                len(possible[1]),
                len(common),
                sum(len(possible[0][q]) * len(possible[1][q]) for q in common),
                [[s, h] for s, h in common],
            ]
        )
    return records


def flags():
    z = old(55, "coflags")["cubic"]["degree15"]
    R = []
    for i, free, labels, vol, W in old(58, "calibrations_algebra")["marks"]:
        x, y = z[i]
        assert x == y
        U = [w for w in x if len(w) < 15]
        cutoff = 2**7 * 3**10 * (5 if 1 <= i <= 5 else 3) // 3
        if not W:
            R.append([i, cutoff, vol, []])
            continue
        tests = join(U, labels)
        for d, u, v, n, m, F in tests[:2]:
            priced = {
                (tuple(sorted(map(len, z))), tuple(h))
                for z, B in W
                if len(z) == d
                for h, a, b in B
                if b <= cutoff
            }
            F[:] = [[s, h] for s, h in F if (s, h) in priced]
        R.append([i, cutoff, vol, tests])
    return R


def scales():
    # Orders in t of (a0^2-1) Y^k (u0*d0)^m, multiplied by the common denominator.
    data = []
    for k, m, den, beta in [(4, 8, 3, 1), (9, 48, 2, 1), (5, 12, 4, 1)]:
        I = 2 * den - k * beta
        II = den - k * den // 2
        U = (-2 + k) * den * 4 - m * den
        assert I > II and 4 * I > U
        data.append([k, m, den, I, II, U])
    # If e*d divides the numerator N, equality b=3 would force a linear factor of un+c ed.
    assert [b for b in range(4) if 4 * b >= 12] == [3]
    # Exceptional type II at S nonzero. After the sign restriction,
    # the remaining order deficit at u=0 is exactly one.
    assert [b for b in range(4) if 4 * b + 1 >= 12] == [3]
    assert [m for m in (0, 1) if 2 + m + 9 >= 12] == [1] and 2 + 1 + 12 < 16
    return data


def run(times=None, inputs=None):
    return {"flags": flags(), "scales": scales()}
