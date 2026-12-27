"""Small fixed-point certificates with rational centers and outward-rounded bounds."""

from fractions import Fraction as Q

from ..fiftyfour._support import midpoint, mm, mv
from ..fiftythree._bounds import D, I, band

num = I.from_number


def inverse(rows):
    n = len(rows)
    A = [midpoint(row) + [Q(i == k) for i in range(n)] for k, row in enumerate(rows)]
    for i in range(n):
        j = max(range(i, n), key=lambda j: abs(A[j][i]))
        A[i], A[j] = A[j], A[i]
        A[i] = [x / A[i][i] for x in A[i]]
        for k, r in enumerate(A):
            if k != i:
                A[k] = [x - r[i] * y for x, y in zip(r, A[i], strict=True)]
    return [list(map(num, r[n:])) for r in A]


def improve(x, F, n=4):
    p = list(x)
    for _ in range(n):
        f, A = F(list(map(num, p)))
        h = midpoint(mv(inverse(A), f))
        p = [u - v for u, v in zip(p, h, strict=True)]
    return p


def certify(p, F, width):
    x = [band(a - width, a + width) for a in p]
    f, B = F(list(map(num, p)))
    _, A = F(x)
    C = inverse(B)
    terms = []
    for i, (r, h) in enumerate(zip(mm(C, A), mv(C, f), strict=True)):
        terms.append(
            h.absmax() / width
            + sum((x - int(j == i)).absmax() for j, x in enumerate(r))
        )
    k = max(terms)
    assert k < D, k / D
    return x, int(k * 10**12 // D)
