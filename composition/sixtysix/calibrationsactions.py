"""LXVI. Explicit split Clifford action, second compound and rational recovery."""

from fractions import Fraction as Q
from itertools import combinations as choose

from ._write import emit


def rank(rows):
    B = {}
    for t in rows:
        t = list(map(Q, t))
        for i in range(len(t)):
            v = t[i]
            if not v:
                continue
            if i not in B:
                B[i] = [x / v for x in t]
                break
            t = [a - v * b for a, b in zip(t, B[i], strict=True)]
    return len(B)


def product(x, y):
    a, b, c, d = x
    p, q, r, s = y
    return [a * p + b * r, a * q + b * s, c * p + d * r, c * q + d * s]


def adj(x):
    a, b, c, d = x
    return [d, -b, -c, a]


def run():
    E = [[int(j == i) for j in range(4)] for i in range(4)]
    X = [[1, 0, 0, 1], [0, 1, -1, 0], [1, 0, 0, -1], [0, 1, 1, 0]]

    def vec(x, y):
        return [a * b for a in x for b in y]

    T = list(
        map(
            list,
            zip(
                *(product(x, adj(y)) + product(adj(x), y) for x in X for y in X),
                strict=True,
            ),
        )
    )

    def dyad(x, y):
        return vec(
            [a + b for a, b in zip(x, y, strict=True)],
            [a - b for a, b in zip(x, y, strict=True)],
        )

    old = [dyad(E[i], E[j]) for i, j in choose(range(4), 2)]
    old += [
        vec(
            [a - b for a, b in zip(E[0], E[j], strict=True)],
            [a + b for a, b in zip(E[0], E[j], strict=True)],
        )
        for j in range(1, 4)
    ]
    assert rank(T) == 7 and rank(old + T) == rank(old) == 9
    robust = []

    def add(a, b, j, k):
        robust.append((k, [a, b, 0, 0], [5 * t for t in E[j]]))

    for s in (-5, 5):
        add(s, 0, 1, 48)
    for s in (-5, 5):
        robust.append((200, [0, 0, s, 0], [0, 0, 0, 5]))
    for a in (-3, 3):
        for b in (-4, 4):
            add(a, b, 2, 100)
    add(5, 0, 3, -150)
    for b in (-4, 4):
        add(-3, b, 3, -125)
    rows = [dyad(x, y) for _, x, y in robust]
    assert all(
        not sum(r[i] * f for r, (f, _, _) in zip(rows, robust, strict=True))
        for i in range(16)
    )
    R = [rank(rows[:i] + rows[i + 1 :] + T) for i in range(11)]
    assert rank(rows) == 10 and R == [10] * 11

    def chart(x):
        return [sum(a * b for a, b in zip(w, x, strict=True)) for w in X]

    installed = [
        vec(chart(x), chart(y))
        for x, y in [
            ([1, 0, 0, 1], [1, 0, 0, 1]),
            ([0, 0, 1, 1], [0, 0, 0, 1]),
            ([1, 0, 0, 0], [-1, -1, 0, 0]),
            ([0, 0, 0, 1], [0, 0, -1, -1]),
            ([1, 1, 0, 0], [1, 0, 0, 0]),
            ([-1, 0, 1, 0], [0, -1, 0, 1]),
            ([0, 1, 0, -1], [1, 0, -1, 0]),
        ]
    ]
    assert rank(installed) == rank(installed + T[:4]) == 7 and rank(installed + T) == 10
    s = [1, 0, 0, 1]
    x, y, z = [1, 0, 0, 0], [0, -1, 0, 1], [0, 0, 1, 1]

    def addv(*U):
        return list(map(sum, zip(*U, strict=True)))

    extra = [vec(chart(addv(x, y, z)), chart(s))]
    for a, b, c in [(x, y, z), (y, z, x), (z, x, y)]:
        extra.append(vec(chart(addv(a, s)), chart(addv(b, b, c))))
    assert rank(installed + extra) == rank(installed + extra + T) == 11
    return {
        "bases": X,
        "installed": installed,
        "extra": extra,
        "target": T,
        "nine": old,
        "eleven": robust,
        "lost": R,
    }


if __name__ == "__main__":
    emit(run)
