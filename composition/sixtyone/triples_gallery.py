"""Two successive reissues across four physical conics."""

import itertools as it

from composition.sixty.broken import (
    I,
    apply,
    conic,
    dot,
    gallery_d,
    normals,
    purchase,
    receipt,
    response,
)

from ._write import emit

GROUPS = [[0, 7, 8], [1, 3, 9], [2, 4, 10], [5, 6, 11]]
SECOND = {5: [(3, 2), (5, 3), (2, 4), (3, 2)], 6: [(5, 4), (4, 3), (3, 5), (5, 4)]}


def case(m):
    D = gallery_d(m)
    x = D[0]
    W = response(D) + response(I)
    A = purchase(I, I)[:]
    N = normals(A + response(D))

    def point(j, a, b):
        row = tuple(10 * z for z in apply(*conic(x, j, a, b)))
        assert all(not dot(w, row) for w in N)
        return row

    for j, a, b in ((0, 1, 0), (0, 1, x), (1, 1, 0), (2, 0, 1), (3, 1, 1)):
        A.append(point(j, a, b))
    first = [
        point(j, 3, b) for j, b in enumerate((6, 1, 8, 6) if m == 5 else (6, 6, 6, 5))
    ]
    parts = []
    for j, k in it.product(range(4), repeat=2):
        second = first[k] if k != j else point(k, *SECOND[m][k])
        losses = [
            (u, v, w)
            for u in GROUPS[j]
            for v in GROUPS[k] + ([12] if j == k else [])
            if v != u
            for w in range(14)
            if w not in (u, v)
        ]
        parts.append(
            {
                "types": [j, k],
                "cert": receipt(
                    m, A + [first[j], second], W, 11, 3, True, masks=losses
                ),
            }
        )
    assert sum(row["cert"]["patterns"] for row in parts) == 12**3
    return {"m": m, "second": SECOND[m], "proofs": parts}


def run():
    return [case(m) for m in (5, 6)]


if __name__ == "__main__":
    emit(run)
