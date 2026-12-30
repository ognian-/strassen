"""Finite witnesses for the noisy and sampled shift, with no law fitting."""

from fractions import Fraction as Q
from math import comb


def scales(alpha, s, k, n):
    """Bias, digitized calibration and sampling exponents at budget n bits."""
    excess = s - alpha - 2 * k
    return {
        "tail": alpha,
        "shift": s,
        "calibrations": k,
        "delta_power": min(1, Q(alpha + k, alpha + s)),
        "sampling_power": min(Q(1, 2), Q(alpha + k, alpha + s)),
        "sampling_log": int(excess == 0),
        "sample_bits": n,
        "cutoff_power": Q(1, alpha + s) if s > k else None,
    }


def stencil(j, k, common):
    # y=1-x. Normalize to the kth backward difference about an interior anchor,
    # or evaluate at the missing endpoint by polynomial interpolation.
    t = Q(1, (k + 2) * 2**j)
    if common:
        return [(1 - (i + 1) * t, (-1) ** i * comb(k, i + 1)) for i in range(k)]
    return [(1 - (i + 1) * t, (-1) ** i * comb(k, i)) for i in range(k + 1)]


def witness(k, depth, alpha=1):
    """Critical Bernoulli pairs at k calibrations. Integer dyadic supports."""
    s = alpha + 2 * k
    n = 2 ** (depth * (alpha + s))
    scale = 2 ** (depth * (alpha + k))
    assert scale**2 == n
    rows = []
    for j in range(1, depth + 1):
        for x, c in stencil(j, k, False):
            base = Q(1, 2 ** (j * alpha))
            signal = Q(2 ** (k * j), scale)
            for_plus = base * abs(c)
            rows.append((x, for_plus, signal * c / 4))
    normalizer = 2 ** (k + 2) * (k + 2) ** alpha

    def difference(h, shift=0):
        return 2 * sum(x**h * (1 - x) ** shift * amp for x, _, amp in rows) / normalizer

    def pair(h):
        avg = sum(x**h * (1 - x) ** s * base for x, base, _ in rows) / normalizer
        diff = difference(h, s)
        a, b = avg + diff / 2, avg - diff / 2
        assert 0 < b < 1 and 0 < a < 1
        return float(n * diff * diff / (b * (1 - b)))

    assert all(0 <= abs(a) <= b / 4 for x, b, a in rows)
    assert all(not difference(i) for i in range(k))
    gain = difference(k)
    return {
        "k": k,
        "s": s,
        "levels": depth,
        "sample_count": n,
        "gap": gain,
        "root_n_gap": scale * gain,
        "scaled_chi_square": [[h, pair(h)] for h in [0, 1, 2, 4, 8, 16, 32, 64, 128]],
    }


def run(times, inputs):
    result = []
    for k in (1, 2, 3, 4):
        for j in (1, 4, 8):
            shifts = [
                sum(w * x**h for x, w in stencil(j, k, True)) for h in range(k + 1)
            ]
            assert shifts[:k] == [1] * k
            result.append([k, j, shifts])
    return {
        "common": result,
        "witnesses": [witness(k, j) for k in range(3) for j in (4, 8, 12)],
        "rates": [
            scales(1, s, k, 20) for s in (Q(1, 2), 1, 2, 3, 4, 5, 6) for k in range(3)
        ],
    }
