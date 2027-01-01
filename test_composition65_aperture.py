"""Direct mistakes in a common list and on one scalar-valued clock."""

from collections import Counter
from itertools import product

from composition.fiftyseven.choicesbase import past


def test_reports():
    D = past(65, "aperture")
    for n, m, r, s in D["small"]:
        if n <= m * r:
            assert s == 0
        else:
            assert s - 1 == r * ((m + n - m * r - 1) // (n - m * r))
            if r <= 2:
                for a in product(range(n), repeat=r):
                    assert any(
                        all((j * n // s - x) % n >= m for x in a) for j in range(s)
                    )
    assert [s for n, m, r, s, _ in D["wheels"] if m == 3 and r == 100] == [0, 301, 201]
    for n, _, _, x, y, h, *_ in D["frames"]:
        assert x * x + y * y == h * h
        U, V = 1, 0
        for _ in range(n - 1):
            U, V = U * x - V * y, V * x + U * y
            assert V > 0


def test_two_collisions():
    D = past(65, "aperture")
    A, X, E = D["jet"]
    C = [1, 0, -1, -1, -1, 0]
    assert all(
        Y == [sum(A[i][k] * C[t - i] for i in range(t + 1)) for k in range(3)]
        for t, Y in enumerate(X)
    )
    assert E == [[0, 2], [0, 2, 5]]
    old = D["marked"]["pairs_25_order_625"]
    assert len({tuple(row[0]) for row in old}) == 1 and Counter(
        row[1] for row in old
    ) == {1875: 1, -525: 1}
