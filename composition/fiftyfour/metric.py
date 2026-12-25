"""Two disjoint renewal systems and exact face margins for simultaneous dimensions."""

from collections import defaultdict
from fractions import Fraction as Q
from functools import cache

from ..fiftythree.spaced import heights

MEM = 42
MARK = "000000111110"
A = ("011", "0111")
B = (MARK + "1" * 18, MARK + "1" * 19)


def contexts(code):
    @cache
    def tails(n):
        if n <= 0:
            return ("",)
        return tuple(sorted({(w + t)[:n] for w in code for t in tails(n - len(w))}))

    words = {
        w[i:] + u
        for w in code
        for i in range(len(w))
        for u in tails(MEM + 1 - len(w) + i)
    }
    prev = defaultdict(set)
    for w in words:
        prev[w[1:]].add(w[0])
    assert set(prev) == {w[:-1] for w in words}
    level = set(prev)
    longest = 0
    while level:
        level = {
            w
            for w in level
            if len(prev[w]) == 1 and next(iter(prev[w])) + w[:-1] in level
        }
        if level:
            longest += 1
        assert longest <= 30
    return prev, [len(prev), len(words), longest]


def check(q, face):
    # At (u,v) spanning [1/4,1/2] x [2/3,7/8] we want dimensions 1/3 and 3/4.
    t, l, h = q
    power = t.denominator
    upper = t / l - 1
    lower = 1 - t / h
    delta = Q(1, 4096)
    # Strict inequalities on rational numbers after clearing powers.
    assert Q(2) ** (-upper.numerator) < Q(19, 20) ** upper.denominator
    assert (2**31) ** power * Q(2) ** (-128 * t.numerator) < Q(1, 100) ** power
    a = 1 - 2 * delta
    assert (
        a ** (31 * t.numerator * lower.denominator) * 2 ** (lower.numerator * power) > 1
    )
    return [face, str(t), str(upper), str(lower)]


def run(times, inputs):
    left, l = contexts(A)
    right, r = contexts(B)
    assert set(left).isdisjoint(right)
    assert all("00" not in w for w in left)
    assert all(MARK in w for w in right)
    gap = Q(2, 3) ** 18 * 93
    assert 70 * (1 + gap) < 94
    marked, _ = heights(MARK)
    assert marked > 70
    records = []
    for group, cap in ((A, 10), (B, 94)):
        for w in group:
            y = z = Q(cap)
            for letter in w[::-1]:
                y = (2 * y + int(letter)) / 3 ** int(letter)
                z = max(z, y)
            assert z <= cap
            records.append([w, str(y)])
    # The same interior marker is a separator for arbitrary K70 words.
    bound = 64 * (1 + Q(2, 3) ** 5 * (1 + 2 * gap))
    assert bound < 94
    for z in range(1, 19):
        # A second marker cannot start in a trailing pad of ones.
        assert not ("1" * z + MARK).startswith(MARK)
    return {
        "context": MEM,
        "left": l,
        "right": r,
        "marker": [MARK, str(marked), str(bound)],
        "images": records,
        "transmit": str(70 * (1 + gap)),
        "faces": [
            check((Q(1, 3), Q(1, 4), Q(1, 2)), 70),
            check((Q(3, 4), Q(2, 3), Q(7, 8)), 94),
        ],
    }
