"""Leading clock coefficients, finite integer inversion and regular Gamma jets."""

import json
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, isqrt, lcm, prod
from statistics import median
from time import perf_counter

from ..rdic_fox_pilot import reconstruct, smith

ORDER = 6
U = Q(1)
RATE = 3 * U / 16


def valuation(d):
    if d <= 0:
        raise ValueError("use positive factors")
    return (d & -d).bit_length() - 1


def multiply(a, b):
    return [sum(a[i] * b[n - i] for i in range(n + 1)) for n in range(ORDER + 1)]


@lru_cache(None)
def leading(e):
    """Expand exp(-u H(te) log t). Keep log degree n at t^n."""
    h = [0] + [
        (-1) ** n * U * Q(3 * e, 4) ** n / (2 * factorial(2 * n)) for n in range(1, ORDER + 1)
    ]
    power = [1] + [0] * ORDER
    top = [Q(1)]
    for n in range(1, ORDER + 1):
        power = multiply(power, h)
        top.append(power[n] / factorial(n))
    return top


def transfer(exponents):
    jets = [leading(e) for e in exponents if e]
    rows = []
    for n in range(1, ORDER + 1):
        direct = sum((v[n] for v in jets), Q())
        moment = factorial(n) * RATE**n
        # w = -s contributes (-1)^n to the leading pole of order n.
        residue = Q((-1) ** n, factorial(n))
        via_gamma = (-1) ** n * moment * residue * sum(e**n for e in exponents)
        if via_gamma != direct * (-1) ** n * factorial(n):
            raise ArithmeticError("Mellin residue")
        rows.append([str(direct), str(via_gamma)])
    return dict(zero=exponents.count(0), positive=sorted(e for e in exponents if e), rows=rows)


def coupling(a, b):
    """Perfect squares make the top half-order coefficients rational in units of pi sqrt(3)/4."""
    if any(isqrt(e) ** 2 != e for e in (a, b, a + b)):
        raise ValueError("choose square modes and square sum")
    x, y = leading(a), leading(b)
    shared = leading(a + b)
    independent = multiply(x, y)

    def half(v, e):
        return [-U * isqrt(e) * z for z in v]

    together = half(shared, a + b)
    apart = [v + w for v, w in zip(multiply(half(x, a), y), multiply(x, half(y, b)))]
    if shared != independent or (together == apart) == bool(a * b):
        raise ArithmeticError("clock comparison")
    return dict(
        pair=[a, b],
        integer=list(map(str, shared)),
        half_shared=list(map(str, together)),
        half_independent=list(map(str, apart)),
    )


def clock_product(left, right):
    """Include all unit modes. Group half-order gaps by square-free radicand."""
    integer = [Q()] * (ORDER + 1)
    half = {}
    for a, b in product(left, right):
        pair = multiply(leading(a), leading(b))
        if pair != leading(a + b):
            raise ArithmeticError("integer logs")
        integer = [x + y for x, y in zip(integer, pair)]
        # One half-step from either factor; two half-steps lose one log.
        for e, sign in ((a, 1), (b, 1), (a + b, -1)):
            if not e:
                continue
            d = max(i for i in range(1, isqrt(e) + 1) if e % (i * i) == 0)
            r = e // (d * d)
            terms = half.setdefault(r, [Q()] * (ORDER + 1))
            for j, v in enumerate(pair):
                terms[j] += sign * d * U * v
    gap = {r: list(map(str, v)) for r, v in sorted(half.items()) if any(v)}
    if bool(gap) != (any(left) and any(right)):
        raise ArithmeticError("detection")
    return dict(integer=list(map(str, integer)), half_gap=gap)


def histograms(rank, bound):
    if not bound:
        yield (rank,)
        return
    for m in range(rank + 1):
        for h in histograms(rank - m, bound - 1):
            yield (m, *h)


def interpolate(qs, values):
    """Coefficients of a polynomial determined by masses at distinct q."""
    out = [Q()] * len(qs)
    for i, x in enumerate(qs):
        v = [Q(values[i])]
        for j, y in enumerate(qs):
            if i != j:
                v = [(a - y * b) / (x - y) for a, b in zip([0] + v, v + [0])]
        out = [a + b for a, b in zip(out, v)]
    return out


def evaluate(h, rows):
    return tuple(sum(a * b for a, b in zip(h, row)) for row in rows)


def intervals(rank, bound, rows, observed, scale):
    """Infinity norm in the data's own units. Rank is fixed in each finite search."""
    unique = best = None
    nearest = []
    size = 0
    for h in histograms(rank, bound):
        d = max(abs(a - b) for a, b in zip(evaluate(h, rows), observed))
        size += 1
        if d == 0:
            if unique is not None:
                raise ArithmeticError("non-injective")
            unique = h
        elif best is None or d < best:
            best, nearest = d, [h]
        elif d == best:
            nearest.append(h)
    if size != comb(rank + bound, bound) or not best or unique is None:
        raise ArithmeticError("integer search")
    # Increase the first coordinate beyond the support maximum plus the radius.
    bad = rank * max(rows[0]) + best + 1
    return dict(
        scale=scale,
        data=observed,
        histograms=size,
        unique=unique,
        unique_radius=str(Q(best, 2 * scale)),
        tie_radius=str(Q(best, scale)),
        alternative=nearest[0],
        alternatives=len(nearest),
        excluded_first=str(Q(bad, scale)),
        upper_first=str(Q(bad - best - 1, scale)),
    )


def inverse(n):
    # Kummer's binary carries have at most floor(log_2 n) positions.
    bound = n.bit_length() - 1
    rank = n + 1
    qs = [Q(1, j) for j in range(2, bound + 3)]
    factors = [comb(n, j) for j in range(rank)]
    labels = [valuation(v) for v in factors]
    if max(labels) > bound:
        raise ArithmeticError("binary carries")
    derivative = [sum(e**j for e in labels) for j in range(1, bound + 1)]
    # Construct the second input directly from log coefficients, before normalization.
    coefficients = [
        sum(v) * (-1) ** j * factorial(j)
        for j, v in enumerate(zip(*(leading(e) for e in labels)))
        if j and j <= bound
    ]
    masses = [sum(q**e for e in labels) for q in qs]
    d = reconstruct([rank] + derivative)
    c = reconstruct([rank] + [v / RATE**j for j, v in enumerate(coefficients, 1)])
    m = interpolate(qs, masses)
    if d != c or d != m:
        raise ArithmeticError("inversion")
    records = {}
    for key, data, rows in (
        ("derivative", derivative, [[e**j for e in range(bound + 1)] for j in range(1, bound + 1)]),
        (
            "clock",
            coefficients,
            [[(e * RATE) ** j for e in range(bound + 1)] for j in range(1, bound + 1)],
        ),
        ("mass", masses, [[q**e for e in range(bound + 1)] for q in qs]),
    ):
        scale = lcm(*(x.denominator for r in rows for x in r))
        integer = [[int(v * scale) for v in r] for r in rows]
        result = intervals(rank, bound, integer, [int(v * scale) for v in data], scale)
        if list(result["unique"]) != d:
            raise ArithmeticError("interval recovery")
        records[key] = result
    swap = next(i for i, e in enumerate(labels) if e != labels[0])
    if [labels.count(j) for j in range(bound + 1)] != d:
        raise ArithmeticError("withheld positions")
    return dict(
        row=n,
        bound=bound,
        q=list(map(str, qs)),
        channels=records,
        labels=labels,
        indistinguishable_swap=[0, swap],
    )


# Each signed occurrence is (slope, multiplicity sign) for Gamma(d*s).
# L is the chosen value of Log(z) in z**(-s).
G = (1, 1)
M = (-1, 1)
R = (-1, -1)
CASES = [(G,) * n for n in range(1, 7)] + [
    (G, M),
    (G, G, R),
    (M, R),
    (G, G, M, R),
    (G, G, G, M, M, R),
]
BRANCH = "L"


def regular(factors):
    """Expand the logarithm first, then use n a_n = sum k b_k a_(n-k)."""
    gamma = [x for x in factors if x != BRANCH]
    scalar = prod((Q(d) ** (-sign) for d, sign in gamma), start=Q(1))
    log = [(1, "L", -factors.count(BRANCH)), (1, "gamma", -sum(d * s for d, s in gamma))]
    for k in range(2, ORDER + 1):
        log.append((k, f"zeta{k}", sum(s * (-d) ** k for d, s in gamma)))
    out = [{(): scalar}]
    for n in range(1, ORDER + 1):
        v = {}
        for k, key, c in log:
            if k <= n and c:
                for t, a in out[n - k].items():
                    m = tuple(sorted(t + (key,)))
                    v[m] = v.get(m, 0) + a * c / n
        out.append({m: q for m, q in v.items() if q})
    return out


def convolve(x, y, work):
    z = []
    for n in range(ORDER + 1):
        row = {}
        for i in range(n + 1):
            for a, x0 in x[i].items():
                for b, y0 in y[n - i].items():
                    m = tuple(sorted(a + b))
                    p = x0 * y0
                    work["multiply"] += 1
                    if m in row:
                        work["add"] += 1
                        p += row[m]
                    row[m] = p
        z.append({m: q for m, q in row.items() if q})
    return z


def slots(a):
    return sum(map(len, a))


def compile_jets(table, shared):
    """Left folds. Stream each completed output. Count live coefficients between convolutions."""
    peak = stored = sum(map(slots, table.values()))
    costs = dict(add=0, multiply=0, convolutions=0)
    cache = {}
    out = []
    for case in CASES:
        v = table[case[0]]
        for k, symbol in enumerate(case[1:] + (BRANCH,), 1):
            key = case[:k] + (symbol,)
            if key in cache:
                v = cache[key]
                continue
            z = convolve(v, table[symbol], costs)
            costs["convolutions"] += 1
            peak = max(peak, stored + slots(z) + (0 if shared or k == 1 else slots(v)))
            if shared and symbol != BRANCH:
                cache[key] = z
                stored += slots(z)
            v = z
        out.append(v)
    return out, dict(**costs, peak_slots=peak, cached=len(cache))


def jets(times):
    table = {k: regular((k,)) for k in (G, M, R, BRANCH)}
    reference = [regular(c + (BRANCH,)) for c in CASES]
    prices = {}
    records = {False: [], True: []}
    for i in range(16):
        for shared in (bool(i % 2), not bool(i % 2)):
            start = perf_counter()
            values, cost = compile_jets(table, shared)
            elapsed = perf_counter() - start
            if values != reference:
                raise ArithmeticError("Gamma jets")
            if i:
                records[shared].append(elapsed)
            prices["shared" if shared else "direct"] = cost
    times["jets"] = {k: median(records[v]) for k, v in (("direct", False), ("shared", True))}
    output = []
    for case, v in zip(CASES, reference):
        order = sum(s for _, s in case)
        out = [{"*".join(m) or "1": str(q) for m, q in sorted(row.items())} for row in v]
        output.append(
            dict(
                factors=case,
                order=order,
                residue=out[order - 1] if order > 0 else {},
                coefficients=out,
            )
        )
    return dict(variable="L=Log(z), z^(-s)", work=prices, cases=output)


def run(times, inputs):
    pilot = json.loads((inputs / "rdic_fox_pilot.json").read_text())
    factors = {
        name: case["joint"] for name, case in zip(("A10", "B10"), pilot["continuation"]["cases"])
    }
    factors["base12"] = [
        d for e, n in enumerate(pilot["inverse_at_two"]["base12"]["recovered"]) for d in [2**e] * n
    ]
    for k in range(1, 5):
        n = 2**k
        factors[f"walsh{n}"] = smith(
            [[(-1) ** (i & j).bit_count() for i in range(n)] for j in range(n)]
        )
        if factors[f"walsh{n}"] != [2**j for j in range(k + 1) for _ in range(comb(k, j))]:
            raise ArithmeticError("Walsh Smith factors")
    modes = {k: list(map(valuation, v)) for k, v in factors.items()}
    clock = {k: transfer(v) for k, v in modes.items()}
    products = {
        a + "*" + b: clock_product(modes[a], modes[b])
        for a, b in combinations_with_replacement(modes, 2)
    }
    start = perf_counter()
    pascal = [inverse(n) for n in (11, 13, 16, 19)]
    times["inverse"] = perf_counter() - start
    return dict(
        u=str(U),
        transfer=clock,
        clocks=[coupling(9, 16), coupling(0, 4)],
        products=products,
        pascal=pascal,
        jets=jets(times),
    )
