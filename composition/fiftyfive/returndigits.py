"""Read the fractional log multiplier of a closed marked path using exact integers."""

from collections import Counter
from itertools import combinations_with_replacement
from math import factorial


def unit_powers(k):
    # Re + i sqrt(15) Im, common denominator 4^k
    x, y = 4**k, 0
    values = [(x, y)]
    for _ in range(k):
        assert (x - 15 * y) % 4 == 0 and (x + y) % 4 == 0
        x, y = (x - 15 * y) // 4, (x + y) // 4
        values.append((x, y))
    return values


def reading(word, k, marks, phases):
    # Real and imaginary components are rational pairs in 1, sqrt(15).
    steps = []
    for j, (b, c) in enumerate(marks):
        s = 1 if word >> j & 1 else -1
        steps.extend([(1, 0, 0), (1 + s, 2, b), (1 - s, -2, c), (1, 0, 0)])
    steps.append((-4 * k, 0, 0))
    assert sum(x for x, _, _ in steps) == sum(y for _, y, _ in steps) == 0
    a = b = c = d = 0
    for x, y, t in steps:
        u, v = phases[t]
        a += x * u
        b -= y * v
        c += y * u
        d += x * v
    return (a, b, c, d)


def grid_coefficients(k, marks, powers):
    # Coefficient in units of 2^-k
    unit = 2**k
    result = []
    for b, c in marks:
        m = 2 * (powers[b][0] - powers[c][0])
        assert m % unit == 0
        result.append((m // unit) % unit)
    return result


def decode(slot, k, coeff):
    order = sorted(range(k), key=lambda j: coeff[j] & -coeff[j])
    word = 0
    for t, j in enumerate(order):
        assert coeff[j] & -coeff[j] == 1 << t
        if slot >> t & 1:
            slot -= coeff[j]
            word |= 1 << j
    assert slot % (1 << k) == 0
    return word


def degree(values):
    coef = values.copy()
    h = 1
    while h < len(coef):
        for i in range(len(coef)):
            if i & h:
                coef[i] ^= coef[i - h]
        h *= 2
    return max(i.bit_count() for i, c in enumerate(coef) if c)


def census(k):
    # Reversing a pair negates a summand up to a change of origin.
    # Permuting blocks permutes the bits. Enumerate multisets and count lifts.
    pairs = list(combinations_with_replacement(range(k + 1), 2))
    powers = unit_powers(k)
    total = good = cases = 0
    for marks in combinations_with_replacement(pairs, k):
        cases += 1
        w = factorial(k) * 2 ** sum(a != b for a, b in marks)
        for t in Counter(marks).values():
            w //= factorial(t)
        values = {0}
        for c in grid_coefficients(k, marks, powers):
            values |= {(v + c) % (1 << k) for v in values}
        passes = len(values) == 1 << k
        assert passes == (
            sorted(b if a != b else 0 for a, b in marks) == list(range(1, k + 1))
        )
        total += w
        good += w * passes
    assert good == 2**k * factorial(k) ** 2 and total == (k + 1) ** (2 * k)
    return {"multisets": cases, "assignments": total, "uniform": good}


def trial(k):
    n = 2**k
    marks = [(j, j + 1) for j in range(k)]
    phases = unit_powers(k)
    coeff = grid_coefficients(k, marks, phases)
    base = reading(0, k, marks, phases)
    by_slot = [None] * n
    slots = []
    hidden = Counter()
    for word in range(n):
        current = reading(word, k, marks, phases)
        a, b, c, d = [v - u for u, v in zip(base, current, strict=True)]
        assert b == c == 0 and a % n == 0
        assert d == sum(
            2 * (phases[j][1] - phases[j + 1][1]) for j in range(k) if word >> j & 1
        )
        slot = (a // n) % n
        assert decode(slot, k, coeff) == word and by_slot[slot] is None
        by_slot[slot] = word
        slots.append(slot)
        last = (word >> (k - 1)) & 1
        possible = {
            word ^ ((last ^ (word >> j & 1)) * ((1 << j) ^ (n // 2))) for j in range(k)
        }
        hidden[len(possible)] += 1
    assert max(hidden) == k
    near = Counter(
        (by_slot[(i + 1) % n] ^ v).bit_count() for i, v in enumerate(by_slot)
    )
    assert near[k] == 2
    half = len({min(s, -s % n) for s in slots})
    assert half == 1 + n // 2
    # In each of the k blocks separately repeat its B mark at C.
    for j in range(k):
        repeated = marks.copy()
        repeated[j] = (j, j)
        seen = {reading(word, k, repeated, phases)[0] % (n * n) for word in range(n)}
        assert len(seen) == n // 2
    return {
        "k": k,
        "coefficients": coeff,
        "slots": len(set(slots)),
        "digits_degree": degree(slots),
        "inverse_degree": degree(by_slot),
        "half_turn_classes": half,
        "hidden_last": sorted(hidden.items()),
        "adjacent_changes": sorted(near.items()),
        "repeat_classes": n // 2,
        "example": [by_slot[0], by_slot[1]],
    }


def run(times, inputs):
    return {
        "closed": [trial(k) for k in range(1, 13)],
        "unrestricted": [census(k) for k in range(1, 5)],
    }
