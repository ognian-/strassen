"""Half-prior lattice origin rectangles. Run beside verify.py."""

import json
from fractions import Fraction as Q

from verify import boundary, box, convex, corners, inside

first_flexible = [37, 16, 10, 8, 6, 6]
A = (0, 0)
E = ((Q(1),) * 2, (Q(0),) * 2)
F = E[::-1]


def positive(i, j):
    a, b, c, d = map(box, (A, (i, 0), (i, j), (0, j)))
    signs = [convex((a, b, c, d))]
    move_d = 40 if i == 1 and j > 34 else None
    if move_d:
        dp = box((0, move_d))
        signs.extend([inside(c, dp, a, d), convex((a, b, c, dp))])
        d = dp
    # Rational point on the ideal arc. All signs are strict, so one
    # sufficiently close lattice approximation works in the same inequalities.
    # Approach the endpoint allowed by B.
    alpha = (1 - b[0][1]) / b[1][1]
    beta = (1 - d[1][1]) / d[0][1]
    lower = (1 - beta) / (1 + beta)
    for k in (50, 75, 90, 95, 99, 100, 25, 10, 5, 1):
        t = Q(int((lower + (alpha - lower) * Q(k, 100)) * 10**6) - 1, 10**6)
        assert 0 < t < 1
        p = tuple((u, u) for u in boundary(t))
        all_signs = signs + [
            convex((a, b, p, d)),
            inside(b, p, d, c),
            inside(a, E, p, b),
            inside(a, p, F, d),
        ]
        if min(all_signs) > 0:
            return [i, j, move_d, str(t), str(min(all_signs))]
    raise AssertionError((i, j, list(map(float, all_signs))))


def negative(i, j):
    r, h = (Q(".4"), Q(".6")) if i <= 3 else (Q(".55"), Q(".75"))
    b, c, d = map(box, ((i, 0), (i, j), (0, j)))
    assert all(r * x + y < (1 + r) / 2 for x, y in corners(b))
    assert h - r <= (1 - r) / 2
    assert min(h * (x - d[0][1]) + y for x, y in corners(c)) > 1
    # If two vertices lie on x+y=1, enlarge that side to the whole chord.
    # Separate B and (C if i=1 else D) using the apex angle.
    alpha = (1 - b[0][0]) / b[1][0]
    p = c if i == 1 else d
    beta = (1 - p[1][0]) / p[0][0]
    assert (1 + alpha) * (1 + beta) < 2
    return [i, j, str(r), str(h), str(2 - (1 + alpha) * (1 + beta))]


if __name__ == "__main__":
    print(
        json.dumps(
            dict(
                forced=[
                    positive(i, j)
                    for i, end in enumerate(first_flexible, 1)
                    for j in range(i, end)
                ],
                flexible=[negative(i, end) for i, end in enumerate(first_flexible, 1)],
            ),
            indent=1,
        )
    )
