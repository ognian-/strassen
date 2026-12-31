"""One shared reply error, four dates and partial replacement of an outsider."""

from collections import Counter
from fractions import Fraction
from itertools import product

from ..fiftyeight.choiceswalsh import Prices, past, roots
from ..fiftyfive.stalerows import groups
from ..fiftynine.turnthree import serve
from ..fiftyseven.choiceslists import native
from .choicesbase import emit

G = [g for g in range(16) if g.bit_count() in (2, 3)]


def hull(D, n):
    """Lower envelope, recording one list at each vertex."""
    lines = []
    for a, r, z in sorted(D):
        if lines and lines[-1][1] <= r:
            continue
        while len(lines) >= 2:
            (h, t, _), (i, s, _) = lines[-2:]
            if (s - r) * (i - h) < (t - s) * (a - i):
                break
            lines.pop()
        lines.append([a, r, z])
    return [
        [
            a,
            r,
            z,
            None
            if not j
            else str(Fraction(lines[j - 1][1] - r, n * (a - lines[j - 1][0]))),
        ]
        for j, (a, r, z) in enumerate(lines)
    ]


def old():
    P = Prices()
    tests = [
        (u, x, a, -1, 0, d)
        for u in [True, False]
        for (x, a), d in P.previous(u).items()
    ]
    order, _ = P.batch(tests)
    truth = {
        tests[j][:3]: v
        for j, v in zip(order, past(57, "choiceslists")["truth"], strict=True)
    }
    return P, truth, [P.previous(i) for i in [False, True]]


def certificate(P):
    """Extra truthful and robust root tests when the final answer includes the refreshed ORs."""
    # The additional roots allow one public and one outsider group to disagree
    # concurrently. A count of two or more is given away as verified here.
    req = {}
    keys = {}
    for j in range(4):
        for z in product(range(3), repeat=4):
            single = sum(1 << i for i, c in enumerate(z) if c == 1)
            if not single or sum(z) > 7:
                continue
            for k in range(4):
                if k == j:
                    continue
                scope = (1 << j) | (1 << k)
                v = scope & single
                if not v:
                    continue
                mistakes = scope & sum(1 << i for i, c in enumerate(z) if c < 2)
                for g in G:
                    X = [
                        a
                        for a in G
                        if not (a ^ g) & ~mistakes and ((a ^ g) & v).bit_count() <= 1
                    ]
                    U = [a for a in X if not (a ^ g) & v]
                    if set(X) == set(U):
                        continue
                    key = (sum(1 << a for a in X), sum(1 << a for a in U), v)
                    req.setdefault(key, len(req))
                    keys.setdefault((j, z, scope), set()).add(req[key])
    hard = []
    for row in past(58, "choicespost")["lower"]:
        (j, k, g, a), r, L = row[:3]
        assert a == 0 and r == 120 and L == 11
        V = [v for v in G if ((v ^ g) & (1 << j)) == 0 and (v ^ g).bit_count() <= 1]
        key = (
            sum(1 << i for i in V),
            sum(1 << i for i in V if not (i >> k & 1)),
            1 << k,
        )
        hard.append(req.setdefault(key, len(req)))
    jobs = []
    for x, u, single in req:
        rows = [
            (w, b + 2 * (groups(w) & single), groups(w))
            for w, b, m in P.words
            if x >> groups(w) & 1
        ]
        codes = sorted({b for w, b, q in rows})
        assert len(rows) <= 192
        for bonus in (-1, 0):
            jobs.append(
                "\n".join(
                    [
                        f"{bonus} {len(rows)} {len(codes)} 1",
                        *(f"{w} {1 << codes.index(b)}" for w, b, q in rows),
                        " ".join(str(q) for w, b, q in rows),
                        f"{x} {u} 0 14",
                    ]
                )
            )
    prices = next(native(["\n".join(jobs) + "\n"]))
    assert len(prices) == 2 * len(req) and min(prices) > 0
    assert all(prices[2 * i] >= 10 and prices[2 * i + 1] == 11 for i in hard)
    depth = {
        key: tuple(max(prices[2 * i + b] for i in ids) for b in (0, 1))
        for key, ids in keys.items()
    }
    return depth, [
        [x, u, s, *prices[2 * i : 2 * i + 2]] for i, (x, u, s) in enumerate(req)
    ]


def still_possible(P, j, mask):
    """Lower test on the truthful path g, retaining other clients' lie rights."""
    from functools import cache

    mate = mask == 1 << (j ^ 1)
    if mate:
        g = (1 << (j ^ 1)) + (1 << (j ^ 2))
        legal = {v for v in G if ((v ^ g) & ~(1 << j)).bit_count() <= 1}
    else:
        g = 15 ^ (1 << j)
        legal = {g, *(g ^ (1 << i) for i in range(4) if j != i)}
    words = [
        (w, b + 2 * (groups(w) & mask), groups(w))
        for w, b, q in P.words
        if groups(w) in legal
    ]
    x = (1 << len(words)) - 1
    u = v = 0
    answers = {}
    for i, (_, a, h) in enumerate(words):
        answers[a] = answers.get(a, 0) | (1 << i)
        if not (h ^ g) & mask:
            u |= 1 << i
        if h == g or (mate and (h ^ g) == 1 << j):
            v |= 1 << i
    questions = [
        sum(((w >> q) & 1) << i for i, (w, _, _) in enumerate(words)) for q in range(12)
    ]

    @cache
    def fits(x, u, v, t):
        if not v or any(x & a == x for a in answers.values()):
            return True
        if t == 0:
            return False
        return any(
            fits((x & m) | u, u & m, v & m, t - 1)
            and fits((x & ~m) | u, u & ~m, v & ~m, t - 1)
            for m in questions
            if x & m and x & ~m
        )

    lower = 9 if mate else 8 if mask.bit_count() == 3 else 7
    assert not fits(x, u, v, lower - 1)
    result = [
        j,
        mask,
        g,
        len(words),
        u.bit_count(),
        v.bit_count(),
        lower,
        fits.cache_info().currsize,
    ]
    fits.cache_clear()
    return result


def services(truth, costs, unit, exposed, j, z, extra, preserved):
    """One block of m equal outsiders, reserving the lie for the final block."""
    first = 1 << j
    K = [first | 1 << i for i in range(4) if j != i]
    normal = tuple(min(t, 2) for t in z)

    def depth(S):
        R = roots(S, tuple(c if S >> j & 1 else 0 for j, c in enumerate(z)), exposed)
        t = max(truth[unit, *x] for x in R)
        l = max(costs[unit][x] for x in R)
        if extra is not None:
            for k in K:
                if k & S == k:
                    a, b = extra.get((j, normal, k), (0, 0))
                    t = max(a, t)
                    l = max(b, l)
            # Fixed hard opposite certificate of LVIII. Additional arbitrary
            # writes at j are constant on the same population.
            if S == 15 and sum(z) - z[j] == 1 and any(z[j ^ i] for i in (2, 3)):
                t, l = max(t, 10), max(l, 11)
        return t, l

    A = depth(first)[0]
    S = {s: depth(s) for s in range(1, 16) if first & s}
    U = 0
    for g in G:
        x = 1 << g
        for i, c in enumerate(z):
            bit = g ^ (1 << i)
            if (not c or (exposed and c == 1)) and bit in G:
                x |= 1 << bit
        U = max(U, truth[unit, x, 1 << g])

    if extra is not None:
        mask = sum(1 << i for i, t in enumerate(z) if t == 1)
        if (
            z[j] >= 2 and sum(z) == z[j] + mask.bit_count() and mask != 1 << (j ^ 1)
        ) or (sum(z) == 1 and mask == 1 << (j ^ 1)):
            U = max(U, preserved.get((j, mask), 0))
            t, l = S[15]
            S[15] = max(U, t), max(U, l)

    def raw(n, last):
        v = S[15][int(last)]
        for i in range(1, n):
            v = max(
                U + v,
                max(
                    t
                    + min(S[k][0] * (i - 1) + S[k][int(last)] for k in K if k & s == k)
                    for s, (t, w) in S.items()
                    if s != first
                ),
            )
        return v

    T, L = S[15]
    B = raw(2, False)
    C = raw(2, True)
    D = raw(3, True)
    bills = (
        A + C,
        A + T + L,
        A + D,
        A + B + L,
        A + T + C,
        A + max(B + L, T + C),
        A + 2 * T + L,
    )

    # Lower affine envelopes per constant block of m dates:
    #     intercept + h*(m-1).
    def intercept(h, last):
        v = S[15][int(last)]
        best = v if U >= h else 0
        for scope, (first_t, _) in S.items():
            if scope == first:
                continue
            late = [S[k] for k in K if k & scope == k]
            if min(t for t, l in late) >= h:
                best = max(best, first_t + min(r[int(last)] for r in late) - h)
        return min(v, best)

    if unit:
        thresholds = [4, 4, 3, 3] if exposed else [4, 3]
        h = thresholds[sum(z)] if sum(z) < len(thresholds) else 2
        q = intercept(h, False)
        last = intercept(h, True)
        assert q >= h
        assert A == 2 and last >= (5 if not sum(z) else 3 if h == 2 else 4)
    elif (
        extra is not None
        and z[j] >= 2
        and sum(z) == z[j] + 1
        and (z[j ^ 2] or z[j ^ 3])
    ):
        assert (A, T, L) == (4, 10, 11)
        assert (intercept(7, False), intercept(7, True)) == (10, 11)
        assert (intercept(8, False), intercept(8, True)) == (8, 9)
        return [A, U, T, L, B, C, D], bills, [-1, 8, 7]
    else:
        h = max(
            w for w in range(11) if intercept(w, False) == T and intercept(w, True) == L
        )
        q, last = T, L
    return [A, U, T, L, B, C, D], bills, [A + last, h, q]


def strategies():
    """Check the truthful prices and every lie position on the new policies."""
    hist = Counter()
    for x in range(64):
        v = int(bool(x & 12)) + 2 * bool(x & 48)
        goal = (x & 1) == (x >> 1 & 1) and v != 3
        for p in (v, v ^ 1, v ^ 2):
            for lie in range(-1, 13):
                a, t, k = serve(x, False, None, p, lie)
                if lie > t:
                    continue
                assert a == goal and t <= 12
                if k >= 0:
                    assert v ^ p == 1 << k
                if lie < 0 and t > 8:
                    assert k == 1 and p == 3 and t <= 10
                hist["ordered", lie >= 0, t] += 1
        for lie in range(-3, 10):
            # -3 none, -2,-1 first or second exposure, positive raw.
            if lie == 0:
                continue
            g = v ^ (1 << (lie + 2)) if lie in (-2, -1) else v
            a, t = half(x, g, lie)
            assert a == goal and t <= 8 and (lie != -3 or t <= 6)
            if lie <= t:
                hist["both", lie != -3, t] += 1
    return [[*k, v] for k, v in sorted(hist.items())]


def half(x, g, lie):
    """One selected half with two exposed bits. No use of posting."""
    t = 0

    def raw(i):
        nonlocal t
        t += 1
        return (x >> i & 1) ^ (t == lie)

    def read(i):
        return raw(2 + 2 * i) | raw(3 + 2 * i)

    a, b = raw(0), raw(1)
    if a != b:
        for i, c in enumerate((a, b)):
            if raw(i) != c:
                return raw(i) != c and g != 3, t
        return False, t
    if g != 3:
        if read(int(bool(g & 1))):
            return g == 0 or not read(int(bool(g & 1))), t
        for i in range(2):
            if raw(i) != a:
                return raw(i) == a, t
        return True, t
    for i in range(2):
        if not read(i):
            return not read(i), t
    return False, t


def run():
    P, truth, costs = old()
    hard = past(58, "choicespost")["lower"]
    assert len(hard) == 8 and all(c[2] == 11 for c in hard)
    extra, proof = certificate(P)
    carry = [
        still_possible(P, j, mask)
        for j in range(4)
        for mask in (1 << (j ^ 1), 1 << (j ^ 2), 1 << (j ^ 3), 15 ^ (1 << j))
    ]
    preserved = {(j, mask): r for j, mask, g, n, u, v, r, c in carry}
    fronts = []
    profiles = []
    for unit, mode, j in product(
        (False, True), ("verified", "exposed", "end"), range(4)
    ):
        ex = mode != "verified"
        X = extra if mode == "end" and not unit else None
        values = []
        counts = Counter()
        for z in product(range(4 if ex else 2), repeat=4):
            d, b, slope = services(truth, costs, unit, ex, j, z, X, preserved)
            values.append([z, d, b, slope])
            counts[(sum(z), *slope)] += 1
        profiles.append([unit, mode, j, sorted(counts.items())])
        bars = [
            hull([(sum(z), b[i], z) for z, d, b, slope in values], 3 if i < 2 else 4)
            for i in range(7)
        ]
        fronts.append([unit, mode, j, bars, values])
    return {
        "scales": profiles,
        "carry": carry,
        "lower": fronts,
        "roots": proof,
        "policies": strategies(),
    }


if __name__ == "__main__":
    emit(run)
