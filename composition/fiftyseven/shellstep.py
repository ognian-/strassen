"""The first partial side as a sequence of exact changes to a saturated inventory."""

from collections import Counter
from itertools import product

from ..fiftysix.shellanchor import central, index, shell
from ..liv_pilot.shells import point


def place(r, x, y):
    # Local coordinates put all initial centres in [0,r-1]^2. For odd
    # jumps turn the right strip into the same extra left strip.
    g = r // 2 + 1 - r
    q = 1 if r % 2 == 0 else -1
    return q * (g + x), q * (g + y)


def base(r):
    return {
        (x, y): central(r, *place(r, x, y))
        for x, y in product(range(-r, 2 * r), repeat=2)
        if not (0 <= x < r and 0 <= y < r)
    }


def hooks(r, marks, flip, m):
    def xy(x, y):
        return x, (r - 1 - y if flip else y)

    T = marks[xy(r - 1, r)]
    colors = [marks[xy(-1, j - 1 - r)] for j in range(1, r)]
    spared = marks[xy(r, r)]
    for i in range(r):
        name = T if i == m else colors[i if i < m else i - 1]
        marks[xy(r - 1, r + i)] = name
        for j in range(i):
            marks[xy(j - i, j - r)] = name
        for j in range(r - i - 1):
            marks[xy(r + j, r + j + i + 1)] = name
    return spared


def board(r, core, pts):
    for x, y in product(range(r), repeat=2):
        N = [core[x + i, y + j] for i, j in pts]
        assert len(set(N)) == 8 * r


def side(r, number, pts):
    a = point(r * r + 1 + number)
    x, y = -1, r - 1 - number
    assert a == place(r, x, y)
    return [
        (x + u, y + v)
        for u, v in pts
        if index(*place(r, x + u, y + v)) > r * r + 1 + number
    ]


def fixes(r, direction=2):
    A = base(r)
    pts = shell(r)
    m = r // 2
    new = A.copy()
    lost = hooks(r, new, False, m)
    board(r, new, pts)
    B = sum(new[v] != A[v] for v in A)
    assert B == r - 1 + (r * r) // 4
    if direction == 2:
        hooks(r, new, True, m)
        board(r, new, pts)
        assert sum(new[v] != A[v] for v in A) == 2 * B
    v = sorted(
        {A[x, y] for x in (*range(-r, 0), *range(r, 2 * r)) for y in range(r)}
    )
    assert len(v) == 2 * r and lost not in v
    for j in range(-r, 2 * r):
        new[-r - 1, j] = [lost, *v][j % (2 * r + 1)]
    return new


def evaluate(r):
    A = base(r)
    pts = shell(r)
    assert {index(*place(r, x, y)) for x, y in product(range(r), repeat=2)} == set(
        range(1, r * r + 1)
    )
    board(r, A, pts)
    single = fixes(r, 1)
    both = fixes(r, 2)
    profiles = []
    for i in range(r):
        current = side(r, i, pts)
        old = [A[x] for x in current if x in A]
        group = Counter(old)
        new = [single[x] for x in current]
        full = [both[x] for x in current]
        assert len(full) == len(set(full))
        if not i:
            assert max(group.values()) == r and len(set(new)) == len(new)
        if i == 1:
            assert len(set(new)) < len(new)
        profiles.append(
            [len(current), len(old), len(set(old)), len(set(new)), len(set(full))]
        )
        assert profiles[-1] == [7 * r, 5 * r - 1, 4 * r, 7 * r - i, 7 * r]
    return {
        "r": r,
        "first": point(r * r + 1),
        "repairs": [r - 1 + r * r // 4, 2 * (r - 1 + r * r // 4)],
        "profiles": profiles,
    }


def run(times, inputs):
    return [evaluate(i) for i in range(1, 17)]
