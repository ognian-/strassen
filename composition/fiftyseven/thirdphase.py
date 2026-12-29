"""Tight slope-two windows on closed physical paths and their controls."""

from collections import Counter

from ..fiftysix.twothirds import deck, jets, powers, start


def lifts(p, side):
    assert p % 3 == 0 and p >= 9
    h = p // 3
    return [
        int(x)
        for t in range(p)
        for x in ("100" if t in (0, h - 1, 2 * h - 1 + side) else "001")
    ]


def pair(p):
    def letters(u):
        word = "".join(
            "DEN"[(i % 3 == 1) + a - 2 * u[(i + 1) % len(u)]] for i, a in enumerate(u)
        )
        assert set(Counter(word).values()) == {p} and len(Counter(word)) == 3
        assert start(word) == 3 and [int(v < 0) for v in jets(word)] == u
        return word

    return tuple(letters(lifts(p, i)) for i in (0, 1))


def count(seq, other, m):
    assert deck(seq, m - 1) == deck(other, m - 1)
    c = deck(seq, m)
    q = deck(other, m)
    assert c != q
    return [m, sum((c - q).values())]


def masks(p):
    q = p // 3
    return [
        sum(1 << ((i + j) % p) for j in (0, q - 1, 2 * q - 1 + side))
        for side in range(2)
        for i in range(p)
    ]


def origin(p):
    rows = masks(p)
    assert len(set(rows)) == 2 * p
    pay = sum(1 << j for j in range(p) if j % 3)
    assert len({x & pay for x in rows}) == 2 * p
    # A shift by one and by two occur as the only difference between the two sides.
    for h in (1, 2):
        for j in range(p):
            x = (1 << j) | (1 << ((j + h) % p))
            assert any(r ^ x in set(rows[p:]) for r in rows[:p])
    return [p * (p - 4) * (p - 5) // 6, 2 * p, pay, pay.bit_count()]


def study(p):
    a, b = pair(p)
    assert b not in a + a and powers(a) == powers(b)
    W, Z = jets(a), jets(b)
    n = 3 * p
    r = [x % (2**n - 1) for x in W]
    assert [i % 3 == 1 for i in range(n)] == [x % 2 for x in r]
    bare = [int(i in (0, p - 1, 2 * p - 1)) for i in range(n)]
    alt = [int(i in (0, p - 1, 2 * p)) for i in range(n)]
    curves = [
        count(*v)
        for v in (
            (W, Z, 2 * p - 4),
            (list(zip(a, W, strict=True)), list(zip(b, Z, strict=True)), 2 * p - 5),
            (bare, alt, 2 * p),
        )
    ]
    slopes = []
    for x, y in ((1, 1), (1, 2), (-2, 1), (-1, 2), (3, 2)):
        A, B = jets(a, x, y), jets(b, x, y)
        assert (Counter(A) == Counter(B)) == (x == y)
        common = Counter(A) & Counter(B)
        assert bool(common) == (x == y)
        slopes.append([x, y, sum(common.values()), len(common)])
    return {
        "size": n,
        "thresholds": curves,
        "origins": [i for i in range(n) if W[i] != Z[i]],
        "slopes": slopes,
        "prices": origin(p),
    }


def run(times, inputs):
    return [study(6 * h) for h in (2, 3, 4, 5, 7, 10, 14, 18)]
