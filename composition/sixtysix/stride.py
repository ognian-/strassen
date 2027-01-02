"""Trace from independent closed path enumeration, and actual integral lifts."""

from collections import Counter
from fractions import Fraction
from math import comb

from ._write import emit


def walk(h, d):
    output = Counter()
    for start in range(h + 1):
        a = Counter({(start, 0): 1})
        for _ in range(2 * d):
            b = Counter()
            for (i, k), v in a.items():
                if i == 0:
                    b[0, k + 1] += v
                else:
                    b[i - 1, k] += v
                if i < h:
                    b[i + 1, k] += v
            a = b
        for (i, k), v in a.items():
            if i == start:
                assert not k % 2
                output[k // 2] += v
    return [output[i] for i in range(d + 1)]


def lift(n):
    x, y = 1, 0
    for _ in range(2 * n):
        x, y = 2 * x + 4 * y, 4 * x
    val = Fraction(x - 20**n, 16**n)
    assert (
        val
        == sum(comb(2 * n - k, k) * Fraction(1, 4) ** (n - k) for k in range(n + 1))
        - Fraction(5, 4) ** n
    )
    return [x, 20**n, str(val)]


def run():
    data = []
    for h in range(1, 6):
        for d in (1, 2, 3, 4, 5, 6):
            w = walk(h, d)
            assert w[-1] == 1
            for m in range(2, 13):
                assert (
                    sum(a * Fraction(1, m) ** i for i, a in enumerate(w)).denominator
                    == m**d
                )
            data.append([h, d, w])
    return {"coefficients": data, "integer": [lift(i) for i in range(1, 10)]}


if __name__ == "__main__":
    emit(run)
