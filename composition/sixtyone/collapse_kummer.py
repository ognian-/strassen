"""Moving products on the native Kummer cut, by exact rational identities."""

from fractions import Fraction as Q


def check():
    from sympy import cancel, diff, factor, symbols

    t, a = symbols("t a")
    z, delta = t**2, 1 + a
    x = (a * z + 1) / (a + z)
    zed = -t * (a * a - 1) / (z + a)  # zed = z_Kummer / i
    w2 = x * (x - 1) * (x - a)
    D = (a + z) * (1 + a * z)
    R2 = 4 * delta / ((1 - z) * D)
    r = a * (1 - a)
    u = 1 / (4 * r)
    v = (2 * a - 1) / r
    checks = []

    def same(name, left, right):
        assert cancel(left - right) == 0, name
        checks.append(name)

    same("p squared", diff(x, t) ** 2 / w2, z * R2)
    same("q over i p", -diff(1 / x, t) * x * w2 / (zed * (x - 1) * diff(x, t)), 1 / t)
    ell = factor(diff(R2, a) / (2 * R2))
    velocity = factor(diff(R2, t) / (2 * R2))
    L = factor(diff(ell, a) + ell**2 - u - v * ell)
    common = (1 - z) / (4 * a * delta**2 * D)
    f = common * ((a * a + 3 * a + 1) * z * z + 2 * (a * a + a + 1) * z + a)
    g = common * t * (a * z * z + 2 * (a * a + a + 1) * z + (a * a + 3 * a + 1))
    same("p moving boundary", diff(f, t) + velocity * f, t * L)
    same("q moving boundary", diff(g, t) + velocity * g, L)
    H = (1 - z) / (a * delta * D)
    same("difference", R2 * (f - t * g), H)
    B = (a - 1) / delta * (t / (a + z) + t / (1 + a * z))
    same("exact derivative", r**2 * (diff(H, a) + 2 * (ell - v) * H), diff(B, t))
    forcing = 4 * (a - 1) / delta**2
    same("boundary", B.subs(t, 1) - B.subs(t, -1), forcing)
    c4 = -3 * a / (2 * (a - 1) * delta**2)
    c2 = (-2 * a**2 + 5 * a - 2) / (2 * (a - 1) * delta**2)
    same("finite part", -4 * c4 / 3 - 4 * c2, forcing)
    same(
        "symmetric square D",
        r**2 * (-4 * u - diff(v, a) + 2 * v**2),
        1 - 7 * a + 7 * a**2,
    )
    same("symmetric square constant", r**2 * (-2 * diff(u, a) + 4 * u * v), a - Q(1, 2))
    # With log coefficient 2i*(delta+delta^2), compare both polar orders.
    P = 2 * (delta + delta**2)
    logterms = r**2 * (
        3 * diff(P, a, 2) / delta - 3 * diff(P, a) / delta**2 + 2 * P / delta**3
    )
    logterms += 3 * r * (1 - 2 * a) * (2 * diff(P, a) / delta - P / delta**2)
    logterms += (1 - 7 * a + 7 * a**2) * P / delta
    assert cancel(logterms - forcing).as_numer_denom()[1].is_number
    checks.append("polar orders")
    return {
        "rational_checks": checks,
        "L3_I_over_i": str(forcing),
        "test_a": "-1+i/16",
        "L3_I": [64, 2048],
    }


def bounds():
    # Crude certified constants for h = I - P log(delta) on |delta| <= 1/4.
    # Initial site on the upper unit circle with half-angle tangent 1/32.
    rmin, rmax = Q(1, 17), Q(1, 16)
    assert rmin**2 < Q(4, 1025) < rmax**2
    p3, p2, p1, p0 = 9, 36, 22, 2
    assert (Q(5, 4) * Q(9, 4)) ** 2 <= p3
    assert 3 * Q(5, 4) * Q(9, 4) * Q(7, 2) <= p2
    assert 1 + 7 * Q(5, 4) + 7 * Q(5, 4) ** 2 <= p1
    assert 1 / (Q(3, 4) * Q(7, 4)) ** 2 < 1
    assert p0 + p1 + p2 <= 60
    # P = -Z/(2*pi*i), Z = C^2 - A^2. |Z| <= 16*pi^2 < 160 on the half disk.
    P = 32
    assert 16 * 10 < 6 * P
    force_bound = (
        4 * Q(9, 4) * 16
        + 9 * (3 * 32 * P * 4 + 3 * 4 * P * 16 + 2 * P * 64)
        + 36 * (2 * 4 * P * 4 + P * 16)
        + 22 * P * 4
    )
    assert force_bound < 2**21
    # log magnitude below 8, Cauchy on disk of radius rmin/4 centered at delta_0.
    init = 10 * 10 / rmin + 8 * P
    bound0 = 2 * init / (rmin / 4) ** 2
    assert bound0 < 2**25
    # exp(60*5/16) < 3^19.
    assert 3**19 * (bound0 + 2**21) < 10**17
    return {
        "center_delta_squared": "4/1025",
        "whole_disk": "1/4",
        "initial_jet_upper": 2**25,
        "force_upper": 2**21,
        "sup_upper": 10**17,
    }
