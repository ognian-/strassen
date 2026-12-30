"""Exact controls for first-order encounters. No optimization traces are simulated."""

from fractions import Fraction as Q
from itertools import pairwise, product
from math import ceil
from time import perf_counter

B = Q(11, 14)
H = B + Q(1, 14**3)
P = Q(1, 2)
CRITICAL = 1 / (B * (1 - H)) - 1
CANTOR = Q(499, 100)


def scales(b=B, h=H):
    return {
        "gaps": h - b,
        "rounding": 1 - h,
        "nested_smoothing": (1 - h) * P,
        "smoothing_vs_width": b * h - P,
        "width_vs_draw": b * (1 - h),
        "derivatives": h * (b + P) - 2 * P,
        "waiting": h * (2 * b - P) - b,
    }


def margin(s, b=B, h=H):
    return b * (1 - h) * (1 + s) - 1, b - P + s * (b * h - P) - h


def ancestors(s, b=B, h=H, log_constant=8):
    """Sufficient log2 duration for partition and probability sums only."""
    a, c = margin(s, b, h)
    decay = min(a, c)
    assert decay > 0 and min(scales(b, h).values()) > 0
    loss = min(h - b, 1 - h)
    width = b * (1 - h)
    # Union over pointers costs at most 2^52 K including a mesh of width one.
    log2_min = 1 + ceil(
        max(
            6 / width,
            8 / loss,
            1 / ((1 - h) * loss),
            1 / ((1 - h) * decay),
            (55 + log_constant) / decay,
        )
    )
    return {
        "b": str(b),
        "h": str(h),
        "s": str(s),
        "decay": str(decay),
        "partition_loss_exponent": str(loss),
        "log2_floor": log2_min,
        "log2_K_bound": log_constant,
    }


def contraction_bounds(den):
    """Outward rational bounds for the root of 2^100 x^99=1."""
    lo, hi = 0, den
    while hi - lo > 1:
        m = (hi + lo) // 2
        if m**99 * 2**100 < den**99:
            lo = m
        else:
            hi = m
    assert lo**99 * 2**100 < den**99 < hi**99 * 2**100
    return Q(lo, den), Q(hi, den)


def cylinders(n):
    lo, hi = contraction_bounds(10**9)
    assert Q(49, 100) < lo < hi < Q(1, 2)
    endpoints = []
    for digits in product(range(2), repeat=n):
        a, b = Q(0), Q(1)
        for digit in reversed(digits):
            if digit:
                a, b = 1 - hi * (1 - a), 1 - lo * (1 - b)
            else:
                a, b = lo * a, hi * b
        endpoints.append((a, b))
    gaps = [right[0] - left[1] for left, right in pairwise(endpoints)]
    assert min(gaps) > 0
    # A test interval shorter than one depth k parent can meet at most two.
    # Check every consecutive run of terminal intervals at each test width.
    bounds = []
    for k in range(n + 1):
        width = lo**k * (1 - Q(1, 1000))
        start = best = 0
        for end, (x, _) in enumerate(endpoints):
            while endpoints[start][1] + width < x:
                start += 1
            best = max(best, end - start + 1)
        cap = min(1 << n, 2 << (n - k))
        assert best <= cap
        bounds.append([k, best, cap])
    return {
        "contraction": [str(lo), str(hi)],
        "depth": n,
        "minimum_gap_lower_bound": str(min(gaps)),
        "intervals": bounds,
    }


def reuse():
    rho, nu = Q(1, 1000), Q(1, 500)
    a, c = margin(5)
    exponents = [a - 5 * rho, c - 5 * rho, 3 * rho - nu]
    assert min(exponents) > 0
    threshold = 3 * min(a, c) / 5
    assert nu < threshold < 1 - H
    return {
        "cutoff": str(rho),
        "label_growth": str(nu),
        "powers": list(map(str, exponents)),
        "sufficient_growth_ceiling_exclusive": str(threshold),
        "fresh_growth": str(1 - H),
    }


def core_test():
    """Count all proposed queries without instantiating the enormous grid."""
    width = B * (1 - H)
    a = (6 * width - H) / 5
    boundary = (1 - H) / a
    exponent = H + 3 * a
    revealed = H + 5 * a / 2
    assert revealed == 6 * width - 5 * a / 2 and revealed < exponent
    assert 0 < a < width and 3 < boundary < Q(49, 10) < CRITICAL < 5
    assert 5 * a + H - 6 * width == 0
    assert exponent < 1
    # Power of two making all timing, smoothing and grid powers integral.
    k = 192080

    def pow2(q):
        e = k * q
        assert e.denominator == 1
        return 1 << int(e)

    S, D, R, W = 1 << k, pow2(H), pow2(B), 20 * pow2(B * H)
    n = S // (D + 16 * R)
    gapnum = S - n * D
    assert 8 * R * (n + 1) <= gapnum < 2 * D * (n + 1)
    assert 3 * W < R and 16 * R <= D and D + 16 * R <= S
    assert 20 * pow2(P) <= W
    # Four inverse-hit attempts in expectation under F_T(r)=r^3.
    inverse = pow2(a)
    M = 4 * inverse**3
    assert M < n
    assert 6 * W**2 + 16 * D < 16 * W**2
    # Endpoints added to grids at pitch W/4.
    axial = (4 * R + W - 1) // W + 1
    transverse = (8 * R + W * inverse - 1) // (W * inverse) + 1
    cost = axial * transverse**5
    assert cost <= D and D * M == 4 * pow2(exponent)
    assert (M * (gapnum + D * (n + 1))) < 3 * M * D * (n + 1)
    return {
        "a": str(a),
        "radial_threshold": str(boundary),
        "u3_duration_power": str(exponent),
        "selected_address_power": str(revealed),
        "address_growth": str(revealed - H),
        "u3_accuracy_power": str(2 * exponent),
        "pressure": {str(t): str(1 - H - a * t) for t in (3, boundary, Q(49, 10), 5)},
        "dyadic": {
            "log2_duration": k,
            "log2_inverse_radius": a.numerator * k // a.denominator,
            "log2_children_floor": n.bit_length() - 1,
            "log2_trials": M.bit_length() - 1,
            "log2_grid_per_child_floor": cost.bit_length() - 1,
            "log2_D": D.bit_length() - 1,
        },
    }


def recursive_price(u):
    gamma = B * (1 - H)
    r = 6 * gamma * u / (5 * (1 - H) + H * u)
    k = (1 - H) * r
    aprime = k / u
    assert (1 - H) / H < u < (1 - H) * 5 / (6 * gamma - H)
    assert 0 < aprime < gamma and k < r < 1
    assert 6 * gamma - 5 * aprime == H * r and k + H * r == r
    return {
        "tail": str(u),
        "duration": str(r),
        "accuracy": str(2 * r),
        "radius": str(aprime),
        "attempts": str(k),
        "trial_grid": str(H * r),
    }


def thresholds():
    gamma = B * (1 - H)
    lower = (1 - H) / H
    upper = 5 * (1 - H) / (6 * gamma - H)
    r = gamma * (1 + lower)
    assert H * r == gamma and 6 * gamma * lower / (5 * (1 - H) + H * lower) == r
    assert 6 * gamma * upper == 5 * (1 - H) + H * upper
    assert upper < CRITICAL < 5
    return {
        "atom": str(gamma),
        "grid_endpoint": str(lower),
        "grid_endpoint_power": str(r),
        "pure_critical_double_log_saving": str(5 / upper - 1),
        "positive_log_gain_multiplier": str(5 / upper),
    }


def run(times, inputs):
    begin = perf_counter()
    b, h = Q(781, 1000), Q(7811, 10000)
    rates = {
        str(s): list(map(str, margin(s)))
        for s in (Q(3), Q(49, 10), CRITICAL, CANTOR, Q(5))
    }
    assert margin(CRITICAL)[0] == 0 < margin(CRITICAL)[1]
    assert max(margin(3)) < 0 < min(margin(CANTOR))
    assert margin(Q(49, 10))[0] < 0 < min(margin(Q(49, 10), b, h))
    panel = {
        "fixed": rates,
        "scales": {k: str(v) for k, v in scales().items()},
        "stage_threshold": str(CRITICAL),
        "connection_threshold": str((H - B + P) / (B * H - P)),
        "critical_log_sum_factor": str(1 / (1 - H)),
        "ancestor_controls": [ancestors(CANTOR), ancestors(Q(49, 10), b, h)],
        "alternate": {
            "scales": {k: str(v) for k, v in scales(b, h).items()},
            "charges": list(map(str, margin(Q(49, 10), b, h))),
        },
        "reuse": reuse(),
    }
    times["exponents"] = perf_counter() - begin
    begin = perf_counter()
    panel["cantor"] = cylinders(7)
    times["cylinders"] = perf_counter() - begin
    begin = perf_counter()
    panel["late_root"] = core_test()
    panel["recursive"] = recursive_price(3)
    panel["transitions"] = thresholds()
    times["late_root"] = perf_counter() - begin
    return panel
