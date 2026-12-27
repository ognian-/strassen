"""Cyclic normalized transfer in angular modes and radial log derivatives."""

from functools import cache

try:
    from gmpy2 import mpq as Q
except ImportError:
    from fractions import Fraction as Q


def multiply(x, y):
    a, b = x
    c, d = y
    return a * c - b * d, a * d + b * c


def add(out, key, x, c=1):
    a, b = out.get(key, (0, 0))
    out[key] = a + c * x[0], b + c * x[1]


def linear(poly, b, a):
    # Multiply by b+ax.
    return tuple(x * b + y * a for x, y in zip((*poly, 0), (0, *poly)))


@cache
def stencil(m, p, q, r):
    # Input harmonic m and input radial exponent u=a+b.
    poly = (Q(1),)
    for count, h in [(p, m), (q, -m)]:
        for i in range(count):
            poly = linear(poly, Q(2 + h + 4 * i, 4 * (i + 1)), Q(1, 4 * (i + 1)))
    for _ in range(r):
        poly = linear(poly, p + q, Q(1, 2))
    return poly


@cache
def monomial(w, p, q):
    # Exact for the small Gaussian integer inputs in this panel.
    a, b = int(w.real), int(w.imag)
    assert a == w.real and b == w.imag
    ans = (1, 0)
    for _ in range(p):
        ans = multiply(ans, (a, b))
    for _ in range(q):
        ans = multiply(ans, (a, -b))
    return ans


def forcing(k, order, w, lower, rho, nxt):
    f = {}
    for i, terms in enumerate(lower):
        for (m, r, h), x in terms.items():
            if not any(x):
                continue
            for p in range(k - i + 1):
                q = k - i - p
                g = m // 2 + p - q
                if g % 2:
                    continue
                degree = h + p - q
                t = multiply(x, monomial(w, p, q))
                for R in range(max(0, r - p - q), order - k + 1):
                    a = stencil(m, p, q, R)[r]
                    if a:
                        add(f, (g, R, degree), t, a)
    for i in range(1, k):
        for h, a in rho[i].items():
            for (m, r, d), x in nxt[k - i].items():
                add(f, (m, r, d + h), multiply(a, x), -1)
    normal = {h: f.pop((0, 0, h)) for m, r, h in list(f) if m == r == 0}
    return f, normal


def cycle(word, order=6):
    n = len(word)
    # Store only even m. Odd m never reenters the calculation.
    state = [[{(0, 0, 0): (Q(1), 0)}] for _ in word]
    rho = [[{0: (Q(1), 0)}] for _ in word]
    for k in range(1, order + 1):
        forcing_terms = []
        for j, w in enumerate(word):
            f, l = forcing(k, order, w, state[j], rho[j], state[(j + 1) % n])
            forcing_terms.append(f)
            rho[j].append(l)
        # For fixed radial order r, solve the one-sided recurrence in m.
        layer = [{} for _ in word]
        for j, f in enumerate(forcing_terms):
            for (m, r, h), x in f.items():
                if not any(x):
                    continue
                if m:
                    i = 1
                    while m % 2 == 0:
                        add(layer[(j + i) % n], (m, r, h), x, Q(1, 2 ** ((i - 1) * r)))
                        m //= 2
                        i += 1
                else:
                    assert r > 0
                    for i in range(1, n + 1):
                        add(
                            layer[(j + i) % n],
                            (0, r, h),
                            x,
                            Q(2 ** ((n + 1 - i) * r), 2 ** (n * r) - 1),
                        )
        for a, b in zip(state, layer):
            a.append(b)

    # Sum log rho by formal division k rho_k = sum i log(rho)_i rho_{k-i}.
    out = [{} for _ in range(order + 1)]
    for R in rho:
        log = [{}]
        for k in range(1, order + 1):
            t = R[k].copy()
            for i in range(1, k):
                for h, x in log[i].items():
                    for a, y in R[k - i].items():
                        add(t, h + a, multiply(x, y), -Q(i, k))
            log.append(t)
            for h, x in t.items():
                add(out[k], h, x)
    for a in out:
        for h, (x, y) in a.items():
            assert a.get(-h, (0, 0)) == (x, -y)
    return [{h: x for h, x in sorted(a.items()) if any(x)} for a in out]


def read(t):
    return sum(x[0] for x in t.values())
