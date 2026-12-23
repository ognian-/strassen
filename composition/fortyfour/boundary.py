"""Boundary directions, balanced trits and valuation streaks."""

import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path

from composition.fortytwo.crossing import measure
from composition.fortytwo.diameter import box, contains
from composition.thirtythree.rival import lift, word


def archive(n, name):
    return json.loads(Path(f"artifacts/campaign{n}/{name}.json").read_text())


def pascal(full=True):
    # Bound every determinant from below over all coordinate intervals.
    def lower(a, b, c):
        return min(
            (x - i) * (v - j) - (y - j) * (u - i)
            for i, j, x, y, u, v in product(*a, *b, *c)
        )

    def inside(a, b, c, q):
        return min(lower(a, b, q), lower(b, c, q), lower(c, a, q))

    E, F = ((1, 1), (0, 0)), ((0, 0), (1, 1))
    records = archive(42, "diameter")
    assert len(records) == 405
    previous = {(a, b, i, j) for a, b, i, j, k, r in records if k == 2 or r}
    assert len(previous) == 74
    found = []
    margins = []
    for a, b, i, j, k, r in records:
        if (a, b) != (i, j):
            continue
        A, B, C, D = map(box, [(0, 0), (i, 0), (i, j), (0, j)])
        d1, d2 = inside(A, E, C, B), inside(A, C, F, D)
        if min(d1, d2) > 0:
            assert contains([A, C, E], B) and contains([A, C, F], D)
            assert (a, b, i, j) not in previous
            found.append([i, j])
            margins.append(min(d1, d2))
    assert len(found) == 16 and min(margins) > Fraction(9, 10000)
    result = dict(
        previous=len(previous),
        additional=found,
        combined=len(previous) + len(found),
        smallest_margin_lower=str(min(margins)),
    )
    if full:
        from mpmath import iv as I

        from composition.fortythree.diameter import optimize

        base = [(0, 0), (1, 0), (1, 2), (0, 2)]
        I.dps = 55
        rows = []
        for m in (1, 3, 9, 27, 81, 243):
            k = m // 2
            controls = [
                [(8 * m + k, k), (k, 16 * m + k)],
                [(9 * m - 1, 0), (0, 17 * m - 1)],
            ]
            for extra in controls[: 1 if m == 1 else 2]:
                v = optimize(base + extra)
                rows.append([extra, v[2][0], v[3][0]])
        result["finite_endpoints_in_trillionths"] = rows
    return result


def walsh():
    P = range(4)

    def h(i, j):
        return (-1) ** ((i & j).bit_count())

    # Each nonempty rectangle has 2^(rows+columns-1) distinct signings.
    multiplicity = {}
    for a, b in product(range(1, 16), repeat=2):
        mask = sum(
            1 << (4 * i + j)
            for i, j in product(P, repeat=2)
            if a >> i & 1 and b >> j & 1
        )
        multiplicity[mask] = 1 << (a.bit_count() + b.bit_count() - 1)

    @lru_cache(None)
    def minimum_errors(mask):
        # Only exclusive cells impose sign constraints for the residual count.
        columns = [[i for i in P if mask >> (4 * i + j) & 1] for j in P]
        return min(
            sum(
                (len(col) - abs(sum(r[i] * h(i, j) for i in col))) // 2
                for j, col in enumerate(columns)
            )
            for r in [(1,) + bits for bits in product((-1, 1), repeat=3)]
        )

    survivors = set()
    counts = Counter()
    for a, b in combinations_with_replacement(multiplicity, 2):
        m, n = multiplicity[a], multiplicity[b]
        mult = m * n if a != b else m * (m + 1) // 2
        counts["all_signings"] += mult
        if (a & b).bit_count() <= 3:
            counts["overlap_only"] += mult
        floor = 16 - (a ^ b).bit_count()
        if floor > 3:
            continue
        counts["support_pairs_passing"] += 1
        counts["signings_passing"] += mult
        score = floor + minimum_errors(a & ~b) + minimum_errors(b & ~a)
        if score <= 3:
            assert score == 3
            survivors.add(tuple(sorted((a, b))))
    assert tuple(
        counts[k]
        for k in (
            "all_signings",
            "overlap_only",
            "support_pairs_passing",
            "signings_passing",
        )
    ) == (5121600, 3055728, 302, 149504)
    assert survivors == {
        tuple(sorted((a, 65535 ^ a))) for t in P for a in (15 << (4 * t), 4369 << t)
    }
    # r is the singleton row, c the unique unanimous column on the other three rows.
    # Enumerate both orientations and verify the actual integer corrections.
    swap = (0, 2, 1, 3)
    pairs = []
    for r, c in product(P, repeat=2):
        u = [int(i == r) for i in P]
        v = [h(r, j) for j in P]
        x = [h(i, c) * int(i != r) for i in P]
        y = [1 if sum(x[i] * h(i, j) for i in P) > 0 else -1 for j in P]
        errs = [
            (i, j, h(i, j) - u[i] * v[j] - x[i] * y[j])
            for i, j in product(P, repeat=2)
            if h(i, j) != u[i] * v[j] + x[i] * y[j]
        ]
        assert {(i, j) for i, j, _ in errs} == {
            (i, swap[i ^ r] ^ c) for i in P if i != r
        }
        assert all(abs(q) == 2 for _, _, q in errs)
        pairs += [
            ([(u, v), (x, y)], errs),
            ([(v, u), (y, x)], [(j, i, q) for i, j, q in errs]),
        ]
    archived = archive(43, "crossing")
    assert len(pairs) == archived["pairs"] == 32
    prices = Counter()
    for p in permutations(P):

        def bill(pair):
            terms, errs = pair
            stars = sum(measure([[a[i] for i in p] for a in term]) for term in terms)
            return stars + sum(
                abs(q) * (1 + abs(p.index(i) - p.index(j))) for i, j, q in errs
            )

        cost = min(map(bill, pairs))
        assert cost == (25 if p[0] ^ p[2] == 3 else 23)
        assert cost == next(row[1] for row in archived["prices"] if tuple(row[0]) == p)
        prices[cost] += 1
    return dict(
        counts=counts, supports=len(survivors), signed_pairs=len(pairs), bills=prices
    )


def rival():
    assert (9).bit_length() == 4 and 2 * 3**4 > 9 * 2**4
    # Characterize exactly which words cross the left cut between 23 and 24.
    # a,b,c are initial valuations and u the common tail excess above nine.
    eligible = [
        (a, b, c, u)
        for a, b, c, u in product(range(1, 4), range(1, 4), range(1, 7), range(3))
        if a + b + u == 4 and c + u <= 4 and (2**c * (3 + 2**a) - 2 ** (a + b)) % 9 == 0
    ]
    assert eligible == [(3, 1, 3, 0)]
    wins = [w for w in archive(43, "rival")[-1][-1]["winners"] if w[0] == 6]
    for cut in (23, 24):
        assert any(w[2:7] == [[25, 23], 1, 2, [cut], []] for w in wins)
    bound = 6 * 3**9
    rows = []
    for sign in (-1, 1):
        for x in range(3, bound, 6):
            h = word(x, sign, 2)[1]
            y = lift(h, sign)
            if y >= bound:
                continue
            left = word(x, sign, 11)
            right = word(y, sign, 10)
            assert left[1] == right[1]
            if left[-1] != 24 or right[-1] > 23:
                continue
            t, rem = divmod(x + 3 * sign, 3 * 2**14)
            assert rem == 0 and y == 3 * (3 * 2**13 * t - sign)
            assert left[2] == [3] + [1] * 10 and right[2] == [3] + [1] * 9
            assert h == 27 * 2**10 * t - sign and left[1] == 2 * 3**12 * t - sign
            rows.append([sign, t, x, y, h, left[1]])
    assert [(s, t) for s, t, *_ in rows] == [(-1, 0), (-1, 1), (1, 1)]
    return dict(valuation_classes=eligible, changed_rows=rows)


def run(times, inputs):
    return dict(pascal=pascal(), walsh=walsh(), rival=rival())
