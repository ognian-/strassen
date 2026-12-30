"""Exact controls for the LIX scope assessment. Run from the repository root."""

from fractions import Fraction as Q
from itertools import product
from math import comb, factorial, gcd, isqrt, lcm

from composition.fiftyeight import exterior as bank

STATES = range(5)
A = (1, -1, 0, 0, 0)
B = (0, 0, 1, -2, 1)


def transition(s, i, j):
    return 4 + s * (A[i] * B[j] + B[i] * A[j])


def grid(power, bits):
    """Integer numerators in x=r^4. Keep both neighbours of every breakpoint."""
    if not bits:
        return 60, (0, 12, 15, 20, 30, 60)
    d = 2 ** (bits * power)
    menu = {0, d}
    for j in range(1, 6):
        k = d // j
        for _ in range(power.bit_length() - 1):
            k = isqrt(k)
        assert j * k**power <= d < j * (k + 1) ** power
        menu.add(k**power)
        if j * k**power < d:
            menu.add((k + 1) ** power)
    return d, tuple(sorted(menu))


def bayes(n, advance, prior, power=1, bits=0):
    """Exact upper bound. First 'advance' probes are chosen before the data."""
    d, menu = grid(power, bits)
    matrices = [
        [[transition(s, i, j) for i in STATES] for j in STATES] for s in (1, -1)
    ]

    def step(v, matrix, x, bit):
        w = [
            a * min(d, x * (5 - i)) if bit else a * max(0, d - x * (5 - i))
            for i, a in enumerate(v)
        ]
        return [sum(a * b for a, b in zip(w, row, strict=True)) for row in matrix]

    def value(p, m, prefix, h):
        if not h:
            return max(sum(p), sum(m))
        choices = prefix[:1] or menu
        return max(
            sum(
                value(
                    step(p, matrices[0], x, i),
                    step(m, matrices[1], x, i),
                    prefix[1:],
                    h - 1,
                )
                for i in (0, 1)
            )
            for x in choices
        )

    p = [prior.numerator] * 5
    m = [prior.denominator - prior.numerator] * 5
    best = max(value(p, m, a, n) for a in product(menu, repeat=advance))
    return Q(best, prior.denominator * 5 * (20 * d) ** n)


def success(s, low, high, adaptive, n=3):
    """Lower witnesses by direct summation over states and all binary records."""
    scores = [0, 0]
    d = lcm(low.denominator, high.denominator)
    u, v = int(low * d), int(high * d)
    for bits in product(range(2), repeat=n):
        if n == 2:
            thresholds = (u, v)
            guess = (bits != (0, 0), bits[0] != bits[1])
        else:
            thresholds = (v, v, u) if adaptive and bits[0] else (v, u, v)
            positive = bits[1] or (bits[0] and bits[2])
            guess = (positive, positive and bits != (1, 1, 1))
        mass = 0
        for path in product(STATES, repeat=n):
            w = 1
            for j, state in enumerate(path):
                if j:
                    w *= transition(s, path[j - 1], state)
                k = min(d, (5 - state) * thresholds[j])
                w *= k if bits[j] else d - k
            mass += w
        for i, g in enumerate(guess):
            if bool(g) == (s == 1):
                scores[i] += mass
    return tuple(Q(t, 5 * 20 ** (n - 1) * d**n) for t in scores)


def mix(low, high, adaptive, n=3):
    # The second rule uses the same fixed schedule for both three-query games.
    a, b = success(1, low, high, adaptive, n)[0], success(1, low, high, False, n)[1]
    c, d = success(-1, low, high, adaptive, n)[0], success(-1, low, high, False, n)[1]
    t = (d - b) / (a - b + d - c)
    assert 0 <= t <= 1
    score = t * a + (1 - t) * b
    assert score == t * c + (1 - t) * d
    return score, t


def acquisition():
    p, q = Q(1, 5), Q(1, 2)
    assert mix(p, q, False, 2) == (Q(271, 540), Q(4, 27))
    assert bayes(2, 1, Q(541, 1080)) == Q(271, 540)
    assert bayes(2, 1, Q(1, 2)) == Q(251, 500)
    for n, opt in [(2, Q(251, 500)), (3, Q(1259, 2500))]:
        assert sum(success(s, p, q, False, n)[1] for s in (1, -1)) / 2 == opt
    assert bayes(3, 1, Q(1, 2)) == Q(1259, 2500)
    fixed = Q(543891, 1080500)
    assert mix(p, q, False) == (fixed, Q(2488, 19449))
    assert bayes(3, 2, Q(2169, 4322)) == fixed
    free = Q(719837, 1430000)
    assert mix(p, q, True) == (free, Q(311, 2431))
    assert bayes(3, 1, Q(287, 572)) == free
    print("Three replies, fixed and adaptive", fixed, free, "gain", free - fixed)
    # The grids are nested. A dual bound one level earlier and a pair
    # of feasible programs here suffice for a sharp crossover.
    for power, bits, l, h in [
        (1, 8, 51, 128),
        (2, 9, 229, 362),
        (4, 11, 1369, 1722),
    ]:
        cap = bayes(3, 1, Q(1006, 2005) if power == 4 else Q(287, 572), power, bits - 1)
        cost, _ = mix(Q(l, 2**bits) ** power, Q(h, 2**bits) ** power, True)
        assert cap <= fixed < cost
        print(
            "Dyadic power, fractional bits, margins",
            power,
            bits,
            float(fixed - cap),
            float(cost - fixed),
        )


def response(height):
    pair = [Q(0), Q(0)]
    for h in range(height + 1):
        pair[h % 2] += Q((-1) ** (h // 2), 3 * comb(h + 3, 3))
    return pair


def denominator(rows):
    return lcm(*(x.denominator for row in rows for x in row.values()))


def readouts(slots, turn):
    """Use unique rational representations in the actual 256 coefficients."""
    pivots = {}

    def reduce_row(v, tag):
        data = {i: Q(x) for i, x in v.items() if x}
        while data and min(data) in pivots:
            i = min(data)
            row, label = pivots[i]
            factor = data[i]
            bank.sub(data, row, factor)
            bank.sub(tag, label, factor)
        return data, tag

    for j, item in enumerate(slots):
        row, label = reduce_row(item, {j: Q(1)})
        assert row
        pivot = min(row)
        factor = row[pivot]
        pivots[pivot] = (
            {i: x / factor for i, x in row.items()},
            {i: x / factor for i, x in label.items()},
        )
    result = []
    for a, b in product(bank.requested(False), bank.requested(turn)):
        target = bank.outer(a, b, 16)
        rest, negative = reduce_row(target, {})
        assert not rest
        coeff = {i: -x for i, x in negative.items()}
        residual = dict(target)
        for i, k in coeff.items():
            bank.sub(residual, slots[i], k)
        assert not any(residual.values())
        result.append(coeff)
    return result


def gadgets():
    factors = bank.vectors()

    def tensor(p, q):
        return tuple(bank.outer(a, b) for a, b in zip(p, q, strict=True))

    old = [bank.multiply(*tensor(p, q)) for p, q in product(factors, repeat=2)]
    add = [tensor(p, bank.rotate(*factors[k])) for p in factors for k in (0, 1, 2, 5)]
    for d, base in enumerate((2, 4, 4)):
        slots = old + [bank.multiply(*p) for p in add[d:]]
        for j in range(d):
            ref = tensor(factors[j + 1], factors[6])
            slots.extend(bank.mixed(add[j], ref, s) for s in (-1, 1))
        assert len(slots) == 77 + d
        ordinary = readouts(slots, False)
        turn = readouts(slots, True)
        assert denominator(ordinary) == 1 and denominator(turn) == base
        prices = []
        for h in (1, 3, 7):
            a, b = response(h)
            scale = lcm(a.denominator, b.denominator)
            x, y = int(a * scale), int(b * scale)
            read = []
            for plain, skew in zip(ordinary, turn, strict=True):
                row = {i: x * c for i, c in plain.items()}
                bank.sub(row, skew, -y)
                read.append(row)
            charge = denominator(read)
            assert charge == base // gcd(base, y)
            prices.append((x, y, scale, charge))
        print(len(slots), "products, cleared targets and extra scale", prices)


def det(rows):
    """Fraction-free elimination."""
    r = [list(row) for row in rows]
    prev = sign = 1
    for i in range(len(r) - 1):
        k = next((k for k in range(i, len(r)) if r[k][i]), None)
        if k is None:
            return 0
        if k != i:
            r[k], r[i] = r[i], r[k]
            sign = -sign
        for j in range(i + 1, len(r)):
            for h in range(i + 1, len(r)):
                q, rem = divmod(r[i][i] * r[j][h] - r[i][h] * r[j][i], prev)
                assert rem == 0
                r[j][h] = q
        prev = r[i][i]
    return sign * r[-1][-1]


def chain(word, link, close):
    n = len(word)
    matrix = [[0] * (2 * n) for _ in range(2 * n)]
    for j, s in enumerate(word):
        for a, b in product(range(2), repeat=2):
            matrix[2 * j + a][2 * j + b] += ((1, s), (-s, 1))[a][b]
            if j < n - 1 or close:
                matrix[2 * j + a][2 * ((j + 1) % n) + b] -= link[a][b]
    return matrix


def links():
    zero = ((0, 0), (0, 0))
    plain = ((0, 0), (0, 1))
    marked = ((1, 2), (0, 0))
    shear = ((1, 1), (0, 1))
    for n in range(1, 7):
        for w in product((1, -1), repeat=n):
            assert det(chain(w, zero, False)) == det(chain(w, plain, False)) == 2**n
            assert det(chain(w, plain, True)) == 2**n - 1
            assert det(chain(w, marked, True)) == 2**n - 3 ** w.count(1) * (
                -1
            ) ** w.count(-1)
    x, y = (1, 1, -1, -1), (1, -1, 1, -1)
    for w, expected in [(x, 20), (y, 16)]:
        m = chain(w, shear, True)
        assert det(m) == expected
        minors = [
            det([row[:j] + row[j + 1 :] for row in m[:i] + m[i + 1 :]])
            for i, j in product(range(8), repeat=2)
        ]
        assert gcd(*minors) == 1
    for a, b, c, d in product(range(-1, 2), repeat=4):
        link = ((a, b), (c, d))
        gap = det(chain(x, link, True)) - det(chain(y, link, True))
        assert gap == 4 * (a * d - b * c) * ((a - d) ** 2 + (b + c) ** 2)
        w = (1, 1, -1, 1, -1, -1)
        assert det(chain(w, link, True)) == det(chain(w[::-1], link, True))
    print("Cyclic shear, final Smith factors", 20, 16)


def marking():
    """A common unknown cyclic origin, one moving exceptional link per report."""
    w = (1, 1, -1, 1, -1, -1)
    shear = ((1, 1), (0, 1))
    assert w[::-1] not in {w[i:] + w[:i] for i in range(len(w))}

    def reports(s, mark):
        base = chain(s, shear, True)
        values = []
        for k in range(len(s)):
            r = [row.copy() for row in base]
            for i, j in product((0, 1), repeat=2):
                r[2 * k + i][2 * ((k + 1) % len(s)) + j] = -mark[i][j]
            values.append(abs(det(r)))
        return values

    def decks(mark):
        return reports(w, mark), reports(w[::-1], mark)

    small = [
        ((a, b), (c, d))
        for a, b, c, d in product((-1, 0, 1), repeat=4)
        if a * d - b * c == 1
    ]
    assert len(small) == 20
    for mark in small:
        x, y = decks(mark)
        assert not set(x).isdisjoint(y)
    x, y = decks(((1, 0), (0, 1)))
    assert sorted(x) == sorted(y)

    def adjacent(v):
        return set(zip(v, v[1:] + v[:1], strict=True))

    assert adjacent(x).isdisjoint(adjacent(y))
    print("Identity marker", x, y)
    for mark in (((1, 0), (0, -1)), ((2, 1), (-1, 0))):
        x, y = decks(mark)
        assert all(v % 2 for v in x + y)
        for mod in (16, 32):
            assert {v % mod for v in x}.isdisjoint(v % mod for v in y) == (mod == 32)
        print("Single marker", mark, x, y)


def shifted():
    # Finite sums and simultaneous witnesses for a nonintegral inverse.
    for a in (Q(1, 2), Q(3, 2), Q(5, 3)):
        for n in (0, 1, 7, 21):
            x = Q(3, 4)
            c, weight, value, dx = Q(1), Q(1), Q(1), Q(0)
            for j in range(1, n + 1):
                c *= (a + j - 1) / j
                weight += c
                value += c * x**j
                dx += j * c * x ** (j - 1)
            assert weight == (a + n) * c / a
            assert a * value - (1 - x) * dx == (a + n) * c * x**n
    for k in range(7):
        t = Q(1, 2 * (k + 1))
        terms = [((-1) ** i * comb(k, i), 1 - (i + 1) * t) for i in range(k + 1)]
        for j in range(k + 1):
            delta = sum(w * x**j for w, x in terms)
            assert delta == (factorial(k) * t**k if j == k else 0)
    # Both origins remain admissible. There is no common unit requirement.
    m = 15
    for parity in (0, 1):
        for j in range(parity, 2 * m, 2):
            for a in range(1, 2 * m, 2):
                assert (j * (m + 2) * a - m * parity - 2 * j * a) % (2 * m) == 0
    assert {(s % 2, (s + 1) % 2) for s in range(2 * m)} == {(0, 1), (1, 0)}


def calibrate():
    def beta(d, h):
        return Q(1, d * comb(h + d, d))

    for d, h in product(range(1, 10), range(91)):
        assert beta(d, h) - beta(d, h + 1) == beta(d + 1, h)
    for h in range(1, 91):
        a, b = response(h)
        assert Q(3, 10) <= a <= Q(1, 3)
        assert Q(1, 15) <= b <= Q(1, 12)
        if h % 2:
            assert 2 * beta(3, h) == Q(4, (h + 1) * (h + 2) * (h + 3))

    def hit(b, d):
        # Integrate Q and Q^2 over the common latent squared radius.
        t = Q(1, 2)
        return tuple(t**d + d * (t ** (k * b) - t**d) / (d - k * b) for k in (1, 2))

    assert hit(1, 3) == (Q(11, 16), Q(1, 2))
    assert hit(3, 1) == (Q(11, 16), Q(191, 320))
    print("Mass, finite skew, and shared-scale tests passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    calibrate()
    shifted()
    acquisition()
    links()
    marking()
    gadgets()
