"""Integer jet gluing and two finite charts on a complete block interval."""

from collections import Counter, defaultdict
from math import comb, lcm, prod

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from ._sender import PILOT, channel


def profile(M):
    S = smith_normal_form(M, domain=sp.ZZ)
    return [abs(int(x)) for x in S.diagonal()]


def twin(r, s):
    n = r + s + 1
    V = sp.Matrix(
        [[1] + [0] * (n - 1)]
        + [
            [comb(i, j) * a ** (i - j) if i >= j else 0 for i in range(n)]
            for a, d in ((1, r), (-1, s))
            for j in range(d)
        ]
    )
    T = sp.Matrix(
        s,
        s,
        lambda i, j: comb(r, i - j) * (-2) ** (r - i + j) if j <= i <= r + j else 0,
    )
    full = profile(V)
    assert full == [1] * (r + 1) + profile(T)
    assert prod(full) == 1 << (r * s) and sum(x % 2 == 0 for x in full) == min(r, s)
    return [r, s, full]


def finite(x):
    # C is read exactly. Use C=0 after subtracting its known contribution.
    sign = defaultdict(list)
    jet = defaultdict(list)
    joined = defaultdict(list)
    for k in range(1, x * x):
        a, b = divmod(k, x)
        v = (a + b) % (x - 1)
        w = (a - b) % (x + 1)
        h = (2 * a + b) % (x + 1)
        sign[v, w].append((a, b))
        jet[v, h].append((a, b))
        joined[v, w, h].append((a, b))
    hist = [Counter(map(len, t.values())) for t in (sign, jet, joined)]
    assert set(hist[0]) == {1 + x % 2}
    expected = max(0, 3 * x - 7)
    assert hist[1][2] == expected and max(hist[1]) <= 2
    assert hist[2][2] == expected if x == 5 else hist[2][2] == 0
    for (a, b), (c, d) in (v for v in jet.values() if len(v) == 2):
        assert (c - a, d - b) == (2, x - 3)
        assert (a >> 1 & 1) != (c >> 1 & 1)
    if x % 2:
        diffs = Counter((c - a, d - b) for (a, b), (c, d) in sign.values())
        h = x // 2
        assert set(diffs) == {(h, h), (h + 1, -h - 1)}
        assert any(not (a % 2 or b % 2) for a, b in diffs)
    # A two-element fibre can be resolved by a threshold on the full integer.
    return [x, *[sorted(t.items()) for t in hist]]


def lift(x):
    y = x**3
    a, b = 1, 0
    z, w = (a * y + b) * y, ((a + 2) * y + b + y - 3) * y
    assert ((w - z) % (x + 1)) == (6 % (x + 1))
    assert z % (y - 1) == w % (y - 1) and 2 * a + b == (2 * (a + 2) + b + y - 3) % (
        y + 1
    )
    return [x, y, z, w, (w - z) % (x + 1)]


def legal():
    out = []
    for s in (PILOT, PILOT[::-1]):
        W = channel(s)[0]
        for k in (1, 2, 3, 5, 9):
            x = 2**k
            a = lcm(x, x - 1, x + 1)
            y = x**3
            b = lcm(y, y - 1, y + 1)
            assert b % a == 0
            points = defaultdict(set)
            histories = Counter()
            for v in W.values():
                points[v % a].add(v % b)
                histories[v % a] += 1
            out.append(
                [
                    s,
                    k,
                    a,
                    b // a,
                    sorted(Counter(map(len, points.values())).items()),
                    sorted(Counter(histories.values()).items()),
                ]
            )
    return out


def run(times, inputs):
    return {
        "smith": [
            twin(n - 1 - s, s) for n in range(3, 25) for s in range(1, (n + 1) // 2)
        ],
        "fibres": [finite(x) for x in (*range(2, 67), 81, 127, 128, 255, 256, 512)],
        "counterexample": [lift(x) for x in range(2, 12)],
        "pilot": legal(),
    }
