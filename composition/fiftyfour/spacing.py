"""Sharp first failure of proper-suffix dominance on a positive shortcut pair."""

from fractions import Fraction as Q
from functools import cache

from ..fiftythree import spaced
from .common import old


@cache
def words():
    return old("spaced")["words"]


def continue_tail(level, r):
    prefix = []
    steps = []
    while level > 6:
        b = spaced.choose(level, r)
        for t in map(int, b):
            (level, r), _ = spaced.move(level, r, t)
            h = Q(r + 1, 3**level) - 1
            assert Q(1, 5) <= h <= Q(37, 5)
            steps.append(level)
        prefix.append(b)
        assert Q(3, 10) <= h
    assert level == 6
    w = words()[r - spaced.LO]
    assert spaced.LO <= r <= spaced.HI
    spaced.follow(level, r, w)
    return "".join(prefix) + w


def modified(k):
    level, r = k, 5 * 3**k - 1
    for bit in (1, 0, 1):
        (level, r), _ = spaced.move(level, r, bit)
    assert level in (k, k - 1)
    assert Q(3, 10) <= Q(1 + r, 3**level) - 1 <= Q(37, 5)
    tail = "101" + continue_tail(level, r)
    q, upper = spaced.heights(tail)
    assert 5 < q < 6 and upper < 10 and "00" not in tail
    return tail


def positive(w, d):
    """Suffix x and x+d, equal endpoint and weight. Prepend 10 and 01."""
    assert w.startswith("1") and d % 6 == 4 and "00" not in w
    x = spaced.from_bits(w)
    while x % 3 != 1:
        x += 1 << len(w)
    y = x + d
    u = (4 * x - 1) // 3
    v = 2 * ((2 * y - 1) // 3)
    X, Y = (spaced.walk(t, len(w) + 2) for t in (u, v))
    W, C = ("".join(map(str, spaced.word(t))) for t in (X, Y))
    assert W == "10" + w and C.startswith("01")
    assert X[-1] == Y[-1] and X[2][0] == x and Y[2][0] == y
    assert C[1:].count("1") > W[1:].count("1")
    excess = spaced.heights(W)[1] - 10
    assert excess > 0
    return {
        "n": len(W),
        "d": d,
        "u": str(u),
        "v": str(v),
        "words": [W, C],
        "excess": str(excess),
    }


def family(k):
    t = modified(k)
    w = "110" * k + t
    q = spaced.heights(t)[0]
    z = positive(w, 4)
    assert Q(z["excess"]) == 2 * (q - 5)
    c = spaced.follow(k, 5 * 3**k - 1, t)
    assert z["words"][1] == "01" + "111" * k + c
    return [k, z]


def first():
    """Reverse to (0,d) from (0,0), requiring k >= 0 on the entire suffix."""
    cap = 24
    active = {(0, 0, 1): ""}
    widths = []
    seen = set(active)
    for m in range(1, cap + 1):
        following = {}
        for (k, r, free), w in active.items():
            for b in range(1 - free, 2):
                for c in (0, 1):
                    j = k + b - c
                    if not 0 <= j <= cap - m:
                        continue
                    a = 2 * r - c + b * 3**k
                    if a < 0 or (c and a % 3):
                        continue
                    state = (j, a // 3**c, b)
                    if state not in seen:
                        seen.add(state)
                        following[state] = str(b) + w
        widths.append(len(following))
        reaches = [
            (r, w) for (k, r, b), w in following.items() if not k and b and r % 6 == 4
        ]
        if reaches:
            return widths, [positive(w, d) for d, w in reaches]
        active = following
    raise AssertionError("no violation")


def amplify(k, m):
    """Add equal-weight prefixes on both sides. The smaller start is positive."""
    tail = "110" * k + modified(k)
    W = "110" * (3 * m) + tail
    C = "0" * (3 * m) + "1" * (6 * m)
    x = spaced.from_bits(tail)
    modulus = 1 << len(tail)
    a = ((x + 5) * pow(3, -6 * m, modulus)) % modulus or modulus
    u = (a << (9 * m)) - 5
    v = u + 5 - (1 << (3 * m))
    n = len(W)
    assert u > v > 0
    X, Y = (spaced.walk(t, n) for t in (u, v))
    assert X[-1] == Y[-1] and X[9 * m][0] + 4 == Y[9 * m][0]
    assert spaced.word(X) == tuple(map(int, W))
    assert spaced.word(Y)[: 9 * m] == tuple(map(int, C))
    assert "00" not in W and W.startswith("1")
    excess = spaced.heights(W)[1] - 10
    assert excess == 2 * (spaced.heights(modified(k))[0] - 5) > 0
    return [k, m, n, str(u), str(v), str(u - v), str(excess)]


def run(times, inputs):
    w, c = (spaced.walk(x, 3) for x in (5, 4))
    assert w[-1] == c[-1]
    assert spaced.word(w) == (1, 0, 0) and spaced.word(c) == (0, 0, 1)
    widths, violations = first()
    assert len(widths) == 24
    return {
        "amplify": [
            amplify(k, m)
            for k, m in ((8, 1), (8, 16), (64, 128), (256, 512), (512, 1024))
        ],
        "first": violations,
        "widths": widths,
        "defect": [w, c],
        "family": [family(k) for k in (8, 13, 16, 24, 64, 128, 256, 512, 1024)],
    }
