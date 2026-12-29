"""Two sides, their joint corner, the first failure after the new square."""

from collections import Counter

from .shellstep import base, board, hooks, index, place, point, shell


def turn(r):
    old = base(r)
    A = old.copy()
    for b in (False, True):
        hooks(r, A, b, r // 2)
    B = {(y, x): v for (x, y), v in A.items()}
    for b in (False, True):
        hooks(r, B, b, r // 2)
    A = {(y, x): v for (x, y), v in B.items()}
    assert sum(old[v] != w for v, w in A.items()) == 4 * (r - 1 + r * r // 4)
    board(r, A, shell(r))
    # Read each name from its actual location after the four changes.
    corner = A[r, r]
    left = [
        corner,
        A[r, r - 1],
        A[r, -1],
        *[A[x, y] for x in (-1, r) for y in range(r - 1)],
    ]
    bottom = [
        corner,
        A[r - 1, r],
        A[-1, r],
        *[A[y, x] for x in (-1, r) for y in range(r - 1)],
    ]
    assert set(left) & set(bottom) == {corner}
    assert len(set(left + bottom)) == 4 * r + 1
    for j in range(-r - 1, 2 * r):
        t = (j + r + 1) % (2 * r + 1)
        A[-r - 1, j] = left[t]
        A[j, -r - 1] = bottom[t]
    return A


def partial(r, A, xy, known=False):
    a, b = xy
    serial = index(*place(r, a, b))
    now = []
    for i, j in shell(r):
        x, y = a + i, b + j
        if index(*place(r, x, y)) > serial:
            if known and (x, y) not in A:
                continue
            now.append((x, y))
    return now


def inspect(r):
    A = turn(r)
    seq = []
    for j in range(2 * r + 1):
        a, b = (-1, r - 1 - j) if j <= r else (j - r - 1, -1)
        assert place(r, a, b) == point(r * r + 1 + j)
        current = partial(r, A, (a, b))
        assert len({A[z] for z in current}) == len(current)
        seq.append(len(current))
    # Next centre is just beyond the opposite side.
    at = point((r + 1) ** 2 + 1)
    pair = next(
        (x, y)
        for x in range(-2, r + 2)
        for y in range(-2, r + 2)
        if place(r, x, y) == at
    )
    hit = partial(r, A, pair, True)
    mult = Counter(A[z] for z in hit)
    groups = [
        [u, [z for z in hit if A[z] == u]] for u, t in sorted(mult.items()) if t > 1
    ]
    return [r, seq, at, pair, len(hit), groups]


def run(times, inputs):
    return [inspect(i) for i in (*range(1, 17), 24, 32)]
