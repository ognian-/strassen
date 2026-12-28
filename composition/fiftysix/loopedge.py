"""The transfer threshold and the fifth-lap return on two octonion edges."""

from fractions import Fraction as Q
from itertools import combinations
from math import isqrt
from time import perf_counter

from sympy import Matrix, eye

from ..lvi_pilot.transport import E, add, dot, mul, norm, scale


def samples():
    # q=exp(i theta) as a rational point of the unit circle.
    out = []
    for a, b in [(1, 0), (0, 1), (Q(3, 5), Q(4, 5)), (Q(5, 13), Q(-12, 13)), (-1, 0)]:

        def g(x, a=a, b=b):
            return x[:4] + mul((a, b, 0, 0), x[4:])

        assert all(g(mul(x, y)) == mul(g(x), g(y)) for x in E for y in E)
        G = Matrix([g(x) for x in E]).T
        D = (-eye(8)).row_join(eye(8)).col_join((-G).row_join(eye(8)))
        assert G.T * G == eye(8)
        J = D.T * D
        assert (J - 2 * eye(16)) ** 2 == Matrix.diag(*([4] * 4 + [2 + 2 * a] * 4) * 2)
        out.append([str(a), str(b), 16 - D.rank(), (eye(8) - G).rank()])
    return out


def triples():
    records = []
    for i, j, k in combinations(range(1, 8), 3):
        x, y, z = E[i], E[j], E[k]
        assoc = add(mul(mul(x, y), z), scale(-1, mul(x, mul(y, z))))
        phi = dot(mul(x, y), z)
        assert 4 * phi**2 + norm(assoc) == 4
        records.append([i, j, k, phi, norm(assoc) // 4])
    mixed = []
    for v in (Q(0), Q(1, 5), Q(1, 4), Q(1, 2), Q(3, 4), Q(4, 5), Q(1)):
        # A scalar split uses factors sqrt(v),sqrt(1-v) on all seven axes.
        mixed.append([str(v), str(v**3 + (1 - v) ** 3), str(v)])
    return {"basis_triples": records, "mass_full_and_single_split": mixed}


def root(x, scale):
    assert x >= 0
    f = isqrt((scale**2 * x.numerator) // x.denominator)
    return (f, f + int(f * f != x * scale**2))


def mass(laps, k, stop=Q(1)):
    """Count moving low modes in widths 2^-k turns around integer phase."""
    error = Q(1, 2**k)
    peak = stop * (2 - stop)
    terms = []
    for i in range(laps // 5 + 2):
        a, b = max(0, (i - error) * 5 / laps), min(peak, (i + error) * 5 / laps)
        if b > a:
            terms.append((1 - a, 1 - b))
    scale = 2**90
    lo = sum(root(x, scale)[0] - root(y, scale)[1] for x, y in terms)
    hi = sum(root(x, scale)[1] - root(y, scale)[0] for x, y in terms)
    return lo, hi


def crossings(n, cut):
    # For cut=1/8 the final eighth has constant limiting angle.
    stop = 1 - cut
    upper = n * stop * (2 - stop) / 5
    k = int(upper)
    singular = stop == 1 and n % 5 == 0
    marks = []
    for j in (20, 40):
        a, b = mass(n, j, stop)
        c, d = mass(n, j + 4, stop)
        predicted = 4 if singular else 16
        assert (
            a > c > 0
            and 1000 * a > (1000 * predicted - 30) * d
            and 1000 * b < (1000 * predicted + 30) * c
        )
        marks.append([j, a, b, c, d])
    return {
        "laps": n,
        "roots_above_zero": k,
        "extra_kernel_fraction": str(cut if n % 5 == 0 else Q(0)),
        "exponent": "1/2" if singular else "1",
        "normalized_mass_bounds": marks,
    }


def run(times, inputs):
    t = perf_counter()
    check = samples()
    split = triples()
    times["algebra"] = perf_counter() - t
    t = perf_counter()
    marks = {
        str(cut): [crossings(n, cut) for n in range(1, 16)] for cut in (Q(0), Q(1, 8))
    }
    times["phase"] = perf_counter() - t
    return {"operators": check, "split": split, "scale": 2**90, "phase": marks}
