"""Jones–Sato–Wada–Wiens residual compilation on finite, labelled populations."""

from math import isqrt
from random import Random
from string import ascii_lowercase

from .eml import Graph, bits
from .ownership import measures, schedule, union_all


def constraints(point):
    (a, b, c, d, e, f, g, h, i, j, k, ell, m, n, o, p, q, r, s, t, u, v, w, x, y, z) = point
    return (
        w * z + h + j - q,
        (g * k + 2 * g + k + 1) * (h + j) + h - z,
        16 * (k + 1) ** 3 * (k + 2) * (n + 1) ** 2 + 1 - f**2,
        2 * n + p + q + z - e,
        e**3 * (e + 2) * (a + 1) ** 2 + 1 - o**2,
        (a**2 - 1) * y**2 + 1 - x**2,
        16 * r**2 * y**4 * (a**2 - 1) + 1 - u**2,
        n + ell + v - y,
        (a**2 - 1) * ell**2 + 1 - m**2,
        a * i + k + 1 - ell - i,
        ((a + u**2 * (u**2 - a)) ** 2 - 1) * (n + 4 * d * y) ** 2 + 1 - (x + c * u) ** 2,
        p + ell * (a - n - 1) + b * (2 * a * n + 2 * a - n**2 - 2 * n - 2) - m,
        q + y * (a - p - 1) + s * (2 * a * p + 2 * a - p**2 - 2 * p - 2) - x,
        z + p * ell * (a - p) + t * (2 * a * p - p**2 - 1) - p * m,
    )


def graph():
    g = Graph()
    letters = [g.load(k) for k in ascii_lowercase]
    residuals = constraints(letters)
    total = residuals[0] ** 2
    for q in residuals[1:]:
        total += q**2
    output = (letters[10] + 2) * (1 - total)
    return g, tuple(q.index for q in residuals), output.index


def almost(small):
    """Solve 13 of the original equations exactly. No assumption of a full witness."""
    point = dict(e=32, f=17, h=2, j=5, l=1, n=2, p=3, q=16, u=1, w=1, z=9)
    if small:
        point.update(a=1, m=1, y=5, x=1, v=2)
    else:
        # o^2-e(e+2)Y^2=1. The Y coefficient at power e is 0 mod e.
        e = point["e"]
        o, Y = 1, 0
        for _ in range(e):
            o, Y = (e + 1) * o + e * (e + 2) * Y, o + (e + 1) * Y
        if Y % e:
            raise ArithmeticError("failed elementary Pell construction")
        a = Y // e - 1
        point.update(a=a, m=a, y=2 * a, v=2 * a - 3, x=2 * a * a - 1, o=o, s=1)
    row = tuple(point.get(k, 0) for k in ascii_lowercase)
    if [i + 1 for i, value in enumerate(constraints(row)) if value] != [5 if small else 11]:
        raise ArithmeticError("unexpected failure set")
    return row


def populations():
    rng = Random(1976)
    yield "box", [tuple(rng.randrange(17) for _ in range(26)) for _ in range(256)]
    conditioned = []
    for _ in range(256):
        a = {k: rng.randrange(4) for k in ascii_lowercase}
        a.update(k=0, n=2, f=17)
        a["z"] = (2 * a["g"] + 1) * (a["h"] + a["j"]) + a["h"]
        a["q"] = a["w"] * a["z"] + a["h"] + a["j"]
        a["e"] = 4 + a["p"] + a["q"] + a["z"]
        conditioned.append(tuple(a[k] for k in ascii_lowercase))
    yield "first_four", conditioned
    near = [almost(False), almost(True)]
    yield "thirteen", near
    yield "mixture", near + conditioned[:20]


def replay(g, roots, env, order):
    """Lazy arithmetic interpreter with a fresh memo table per input."""
    values = {}

    def get(i):
        if i not in values:
            op, *args = g.nodes[i]
            if op == "load":
                (key,) = args
                result = env[key] if isinstance(key, str) else key
            else:
                x, y = (get(k) for k in args)
                result = x + y if op == "+" else x - y if op == "-" else x * y
            values[i] = result
        return values[i]

    checks = 0
    for j in order:
        checks += 1
        if get(roots[j]):
            return False, checks + len(values)
    return True, checks + len(values)


def evaluate(g, roots, output, rows, prior=None):
    masks = [0] * len(roots)
    peak = 0
    hits = []
    for i, point in enumerate(rows):
        if min(point) < 0 or len(point) != 26:
            raise ValueError("nonnegative integer domain")
        values = g.run(dict(zip(ascii_lowercase, point)))
        peak = max(peak, max(map(bits, values)))
        actual = constraints(point)
        if tuple(values[r] for r in roots) != actual or values[output] != (point[10] + 2) * (
            1 - sum(q * q for q in actual)
        ):
            raise ArithmeticError("wrong compiled polynomial")
        if values[output] > 0:
            hits.append(values[output])
        for j, q in enumerate(actual):
            if q:
                masks[j] |= 1 << i
    n = len(rows)
    work = [g.support[r] | (1 << (len(g.nodes) + j)) for j, r in enumerate(roots)]
    optimal = schedule(n, masks, work)
    unit = schedule(n, masks)
    raw = tuple(range(14))
    costs = {}
    orders = dict(printed=raw, unit=unit["order"], optimal=optimal["order"])
    if prior is not None:
        orders["previous"] = prior
    for key, order in orders.items():
        costs[key] = 0
        for row in rows:
            ok, cost = replay(g, roots, dict(zip(ascii_lowercase, row)), order)
            if ok != (not any(constraints(row))):
                raise ArithmeticError("positivity changed")
            costs[key] += cost
    hist = measures(n, masks)
    if costs["optimal"] != optimal["cost"] or len(hits) != hist["h"][0]:
        raise ArithmeticError("mask oracle disagreement")
    return dict(
        n=n,
        maximum_input_bits=max(bits(v) for row in rows for v in row),
        peak_bits=peak,
        accepted=len(hits),
        distinct=len(set(hits)),
        violations=hist["h"],
        full_tests=n * (len(roots) + union_all(g.support[i] for i in roots).bit_count()),
        full_polynomial=n * g.support[output].bit_count(),
        costs=costs,
        optimal=optimal,
        unit=unit,
    )


def panel():
    g, roots, output = graph()
    floor = min(
        isqrt(q)
        for k in range(2)
        for n in range(3)
        if (q := 16 * (k + 1) ** 3 * (k + 2) * (n + 1) ** 2 + 1) == isqrt(q) ** 2
    )
    reports = {}
    prior = None
    for name, rows in populations():
        reports[name] = evaluate(g, roots, output, rows, prior)
        prior = reports[name]["optimal"]["order"]
    return dict(
        minimum_f=floor,
        residuals=g.compare(roots),
        polynomial=g.compare([output]),
        populations=reports,
    )
