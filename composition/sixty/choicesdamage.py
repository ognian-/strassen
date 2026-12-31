"""Sharp denominator transitions for transposed labels and one omitted moment."""

from functools import cache
from itertools import combinations

from ..fiftyeight.choicesoffset import move
from .choicesbase import emit

K = [0, 1, 2, 3]
pivots = {(0, 1): [5, 13], (0, 2): [4, 17], (1, 2): [5, 12]}


def triple(a, b, r):
    return r - a, r + a - b, r + b


def phase(a, b, q, r):
    x = triple(a, b, r)
    return list(x) == move(x, 0, K, q)


def physical(x):
    return (sum(x) // 3 - x[0], x[-1] - sum(x) // 3)


def replay(q, word):
    x = (0, 0, 0)
    for t in word:
        assert 1 <= t <= q
        x = tuple(move(x, t, K, q))
    assert sum(x) == 3 * sum(word)
    return x


def lift(x, q):
    """Through (2,2), with no choice depending on the caller's other word."""
    a, b = physical(x)
    assert a >= 2 and b >= 2 and sum(x) % 3 == 0
    schedule = [sum(x) // 3]
    while a > 2 or b > 2:
        schedule.append(b - a)
        if a >= b:
            a -= 1
        else:
            b -= 1
    word = [1, q - 1]
    for r in reversed(schedule):
        word.append((r - sum(word)) % q or q)
    return word


def family(jk, e, q):
    c = (-q) % 3 or 3
    if e == 1:
        if jk == (0, 2):
            x = (0, q - 3, 2 * q - 3)
            y = (-1, q - 1, 2 * q - 4)
        else:
            x = (0, c, q)
            y = (-2, c + 1, q + 1)
            if jk == (1, 2):
                x, y = [tuple(-a for a in reversed(row)) for row in [y, x]]
    elif jk == (0, 1):
        x = (0, c, q)
        y = (-8, c + 5, q + 3)
    elif jk == (0, 2):
        x = (0, q - 12, 2 * q - 12)
        y = (-3, q - 4, 2 * q - 17)
    else:
        d = 4 if c == 1 else c
        x = (-q, -d, 0)
        y = (-q - 5, -d - 3, 8)
    a, b = lift(x, q), lift(y, q)
    z = max(sum(a), sum(b))
    assert (z - sum(a)) % q == 0 and (z - sum(b)) % q == 0
    a.extend([q] * ((z - sum(a)) // q))
    b.extend([q] * ((z - sum(b)) // q))
    if len(a) != len(b):
        faster, slower = (a, b) if len(a) < len(b) else (b, a)
        h = abs(len(a) - len(b))
        A, B = physical(replay(q, faster))
        c = next(i for i in range(1, q) if phase(A, B, q, (z + i) % q))
        faster.extend([c, q - c] * h)
        slower.extend([q] * h)
    for w, u in [(a, x), (b, y)]:
        v = replay(q, w)
        assert tuple(t + v[0] - u[0] for t in u) == v, (jk, e, q, u, v, w)
    return a, b


def witness(jk, e, q):
    small = {
        ((1, 2), 12): ([4, 6, 3, 9], [11, 1, 1, 9]),
        ((1, 2), 13): ([9, 7, 9, 3, 8], [13, 12, 1, 1, 9]),
        ((1, 2), 14): ([9, 8, 8], [13, 2, 10]),
        ((0, 1), 13): ([6, 4, 5, 10, 5], [13, 12, 1, 1, 3]),
        ((0, 1), 15): ([6, 6, 7], [14, 2, 3]),
    }
    a, b = small[jk, q] if e == 2 and (jk, q) in small else family(jk, e, q)
    assert sum(a) == sum(b) and len(a) == len(b)
    rows = []
    for w in [a, b]:
        v = replay(q, w)
        rows.append([w, v, read(v, jk, e), tuple(move(v, 1, K, q))])
    assert rows[0][2] == rows[1][2] and rows[0][3] != rows[1][3]
    return rows


def read(x, jk, e):
    c = [1, 2, 3]
    j, k = jk
    c[j], c[k] = c[k], c[j]
    return sum(x), sum(a * b**e for a, b in zip(x, c, strict=True))


@cache
def close(q):
    """Take the entire orbit modulo whole-cell translations."""
    states = [(0, 0, 0)]
    found = set(states)
    for x in states:
        for i in range(1, q + 1):
            y = move(x, i, K, q)
            v = sum(y) // (3 * q) * q
            z = tuple(t - v for t in y)
            if z not in found:
                states.append(z)
                found.add(z)
    possible = set()
    for a in range(q + 1):
        for b in range(q + 1):
            if (a, b) == (q, q) or ((a, b) == (1, 1) and q >= 3):
                continue
            if not (0 <= 2 * a - b <= q and 0 <= 2 * b - a <= q):
                continue
            for r in range(q):
                if phase(a, b, q, r):
                    possible.add(triple(a, b, r))
    assert found == possible
    return states


def debt(q, small, large):
    # Positive steps strictly below q. In the box below the smaller
    # state these necessarily increase one of the two differences.
    frontier = {((0, 0), 0)}
    D = []
    n = 0
    while frontier:
        future = set()
        for (a, b), d in frontier:
            if (a, b) == small:
                D.append(d)
            for i in range(1, q):
                c = physical(move(triple(a, b, -d), q - i, K, q))
                if all(k <= l for k, l in zip(c, small, strict=True)):
                    assert c != (a, b)
                    future.add((c, d + i))
        frontier = future
        n += 1
    levels = [{(0, 0)}]
    for h in range(1, max(D) + 1):
        levels.append(
            {
                physical(move(triple(a, b, step - h), q - step, K, q))
                for step in range(1, min(h + 1, q))
                for a, b in levels[h - step]
            }
        )
    assert all(large not in levels[k] for k in D)
    return [sorted(set(D)), n, list(map(len, levels))]


def run():
    data = []
    for jk in combinations(range(3), 2):
        for e, q0 in enumerate(pivots[jk], 1):
            lower = []
            for q in range(1, q0):
                states = close(q)
                book = {}
                collisions = []
                for x in states:
                    k = read(x, jk, e)
                    if k in book:
                        collisions.append([book[k], x])
                    book[k] = x
                controls = []
                if collisions:
                    assert q in (4, 11) and len(collisions) == 1
                    small, big = sorted(map(physical, collisions[0]))
                    controls = debt(q, small, big)
                lower.append([q, len(states), collisions, controls])
            data.append(
                [
                    jk,
                    e,
                    q0,
                    lower,
                    [
                        [q, witness(jk, e, q)]
                        for q in sorted({q0, q0 + 1, q0 + 2, q0 + 3, 47, 129})
                    ],
                ]
            )
    return data


if __name__ == "__main__":
    emit(run)
