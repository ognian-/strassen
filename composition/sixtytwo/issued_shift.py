"""Conservative analytic margins for the opposite displacement of the stars."""

from fractions import Fraction as F

from ..sixtyone.issued_family import LN2, PRICE, SAFETY, Q, U, h, ln
from ._write import emit


def run():
    p = q = 67 * U // 100
    d = 228 * U // 1000
    a = 6 * U // 100
    x = U + a - d
    gap = (
        7 * U * ln(PRICE)
        - (12 * U - p - q - d) * LN2
        + h(p, U - p)
        + h(q, 2 * U - q)
        - h(2 * U, q)
        + h(x, d)
    )
    assert gap - SAFETY > 6 * U * Q // 10000
    late = F(a * a, U * U) - F((d - 2 * a) ** 2, 4 * x * U)
    assert late > F(9, 100000)
    tiny = F(1, 10**12)
    e = F(1, 10**9)
    surplus = (e - 2 * tiny) * e - tiny * tiny / (1 - tiny * tiny)
    assert surplus > F(99, 10**20)
    # ln(7e/delta)+ln(10000) < 41 at 1e-12
    assert 4 * 41 * tiny < F(1, 10**9)
    rates = []
    for base in (245163, 247330, 245200):
        # ln(a/b)>= (a-b)/a
        y = 7 * F(base - 245070, base)
        assert y > F(1, 500)
        rates.append([y.numerator, y.denominator])
    return {
        "p_q_d": [p, q, d],
        "unit": U,
        "at": a,
        "early_billionths": (gap - SAFETY) // Q,
        "late_billionths": int(late * U),
        "forced_over_1e20": int(surplus * 10**20),
        "rate_gaps": rates,
    }


if __name__ == "__main__":
    emit(run)
