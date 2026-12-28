"""Many marked quarter turns on CM products and three rational area labels."""

from itertools import combinations, product
from math import comb, gcd, lcm, prod
from time import perf_counter

from sympy import Matrix

from ..fiftyfive.twolabels import turn
from ..fiftyfive.ulamrank import smith
from ..fiftyfour.areas import basis as primitive
from ..fiftyfour.areas import subsets
from ..liv_pilot.cm import basis, pairing, probe


def move(z, axes, exponents):
    for i, e in zip(axes, exponents, strict=True):
        for _ in range(e % 4):
            z = turn(z, i)
    return z


def crossing(p, axes):
    # Pair each moving leg with a stationary one of the opposite type.
    free = set(range(2 * p)) - set(axes)
    edges = []
    for a in axes:
        b = min(x for x in free if x % 2 != a % 2)
        edges.append((a, b))
        free.remove(b)
    edges += list(
        zip(
            sorted(x for x in free if x % 2 == 0),
            sorted(x for x in free if x % 2),
            strict=True,
        )
    )
    k = len(axes)
    W = {}
    for bits in product(range(2), repeat=p):
        m = sum(
            ((1 << i) | (1 << j)) * b for (i, j), b in zip(edges, bits, strict=True)
        )
        W[m] = 1
    # Multiply the unmoved pairs by R-iT in canonical order, including their sign.
    if p == k:
        return W
    core = {m: 1 for m in W if all(not m >> j & 1 for j in free)}
    I = turn(core, axes[0])
    sig = (-1) ** axes[0]
    for b in list(I):
        I[b] *= sig
    X = {}
    for m in range(1 << (2 * p)):
        if any(m >> i & 1 for i in range(2 * p) if i not in free):
            continue
        n = m.bit_count()
        sign = (-1) ** (n // 2 + sum((m >> j) & 1 for j in free if j % 2 == 0))
        for t, v in (core if n % 2 == 0 else I).items():
            X[t + m] = sign * v * ((-1) ** n)
    return X


def orbit(p, axes):
    U, V = basis(p)
    M = 2**p
    k = len(axes)
    R = probe(p, set())
    W = crossing(p, axes)
    val = [[{}, {}], [{}, {}]]
    for power in product(range(4), repeat=k):
        angle = sum(((-1) ** j) * v for j, v in zip(axes, power, strict=True)) % 4
        row = move(R, axes, power)
        readings = [(-1) ** p * pairing(p, row, Y) for Y in (U, V)]
        assert readings == [[M, 0], [0, M], [-M, 0], [0, -M]][angle]
        for c, X in enumerate((W, U)):
            y = move(X, axes, power)
            for i, b in enumerate(readings):
                if b:
                    H = val[c][i]
                    for s, v in y.items():
                        H[s] = H.get(s, 0) + v * b
    for j, cost in enumerate((M * 2**k, M * 2 ** (2 * k - 1))):
        for i, Z in enumerate((U, V)):
            assert {s: z for s, z in val[j][i].items() if z} == {
                s: cost * z for s, z in Z.items()
            }
    return [p, list(axes), len(W), M * 2**k, M * 2 ** (2 * k - 1)]


def shared(p):
    M = 2**p
    result = []
    U, V = basis(p)
    for loops in [(1, 1), (1, -1), (1, 0), (1, 1, 1), (1, -1, 1)]:
        k = sum(c * (-1) ** j for j, c in enumerate(loops)) % 4
        order = 4 // gcd(k, 4)
        target = M if order == 1 else 2 * M
        records = [{} for _ in range(2)]
        for term in range(2 if order < 4 else 1):
            Z = [U, V][term]
            r = probe(p, set() if not term else {0})
            for a in range(order):
                exps = [a * l for l in loops]
                Y = move(Z, range(len(loops)), exps)
                row = move(r, range(len(loops)), exps)
                for j, v in enumerate((U, V)):
                    s = (-1) ** (p + term) * pairing(p, row, v)
                    d = records[j]
                    for i, b in Y.items():
                        d[i] = d.get(i, 0) + s * b
        for c, Z in enumerate((U, V)):
            assert {s: t for s, t in records[c].items() if t} == {
                s: target * t for s, t in Z.items()
            }
        result.append([list(loops), order, target])
    return result


def area(p, rates):
    nums = [
        prod(v[0 if mask >> i & 1 else 1] for i, v in enumerate(rates))
        for mask in range(8)
    ]
    values = [gcd(nums[1 << i], nums[7 ^ (1 << i)]) for i in range(3)]
    low = gcd(*values)
    high = lcm(*(gcd(a, b) for a, b in combinations(values, 2)))
    h = comb(2 * p - 3, p - 2) - comb(2 * p - 3, p - 3)
    slots = subsets(2 * p, p)
    _, P = primitive(2 * p, p, slots)
    visible = Matrix(P.toarray())
    H = Matrix.diag(*(nums[m & 7] for m in slots)) * visible
    factors = smith(H)
    assert factors == [1] * (len(factors) - 2 * h) + [low] * h + [high] * h
    return [p, [list(x) for x in rates], values, h, low, high]


def run(times, inputs):
    t = perf_counter()
    labels = []
    for p in (2, 3, 4):
        for k in range(1, p + 1):
            for axes in combinations(range(2 * p), k):
                if p < 4 or axes in (
                    tuple(range(k)),
                    tuple(range(0, 2 * k, 2)),
                    tuple(range(1, 2 * k, 2)),
                ):
                    labels.append(orbit(p, axes))
    loops = {str(p): shared(p) for p in range(2, 6)}
    times["quarter"] = perf_counter() - t
    t = perf_counter()
    areas = [
        area(p, rates)
        for p in range(3, 6)
        for rates in (
            ((2, 1), (2, 1), (2, 1)),
            ((3, 2), (3, 2), (3, 2)),
            ((3, 2), (2, 3), (3, 2)),
            ((2, 3), (4, 5), (8, 7)),
            ((5, 7), (3, 5), (7, 3)),
            ((6, 5), (3, 4), (1, 2)),
        )
    ]
    times["areas"] = perf_counter() - t
    return {"independent": labels, "shared": loops, "areas": areas}
