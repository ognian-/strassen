"""A quantitative rank obstruction beyond every weighted turn-spectrum bound."""

from fractions import Fraction as Q
from math import isqrt

from .calibrations import save

LOW = Q("0.000707106824041502651765755075561605895")
HIGH = LOW + Q(1, 10**39)
MIX = Q("0.000707106824041502651765755075564")
NU = Q(
    "0.0000002352941299150750482941641697936199260069312618912563799370743574150468211"
)
A = Q(
    "0.000000000000022727273213715313248450661234239263909067251749798963072616226467723747"
)
D = Q(
    "-0.0000004705882507077860795612107215838749595576385662053524103574749818551655982"
)
TRUE = tuple(
    map(
        Q,
        (
            "0.000000000000000001861793553420909437063069044850895601863881230391034108402269",
            "-0.0000004705882863584138702710831027760792029576870537295813366971972242089437152",
            "0.0006963106659458706277186450323260918648592274917897657881507696868379003856717",
            "-0.000000000000000001861793440584865846136714156701143567023106973922732955346828",
        ),
    )
)
PAIR = tuple(
    map(
        Q,
        (
            "0.000000000000000003723587106841818874126138089739705450026488197809300555608142",
            "-0.000000470588286358413516711157258920967345014967536597922172999786450328823182",
            "0.0006963106659458706277186450323331818276643390567136097065449088127391208710859",
            "0",
        ),
    )
)
E = Q(1, 10**6)
N = 10**62


def floor(q, n=N):
    return int(n * q // 1)


def rising(lo, hi, F):
    i, j = floor(lo), floor(hi)
    assert F(Q(i, N)) < 0 < F(Q(j, N))
    while i + 1 < j:
        r = (i + j) // 2
        if F(Q(r, N)) >= 0:
            j = r
        else:
            i = r
    return Q(i, N), Q(j, N)


def root(x, upper=False):
    a = Q(isqrt(floor(x, N * N)), N)
    if upper:
        a += Q(1, N)
    return a


def ceiling():
    t = HIGH**2
    P = 1 - t / 4 + NU

    def balance(w):
        h = 8 * w * t - 11 * t - t * t / (4 - t)
        return 2 * w * P - t / 2 - (4 * w * NU) ** 2 / h

    w = rising(t / 5, t / 3, balance)[0]
    assert w > 0 and abs(NU - t / 2) < HIGH
    Y = 8 * w * t
    K = 2 * w * P
    J = 4 * w * NU

    def form(z):
        return Y - 11 * z - z * z / (4 - z)

    # Symmetric pencil inertia. The first equation is a Schur complement.
    H, h = rising(Q(0), Q(5, 10**14), lambda x: J**2 / (K - x / 2) - form(x))
    F, f = rising(Q(0), Q(9, 10**14), lambda x: 6 * x + J**2 / (K - x / 2) - Y)
    tau, TAU = rising(
        t - Q(1, 10**52), t + Q(1, 10**52), lambda x: x / 2 + J**2 / form(x) - K
    )
    assert h < f < t and t - f > Q("4.99e-7")
    assert K - f / 2 > 0 and form(tau) < 0
    assert Y / 6 + 2 * K - f > t + Q("4e-21")
    assert form(4 - Q(1, 10**6)) < 0
    # Generalized top h eigenvalue >=4 by testing the pure a axis.
    # c axis has a squared derivative on its G-normalized high eigenvector of exactly 5.
    Z = -J / form(TAU)
    zz = -J / form(tau)
    assert 0 < Z < zz < Q("3e-8")
    top = TAU / (2 - TAU / 2)
    norm = root(Q(1, 2) + (11 + top + top * top / 4) * zz**2, True)
    alpha = Z * tau / (2 - tau / 2) / norm
    delta = E * (1 + 2 * w) - 2 * t - H - F + (t - tau)
    assert tau < t and 0 < delta < Q("7e-36")
    low = delta / Q("4.99e-7")
    far = delta / Q("4e-21")
    high = delta / (4 - t)
    eta = 2 - E / t - far - high
    assert 0 < eta < Q(1, 2)
    lower = alpha * root(eta * (1 - eta) - low - far - high)
    old = root(low, True) * Q(1, 10**14)
    cost = root(2 * delta / (1 - t / 4), True)
    rest = delta / HIGH
    assert lower > old + cost + rest
    return {
        "w": floor(w),
        "eig": [floor(x) for x in (H, F, tau)],
        "a_tau_lower": floor(alpha),
        "defect_upper": floor(delta) + 1,
        "eta_lower": floor(eta),
        "left": floor(lower),
        "right": [floor(x) + 1 for x in (old, cost, rest)],
        "scale": N,
    }


def tilted(seed, reverse=False):
    from sympy import Matrix, Rational, sqrt

    from ..sixty import turnprice as base

    B, C, b, c = seed
    if reverse:
        B, b = -B, -b
    m = Matrix(base.frames(5, Rational, sqrt))
    n = m.copy()
    for i, (p, q, h, f) in enumerate(
        (
            (0, 0, 0, 0),
            (0, 0, 1, 0),
            (Q(1, 2), Q(1, 2), 0, 0),
            (Q(1, 2), Q(-1, 2), 0, 0),
            (0, 0, 0, 1),
        )
    ):
        a = A * h + B * q
        r, s = C * f, D * h + b * q
        n[i, 2] -= (c * p + a) / 4
        n[i, 4] += (c * p + a) / 4
        n[i, 11] -= (c * p - a) / 4
        n[i, 13] += (c * p - a) / 4
        n[i, 5] = (r + s) / 2
        n[i, 10] = -(r - s) / 2
    assert (Matrix(base.OLD) * n.T).is_zero_matrix
    assert max(sum(map(abs, r)) for r in (n - m).tolist()) < Q("0.000349")
    return n, m


def certificate():
    from sympy import Matrix

    from ..sixty import turnprice as base

    n, m = tilted(TRUE)
    b, d = tilted(PAIR)[0], tilted(PAIR, True)[0]

    def projection(Y):
        return Y.T * (Y * Y.T).inv() * Y

    w = Matrix(base.responses(0))
    y = Matrix(base.responses(1)) - w

    def raw(t, X):
        U = y + t * w
        return (U * X * U.T).diagonal()

    true = projection(n)
    mixed = (projection(b) + projection(d)) / 2
    assert mixed.trace() == 5 and mixed**2 != mixed
    assert all(max(raw(z, projection(C))) > E for C in (b, d) for z in [MIX])
    slacks = []
    for z, object_ in ((0, true), (LOW, true), (0, mixed), (MIX, mixed)):
        values = raw(z, object_)
        assert max(values) < E
        slacks.append([floor(Q(E - a), 10**55) for a in values])
    centre = Matrix(
        list(base.OLD) + [base.g.apply(x, y) for x, y in base.dyads()] + m.tolist()
    )
    bills = []
    for i in range(12):
        v = centre.copy()
        v.row_del(i)
        inv = v.inv()
        rho = Q(33, 1000) * max(sum(map(abs, r)) for r in inv.tolist())
        assert rho < 1
        g = max(
            sum(map(abs, r)) for z in (0, LOW) for r in ((y + z * w) * inv).tolist()
        ) / (1 - rho)
        assert g < 100
        bills.append(floor(Q(g), 1000) + 1)
    return {"slacks_1e55": slacks, "gain_milli": bills}


def run():
    return {
        "lower": str(LOW),
        "upper": str(HIGH),
        "relaxation": str(MIX),
        "bound": ceiling(),
        "checks": certificate(),
    }


if __name__ == "__main__":
    save(run())
