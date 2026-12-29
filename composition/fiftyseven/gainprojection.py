"""A sharp first changed power under the signed digit projection."""

from math import prod

from ..fiftysix import gainlaw as g


def val(t):
    assert t
    return (t & -t).bit_length() - 1


def source(u):
    m = (1 << (u - 2)) + 1
    return -(3 * m + 2), 2 * m


def normalized(beta, x, h):
    return (
        ((x - g.chart(x, beta, 1 << (h + 2))) // 4)
        * pow((2 - beta) // 4, -1, 1 << h)
        % (1 << h)
    )


def group(u):
    a, b = source(u)
    r = u // 2 + 1
    n = 1 << r
    v = 2 * (n - 1) - 1
    N = 2 * n + 40
    beta = g.phase(a, b, N)
    assert (val(beta - 2), val(beta + 2), val(beta**2 - 4)) == (2, u, u + 2)
    # Both literal marked origins.
    for offset in range(2):
        f = g.path(a, b, u + 4, offset)
        q = 1 << (u + 4)
        scale = pow(f(1), -1, q)
        for i in [*range(64), *[1 << j for j in range(6, u + 4)]]:
            assert f(i) * scale % q == g.chart(i, beta, q)

    def odd(i):
        return sum(((i >> j) & 1) << (2 * j + 1) for j in range(r))

    m = 1 << N
    labels = [odd(i) for i in range(n)]
    B = [normalized(beta, i, N - 2) for i in labels]
    orders = [val(prod(z - w for w in B[:j])) for j, z in enumerate(B)]
    assert orders == [2 * (i - i.bit_count()) for i in range(n)]
    test = [4] if u % 2 else [4, 4 + (1 << (u + 1))]
    hit = next(
        x for x in test if val(prod(normalized(beta, x, N - 2) - w for w in B)) == v
    )
    B0 = {sum((i >> j & 1) << (2 * j) for j in range(r)) for i in range(n)}
    digits = {normalized(beta, i, 2 * r) for i in range(1 << (2 * r + 1))}
    assert {x % (1 << (2 * r - 1)) for x in digits} == B0
    assert len(digits) == 2 * n if u % 2 else n < len(digits) <= 2 * n
    H = (2 - beta) * (-2 - beta)
    common = prod(normalized(beta, 4, N - 2) - i for i in (0, 1, 4, 5))
    assert val(H) == u + 2
    vals = [(x - g.chart(x, beta, m)) % m for x in range(64)]
    assert min(val(t * (t - 4)) for t in vals if t not in (0, 4)) == min(6, u + 2)
    # For even u the stronger digit fibre test uses either 4 or 4+2^(u+1).
    return {
        "u": u,
        "phase": [a, b],
        "box_power": n,
        "orders": orders + [v],
        "witness": hit,
        "digits": len(digits),
        "fixed": val(H),
        "quartic_at_4": val(common),
    }


def run(times, inputs):
    return [group(u) for u in range(3, 11)]
