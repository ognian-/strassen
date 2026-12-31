"""Compare fee languages along actual pure and substitution receipts."""

from itertools import product

from ..fiftyseven import horizons_purchases as pur


def ray(N, A, B, growth):
    """Unbounded-N divergence N*A+B >= 0 on one linear set."""
    if not any(n > 0 for n, a, b in growth):
        return False
    if any(a > 0 or n == a == 0 and b > 0 for n, a, b in growth):
        return True
    # In a zero-A positive-N direction, unbounded terms are
    # possible iff the final slope, then intercept, permits equality.
    return any(
        n * A + b > 0 or n * A + b == 0 and n * B >= N * b
        for n, a, b in growth
        if n and not a
    )


def run():
    # Physical six-column alphabet, weights with toll one.
    assert pur.UNIT[[5, 4, 7]].tolist() == [
        [1, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 1],
    ]
    bill = [0, 2, 1, 3, 1, 3, 2, 4]
    tests = []
    for N in (2, 3, 4, 9, 21, 100):
        M = pur.increments(N, 1).tolist()

        def win(a, b, x, quota, fees=False, M=M, N=N):
            scores = {
                i: a * u[0] + b * u[1] + x * u[5] - (N * bill[i] if fees else 0)
                for i, u in enumerate(M)
                if i.bit_count() <= quota
            }
            return [i for i, y in scores.items() if y == max(scores.values())]

        # A-lane prefixes k(N-1), followed by b=kN on the one-way graph.
        tie = [
            [win(j * (N - 1), k * N, 0, 1) for k in range(1, 7)] for j in range(1, 7)
        ]
        assert all(
            tie[j][k] == ([1] if j > k else [2] if j < k else [1, 2])
            for j, k in product(range(6), repeat=2)
        )
        assert all(win(a, b, 0, 2) == [3] for a, b in product(range(1, 6), repeat=2))
        assert all(
            win(a, 0, 0, 1) == [1] and win(0, a, 0, 1) == [2] for a in range(1, 8)
        )
        # Verify the price bound for each required bundle of the series alphabet.
        for j, required in enumerate((1, 2, 4, 5, 7)):
            assert all(
                (M[i | required][j] - M[i][j]) * 9 > N * (bill[i | required] - bill[i])
                for i in range(8)
                if i | required != i
            )
        late = [win(i, 0, 0, int(i >= N)) for i in (N - 1, N)]
        mixed = [win(0, 0, x, 3, True) for x in (N - 1, N, N + 1, 2 * N)]
        tests.append({"N": N, "tie": tie, "late": late, "mixed": mixed})
    checks = [
        [1, 1, 0, [(0, 1, 0)], False],
        [2, -3, 0, [(1, -3, 0), (0, 1, -4)], True],
        [2, -1, 0, [(2, -2, 0), (0, 0, 1)], True],
        [1, 9, 1, [(1, -1, 200), (0, 0, -1)], False],
        [3, 1, -4, [(1, 0, -1), (2, -1, 7)], False],
        [3, 1, -3, [(2, 0, -2), (2, -1, 7)], True],
        [3, 1, -4, [(1, 0, -1), (4, 0, -3)], True],
    ]
    for N, A, B, growth, expected in checks:
        assert ray(N, A, B, growth) == expected
    return {"series_clip": 9, "lanes": tests, "rays": checks}
