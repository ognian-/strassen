"""Two different quadratic CM factors, actual graph classes and an integral return."""

from functools import reduce
from itertools import product
from math import gcd

from ..liv_pilot.cm import square

# Exact coefficient order 1, i, r, ir with r^2=2. No float periods.
ONE, I, R, U = tuple(tuple(int(i == j) for i in range(4)) for j in range(4))
ZERO = (0,) * 4


def add(*args):
    return tuple(map(sum, zip(*args)))


def scale(c, v):
    return tuple(c * x for x in v)


def mul(a, b):
    v = [0] * 4
    for i, x in enumerate(a):
        if not x:
            continue
        for j, y in enumerate(b):
            if y:
                v[i ^ j] += x * y * (-1 if i & j & 1 else 1) * (2 if i & j & 2 else 1)
    return tuple(v)


def times(*args):
    return reduce(mul, args, ONE)


def conj(x, i, r):
    a, b, c, d = x
    return (a, b * i, c * r, d * i * r)


def power(x, n):
    return times(*([x] * n))


def curve(d, sign, alg):
    """Check both field actions at every embedding, including the second copy."""

    def delta(v):
        a, b, c, e = v
        return scale(sign, b), scale(-sign * d, a), scale(sign, e), scale(-sign * d, c)

    def root(v):
        a, b, c, e = v
        return c, e, scale(2, a), scale(2, b)

    # Columns 1, delta, r, r*delta in the rational source.
    rational = (
        (1, 0, 0, 0),
        (0, -sign * d, 0, 0),
        (0, 0, 2, 0),
        (0, 0, 0, -2 * sign * d),
    )
    for j, w in enumerate(rational):
        v = tuple(scale(a, ONE) for a in w)
        assert delta(delta(v)) == tuple(scale(-d, a) for a in v)
        assert delta(root(v)) == root(delta(v))
        assert delta(v) == tuple(
            scale((-d if j & 1 else 1) * a, ONE) for a in rational[j ^ 1]
        )
        assert root(v) == tuple(
            scale((2 if j & 2 else 1) * a, ONE) for a in rational[j ^ 2]
        )
    for i, r in product((-1, 1), repeat=2):
        z = conj(alg, i, r)
        l = scale(sign, z)
        t = scale(r, R)
        v = (ONE, l, t, mul(t, l))
        assert delta(v) == tuple(mul(z, a) for a in v)
        assert root(v) == tuple(mul(t, a) for a in v)
    return [q[:2] for q in rational]


def curve_period(s, t, z):
    return scale(t - s, z)


def graph(d):
    # T, R in the ordered basis a a', b a', a b', b b'.
    # Test the graph formulas on the cross terms by restriction.
    for A, B in [((0, 1, -1, 0), ((1, 0), (0, 1))), ((1, 0, 0, d), ((0, -d), (1, 0)))]:
        for j in range(4):
            i = j & 1
            q = B[j // 2]
            assert -((-1) ** j.bit_count()) * A[3 ^ j] == (q[1] if i == 0 else -q[0])
    # The two coordinate faces remove the degree-one same-curve restrictions.
    return [[-2 * d, 0], [0, -2]]


def product_coeff(j, k, eps, omit=None):
    """One b-mask j and one copy mask k. Integrate over the surface origins."""
    # Push forward through 4 divisor kernels, first all old, then new.
    out = ZERO
    for h in range(16):
        if any(((h >> i) & 3) in (0, 3) for i in (0, 2)):
            continue
        s = (-1) ** ((h & 1) + ((h >> 2) & 1))
        v = scale(s, ONE)
        for i, z in enumerate([I, I, U, U]):
            key = ((h >> i) & 1) + 2 * ((j >> i) & 1)
            q = [ONE, scale(eps[i], z), scale(-eps[i], z), power(R, i // 2 * 2)][key]
            if omit == i:
                # A missing kernel cannot supply its old or new degree-one leg.
                v = ZERO
                break
            v = times(v, q, R if k >> i & 1 else ONE)
        out = add(out, v)
    return out


def test_switch():
    # Physical signs at labels 1,1,c,c and their simultaneous conjugates.
    signs = (1, -1, -1, 1)
    fields = (I, I, U, U)
    eps = (1, -1, 1, -1)
    curves = [curve(d, t, a) for d, t, a in zip((1, 1, 2, 2), signs, fields)]
    types = [
        tuple(t * i * (1 if d < 2 else r) for d, t in enumerate(signs))
        for i, r in product((1, -1), repeat=2)
    ]
    assert all(a + b == c + d == 0 for a, b, c, d in types)
    assert len(set(zip(*types))) == 4
    for j in range(4):
        e = list(eps)
        e[j] *= -1
        assert mul(curve_period(*e[:2], I), curve_period(*e[2:], U)) == ZERO
    period = mul(curve_period(*eps[:2], I), curve_period(*eps[2:], U))
    assert period == scale(-4, R) and scale(-1, period) == scale(4, R)
    gram = [graph(1), graph(2)]
    counts = []
    generators = []
    observations = []
    for k in range(16):
        T = []
        for j in range(16):
            val = power(R, k.bit_count())
            for i, z in enumerate(fields):
                if j >> i & 1:
                    val = mul(val, scale(-eps[i], z))
            # Direct divisor product and the surface with all 4 kernels.
            pair_C = [ONE, scale(-1, I), I, ONE][j % 4]
            pair_D = [ONE, scale(-1, U), U, scale(2, ONE)][j // 4]
            assert val == times(pair_C, pair_D, power(R, k.bit_count()))
            assert product_coeff(j, k, eps) == mul(period, val)
            T.append(val)
        if not k:
            assert [T[j] for j in (0, 1, 5, 4)] == [
                ONE,
                scale(-1, I),
                scale(-1, R),
                scale(-1, U),
            ]
        rows = []
        for g in range(4):
            w_C = [0, 1, -1, 0] if g & 1 else [1, 0, 0, 1]
            w_D = [0, 1, -1, 0] if g & 2 else [1, 0, 0, 2]
            w = [w_C[j % 4] * w_D[j // 4] for j in range(16)]
            q = add(
                *(scale(c * (-1) ** j.bit_count(), T[j ^ 15]) for j, c in enumerate(w))
            )
            assert sum(bool(a) for a in q) == 1
            rows.append(q)
            observations.append(q)
        counts.append([sum(bool(x[h]) for x in T) for h in range(4)])
        generators.append(rows)
    for skip in range(4):
        assert all(product_coeff(j, 0, eps, skip) == ZERO for j in range(16))
    steps = [gcd(*col) for col in zip(*observations)]
    assert steps == [8, 8, 4, 4]
    # The 4 returned columns of the original (unrescaled) surface.
    image = list(zip(*(mul(period, b) for b in (ONE, I, R, U))))
    synthesis = [gcd(*c) for c in zip(*image)]
    assert synthesis == [4, 4, 8, 8]
    joint = [a * b for a, b in zip(synthesis, steps)]
    assert joint == [32] * 4
    # The map B->Ref is the first 4 coordinate probes with signs corrected.
    # Ref->B uses the complete columns. Check a full integral round trip.
    for v in [(1, -2, 3, 7), ONE, I, R, U]:
        reads = [sum(a * b for a, b in zip(w, v)) for w in generators[0]]
        answer = [
            sum(r * 8 // w[i] for r, w in zip(reads, generators[0]) if w[i])
            for i in range(4)
        ]
        assert tuple(answer) == scale(8, v)
    return {
        "types": types,
        "pullbacks_transposed": curves,
        "gram": gram,
        "surface": period,
        "reversed": scale(-1, period),
        "ambient_minor": [0, 1, 5, 4],
        "coefficients": list(map(sum, zip(*counts))),
        "pushed": image,
        "read_first": generators[0],
        "read_second": generators[1],
        "read_steps": steps,
        "surface_steps": synthesis,
        "surface_round_trip": joint,
        "crossed": [a * b for a, b in zip(steps, reversed(synthesis))],
        "least": 8,
        "flipped_zero": 4,
        "omitted_zero": 4,
    }


def negative():
    # Rational conditions r=-sqrt(2) q, s=sqrt(2) p in basis 1,sqrt(2).
    rows = [[0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1], [-1, 0, 0, 0]]
    assert sorted(tuple(map(abs, w)) for w in rows) == sorted([ONE, I, R, U])
    p = power(curve_period(1, -1, U), 2)
    assert p == scale(-8, ONE)
    return {"period": p, "conditions": rows, "map_dimension": 0}


def smallest():
    # Sign functions on m representatives, unordered sides.
    counts = []
    for m in range(1, 5):
        sides = {}
        labels = list(product((-1, 1), repeat=m))
        for i, a in enumerate(labels):
            for b in labels[i:]:
                v = add(a, b)
                sides[v] = sides.get(v, 0) + 1
        trivial = sides[(0,) * m]
        counts.append(
            [
                m,
                trivial * (trivial - 1) // 2,
                sum(v * (v - 1) // 2 for a, v in sides.items() if any(a)),
            ]
        )
    return counts


def run(times, inputs):
    return {
        "control": square(),
        "failed_C_to_D": negative(),
        "higher": test_switch(),
        "non_permutations": smallest(),
    }
