"""Complete and clipped Ulam rings at two centres and two derivative conventions."""

from fractions import Fraction as Q
from itertools import pairwise, product

from ..fiftyfour import perturb
from ..fiftyfour.common import past
from ..lv_pilot.radius import guard, word


def bounds(q, scale=10**9):
    return [int(q * scale), -int((-q * scale) // 1)]


def heat(zeros, k):
    total = len(zeros)
    mu = Q(sum(zeros), total)
    actual = Q(sum(5**i * 6 ** (k - i) for i in zeros), total * 6**k)
    free = Q(11, 12) ** k
    matched = (1 - mu / (6 * k)) ** k

    # Alternating sums through consecutive odd and even terms at 1/6.
    def log(n):
        return sum(Q((-1) ** (j + 1), j * 6**j) for j in range(1, n + 1))

    def exp(z, n):
        t = s = Q(1)
        for j in range(1, n + 1):
            t *= z / j
            s += t
        return s

    gl = exp(-mu * log(13), 21)
    gh = exp(-mu * log(12), 20)
    assert gl <= gh
    return {
        "mean": str(mu),
        "unconditional": bounds(free),
        "guard": bounds(actual),
        "binary": bounds(matched),
        "cube": [bounds(gl)[0], bounds(gh)[1]],
    }


def arcs(v):
    N = len(v)
    n = N // 3
    total = sum(v)
    x = sum(v[:n])
    y = total * n
    cur = x
    low = high = x
    for i in range(N):
        cur += v[(i + n) % N] - v[i]
        low = min(low, cur)
        high = max(high, cur)
    assert cur == x
    peak = max(abs(N * low - y), abs(N * high - y))
    return [total, x, sum(v[n : 2 * n]), low, high, peak]


def table(k):
    N = 2**k
    data = [word(i, k) for i in range(1, N + 1)]
    assert len(set(data)) == N
    weights = [(guard(w), w.count(0)) for w in data]
    out = []
    r = N // 8
    for cap in (70, 94):
        zeros = [t for C, t in weights if C <= cap]
        rows = []
        for c in (1, 2):
            # data index zero stands for label 1
            start = c + (2 * r - 1) ** 2 - 1
            samples = [weights[(start + i) % N] for i in range(N)]
            count = arcs([int(C <= cap) for C, t in samples])
            mass = arcs([5**t * 6 ** (k - t) if C <= cap else 0 for C, t in samples])
            rows.append([c, count, mass])
        assert all(
            rows[0][j][0] == rows[1][j][0] and rows[0][j][3:] == rows[1][j][3:]
            for j in (1, 2)
        )
        out.append([k, cap, rows, heat(zeros, k)])
    return out


def analytic(sign):
    scale = 10**24
    R, M = perturb.R, perturb.M
    before = {(): (5 * R, 5 * R, scale, scale)}
    for _ in range(8):
        after = {}
        for bits, (a, b, lo, hi) in before.items():
            for letter in range(2):
                x, y = (b, a) if letter else (a, b)
                l = perturb.root(x, letter, sign)[0]
                r = perturb.root(y, letter, sign)[1]
                dlo, dhi = perturb.enclosure(l, r, sign)
                assert 3 * M < dlo <= dhi < 16 * M
                after[letter, *bits] = (l, r, lo * M // dhi, -((-hi * M) // dlo))
        perturb.center.cache_clear()
        before = after
    return [
        [
            cap,
            *[sum(d[i] for w, d in before.items() if guard(w) <= cap) for i in (2, 3)],
        ]
        for cap in (70, 94)
    ]


def shifts():
    rows = []
    for k in range(8, 28, 2):
        N = 2**k
        origin = 1 + (N // 4 - 1) ** 2
        words = [word(origin + i * (N // 3), k) for i in range(3)]
        assert [sum(z) for z in words] == [k // 2 - 1, k // 2 + 1, k // 2 - 1]
        rows.append([k, [guard(z) for z in words], [guard(z[:-1]) for z in words]])
    assert min(rows[-1][2]) > 94
    return rows


def run(times, inputs):
    evidence = past(54, "perturb")
    change = []
    for prev in evidence:
        sign = prev["sign"]
        change.append(
            [
                sign,
                analytic(sign),
                [[v[1]["bound"], v[2]["bound"]] for v in prev["dimensions"]],
            ]
        )
    for cap, i in product(range(2), (1, 2)):
        bands = sorted(row[i][cap][-2:] for row in change)
        assert all(x[1] < y[0] for x, y in pairwise(bands))
    return {
        "arcs": [z for k in (8, 10, 12, 16) for z in table(k)],
        "jet7": change,
        "shifts": shifts(),
    }
