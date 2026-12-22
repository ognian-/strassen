"""Use one finite update to recover the scale of a positive Pascal block."""

from fractions import Fraction as F
from .common import get
from itertools import product
from math import gcd


def run(times, inputs):
    z = get("smooth", inputs)
    # Test the inverse map in 2 and 3 coordinates on several rays.
    rays = {}
    for d in (2, 3):
        for v in product(range(1, 16, 2), repeat=d):
            if gcd(*v) != 1:
                continue
            checks = []
            for scale in range(1, 64, 2):
                masses = tuple(F(scale * x, 2) for x in v)
                s = sum(masses)
                p = tuple(x / s for x in masses)
                squared = tuple(1 + s - x for x in masses)
                t = (sum(squared) - d) / (d - 1)
                assert t == s
                for i, x in enumerate(masses):
                    q = (x + 1) / (s + 1)
                    assert (1 - q) / (q - p[i]) == s
                    # Gamma moment M(a+2e_i) M(a) / M(a+e_i)^2
                    gamma = (x + 1) * s / (x * (s + 1))
                    assert gamma == q / p[i]
                checks.append(list(map(str, [s, q, p[-1], gamma, 4 / s, *squared])))
            rays[v] = checks
    for i, prob, clock in z["histories"]:
        assert (F(prob), F(clock)) == ((i * F(1, 2) + 1) / (i + 1), F(1, i))
    # A finite translation at fixed common baseline breaks a generic
    # scale equivalence of two independent gap ratios.
    control = z["global_scale"][5]
    units = sorted(t[1] for t in control)
    assert units == list(range(1, 7))

    def translate(b):
        return F(2**b + 1, 2)

    return dict(
        rays=len(rays),
        trials=sum(len(v) * len(k) for k, v in rays.items()),
        examples=[[list(k), rays[k]] for k in [(1, 1), (3, 1), (1, 3, 5)]],
        translated=[
            [i, str(translate(i)), str(translate(i) ** 2), str(translate(2 * i))]
            for i in units
        ],
    )
