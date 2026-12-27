"""Two named erasures, bought repairs versus a prepaid stock of spares."""

from functools import cache
from itertools import combinations
from tempfile import TemporaryDirectory

from sympy.polys.domains import ZZ
from sympy.polys.matrices import DomainMatrix

from ..fiftyfour._nest import greedy, nested
from ..fiftyfour._reserve import (
    MASKS,
    TABLE,
    P,
    bits,
    mask,
    quote,
    replacements,
    sums,
    triangle,
)
from ..fiftyfour.returnbanks import pullback
from ..fiftythree._duals import lower
from ..fiftythree._flats import make, short, sweep
from ..fiftytwo.banks import sizes
from ..fortyseven.common import past


def prices():
    return TABLE["prices"]


def prepaid():
    # A saturated q-mask receiving no new label forces q private copies
    # and at least one more purchase or a redundant starting row.
    dual, par = lower(P, MASKS)
    assert [[q, w, v] for q, w, v, *_ in dual] == prices()[2:] and par == TABLE[
        "parity"
    ][-1]
    report = []
    for q, w, p in prices()[:-1]:
        _, w1, p1 = prices()[q]
        # At minimum width all starts need recourse on each loss. Above
        # minimum use a raw lower bound for the extra installed row.
        bound = min(p + (q + 1) * min(P), sum(P[: w + 1]) + q * min(P))
        assert w + q + 1 > w1 and bound > p1
        Z = TABLE["chosen"][q][1]
        assert len(Z) == w1 and sums(mask(Z)) == p1
        report.append([q, w1, p1, bound, Z])
    return report


def saturation():
    G = MASKS[6]
    assert G.bit_count() == 8
    Z = mask(
        [
            0,
            1,
            2,
            3,
            4,
            5,
            7,
            8,
            9,
            10,
            11,
            12,
            13,
            15,
            16,
            17,
            18,
            22,
            23,
            24,
            25,
            26,
            27,
            28,
            31,
            34,
            37,
            48,
            49,
            52,
            57,
        ]
    )
    fee = sums(G)
    assert Z & G == G and sums(Z) == 105873
    dual = {0: 254, 1: 254, 6: 510, 80: 493, 105: 1, 119: 13}
    assert all(not G & MASKS[i] for i in [*dual, 51] if i != 6)
    assert sums(Z) < prices()[-1][-1] + 8 * min(P)
    assert all(not MASKS[80] & MASKS[i] for i in [0, 1, 51])
    assert not MASKS[0] & MASKS[1] & MASKS[51]
    assert (2 * 9 + 27 + 1) // 2 + 8 == 31
    d = [
        p - 3108 - sum(a for i, a in dual.items() if (MASKS[i] >> j) & 1)
        for j, p in enumerate(P)
    ]
    bound = (
        31 * 3108
        + sum((8 if i == 6 else 9) * a for i, a in dual.items())
        + sum(min(0, x) for x in d)
    )
    assert bound == sums(Z)
    counts = []
    with TemporaryDirectory() as tmp:
        exe = make(tmp)
        for A in TABLE["systems"]:
            g, h, H = sweep([A[i] for i in bits(Z)], tmp, exe)
            U = short(H, g, set(range(31)), 9)
            assert [mask(list(bits(Z))[j] for j in bits(u)) for u in U] == [G]
            counts.append([sum(row) for row in h])
    return {
        "Z": list(bits(Z)),
        "private": list(bits(G)),
        "bill": bound + fee,
        "flats": counts,
        "reduced": d,
    }


def frozen(source):
    rows = []
    for q, r in enumerate(source["front"], 1):
        for fresh, A in enumerate(r):
            if not A["ties"]:
                assert q == 8 and fresh
                continue
            best = []
            for B in A["ties"]:
                R = replacements(B, q, source["catalogue"])
                order, left = nested(R)
                assert not left and quote(B, R, fresh) == A["best"]
                cap = mask(j for j, p in enumerate(P) if p + sums(B) <= A["best"])
                row = []
                for allow in (cap, -1):
                    C = {j: v & allow & ~(fresh << j) for j, v in R.items()}
                    m = greedy(C, order, dict.fromkeys(range(66), 1))[0]
                    amt, Y, _ = greedy(C, order, dict(enumerate(P)))
                    row.append([m, amt + sums(B), len(Y)])
                best.append([row[0], row[1], B])
            rows.append(
                [
                    q,
                    fresh,
                    A["best"],
                    len(best),
                    *[
                        min([v[k][1], v[k][0], v[k][2], v[2]] for v in best)
                        for k in range(2)
                    ],
                ]
            )
    return rows


def validator():
    systems = [DomainMatrix.from_list(A, ZZ) for A in TABLE["systems"]]

    @cache
    def basis(U):
        assert U.bit_count() == 8
        return all(A.extract(list(bits(U)), range(8)).det() for A in systems)

    return basis


def triples(B, basis):
    # Index the 11 labels in local order.
    words = list(bits(B))
    assert len(words) == 11
    H = {5, 7}
    V = sorted(set(range(11)) - H)
    assert [words[i] for i in sorted(H)] == [5, 9]
    for T in combinations(range(11), 3):
        assert basis(B ^ mask(words[i] for i in T)) == (
            bool(set(T) & H) and T != (5, 7, 9)
        )
    cycle = {tuple(sorted([V[i], v])) for i, v in enumerate(V[1:] + V[:1])}
    trip = [[*t, 5 if t in cycle else 7] for t in combinations(V, 2)] + [[5, 7, V[0]]]
    assert len(trip) == 37
    assert all(
        any(set(pair) <= set(t) for t in trip) for pair in combinations(range(11), 2)
    )
    return trip


def stock_two(basis):
    from ..fiftyfour._reserve import feasible

    tested = [
        b
        for size in sizes
        for b in triangle(size, 36995)
        if feasible(b, 3, MASKS.values())
    ]
    winners = []
    for B in tested:
        # Even two deletions must leave a simultaneous spanning set.
        if not all(
            any(basis(B ^ mask([x, y, z])) for z in bits(B ^ mask([x, y])))
            for x, y in combinations(bits(B), 2)
        ):
            continue
        winners.append(B)
        triples(B, basis)
    assert len(winners) == len(tested) == 8
    return {
        "screened": len(tested),
        "winners": sorted(winners),
        "thirds": triples(min(winners), basis),
    }


def partitions(action):
    # All size profiles of partitions into first messages with a common purchase.
    @cache
    def solve(left):
        if not left:
            return {(): ()}
        x = next(bits(left))
        right = left ^ (1 << x)
        out = {}
        sub = right
        while True:
            opts = action[x]
            for j in bits(sub):
                opts &= action[j]
            if opts:
                size = 1 + sub.bit_count()
                for tail, path in solve(right ^ sub).items():
                    profile = tuple(sorted((size, *tail), reverse=True))
                    out.setdefault(profile, ((sub | (1 << x), next(bits(opts))), *path))
            if not sub:
                break
            sub = (sub - 1) & right
        return out

    out = solve(mask(action))
    solve.cache_clear()
    return out


def objective(s, protect=False):
    a = [(9 - int(protect)) * v - v * (v - 1) // 2 for v in s]
    return (len(s), max(a), sum(a))


def check(B, path, basis, protect):
    counts = []
    for block, y in path:
        leaves = set()
        for x in bits(block):
            live = (B ^ (1 << x)) | (1 << y)
            for z in bits(live):
                if z == y and protect:
                    continue
                U = live ^ (1 << z)
                assert basis(U)
                leaves.add(U)
        counts.append(len(leaves))
    obj = (len(path), max(counts), sum(counts))
    assert obj == objective([t.bit_count() for t, y in path], protect)
    return obj


def selected(U, basis):
    assert TABLE["systems"][1][5] == TABLE["systems"][1][9]
    assert list(bits(MASKS[6]))[:3] == [5, 9, 18] and P[18] == 3373
    assert sum(P[:10]) + min(P) > 33635
    stats, starts = pullback(2, 33635, 3373)
    records = {}
    for B in starts:
        R = replacements(B, 2, U)
        assert not R or max(R.values()) < 1 << 66
        if not R or quote(B, R, False) > 33635:
            continue

        def exact(j, r, B=B):
            for y in bits(r):
                if sums(B) + P[y] > 33635:
                    break
                Z = (B ^ (1 << j)) | (1 << y)
                if all(basis(Z ^ (1 << z)) for z in bits(Z)):
                    yield y

        R = {j: mask(exact(j, v)) for j, v in R.items()}
        if all(R.values()):
            records[B] = R
    rows = []
    for fresh in (0, 1):
        for price in range(33631, 33636):
            profiles = {}
            n = 0
            for B, R in records.items():
                allow = mask(i for i, p in enumerate(P) if p + sums(B) <= price)
                A = {i: v & allow & ~(fresh << i) for i, v in R.items()}
                if not all(A.values()):
                    continue
                n += 1
                for s, path in partitions(A).items():
                    profiles.setdefault(s, [B, path])
            if not n:
                continue
            frontier = []
            for s in sorted(profiles):
                obj = objective(s)
                if any(
                    all(u <= v for u, v in zip(objective(t), obj, strict=True))
                    and objective(t) != obj
                    for t in profiles
                ):
                    continue
                B, path = profiles[s]
                frontier.append(
                    [
                        s,
                        check(B, path, basis, False),
                        check(B, path, basis, True),
                        B,
                        path,
                    ]
                )
            rows.append([price, fresh, n, len(profiles), frontier])
    return {"pullback": [stats, len(starts), len(records)], "limits": rows}


def run(times, inputs):
    result = past(54, "returnflats")
    basis = validator()
    stock = stock_two(basis)
    seq = selected(result["catalogue"], basis)
    return {
        "bought": seq,
        "prepaid": prepaid(),
        "last": saturation(),
        "at_fixed_starts": frozen(result),
        "two_stock": stock,
    }
