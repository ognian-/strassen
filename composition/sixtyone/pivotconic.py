"""Conic labels on the two-use pilot and one mixed trace on seven slots."""

from fractions import Fraction as Q
from itertools import permutations, product

from ..fortyseven.common import past
from ..sixty.batchreturn import F
from ..sixty.choicesbase import emit


def cross(points, t):
    def det(i, j):
        x, y = points[t[i]]
        u, v = points[t[j]]
        return x * v - y * u

    return [det(0, i) * det(1, 2) * (det(0, 2) * det(1, i)).inverse() for i in [3, 4]]


def labelled(k):
    src = past(59, "pentagon")
    order = src[("r", "s")[k]]
    f = src["maps"][2 * k]
    points = [tuple(F(*c[i]) for c in f[-2:]) for i in order]
    ref = cross(points, range(5))
    assert any(z.b for z in ref)

    def key(r, m):
        if not m:
            return [x.key() for x in r]
        return [[u * pow(x.d, -1, m) % m for u in (x.a, x.b)] for x in r]

    out = []
    for m in (0, 3):
        kinds = [key(ref, m), key([x.conjugate() for x in ref], m)]
        assert kinds[0] != kinds[1]
        keep = [[], []]
        for t in permutations(range(5)):
            seen = key(cross(points, t), m)
            if seen in kinds:
                keep[kinds.index(seen)].append(t)
        out.append([m, kinds, keep])
    return {"vertices": order, "permutations": out}


def basis(a, b, j):
    q = Q(a + b * j, a * a - b * b)
    return [q * (a - b * j), q * (a * j - b), q * j * (a - b * j), q * j * (a * j - b)]


def trace(M):
    return M[0] + M[-1]


def mixed(A, B):
    return sum(a * B[i] for a, i in zip(A, (0, 2, 1, 3), strict=True))


def slots(a, b):
    v = [basis(a, b, j) for j in range(1, 8)]
    t = []
    for i in range(4):
        output = [0] * 4
        for j in range(i + 1, i + 5):
            x, y, z = [h for h in range(i + 1, i + 5) if h != j]
            c = Q(-x * y * z - x - y - z, (j - x) * (j - y) * (j - z))
            output = [p + c * q for p, q in zip(output, v[j - 1], strict=True)]
        assert output == [1, 0, 0, 1]
    for j in range(2, 8):
        A, B = v[0], v[j - 1]
        r = mixed(A, B) / (1 + j) ** 2
        assert r == Q(a + b * j, a + b)
        assert b * (j - r) == a * (r - 1)
        t.append([j, str(trace(B)), str(mixed(A, B))])
    return [[a, b], t]


def det(A):
    if len(A) == 1:
        return A[0][0]
    return sum(
        (-1) ** i * x * det([row[:i] + row[i + 1 :] for row in A[1:]])
        for i, x in enumerate(A[0])
    )


def run():
    for a, b, c in product(range(5), repeat=3):
        twice = [[0, 0, a, b], [0, -2 * a, -b, c], [a, -b, -2 * c, 0], [b, c, 0, 0]]
        assert det(twice) == (a * c - b * b) ** 2
    return {
        "labelled": [labelled(i) for i in range(2)],
        "projections": [
            slots(a, b) for a, b in [(1, 0), (1, 2), (0, 1), (3, -5), (8, -1), (7, 3)]
        ],
        "det_grid": 125,
    }


if __name__ == "__main__":
    emit(run)
