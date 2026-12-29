"""Local and joint conjugacy for a tame D4 pair. Exact signed permutations and Pfaffians."""

from collections import Counter
from itertools import combinations, product

# g = (a,b,e) denotes delta(a,b) tau^e with tau acting by inversion.
G = tuple(product(range(4), range(4), range(2)))
I = tuple(range(1, 9))


def times(g, h):
    a, b, e = g
    x, y, f = h
    return (a + (-1) ** e * x) % 4, (b + (-1) ** e * y) % 4, e ^ f


def inv(g):
    a, b, e = g
    return (a if e else -a) % 4, (b if e else -b) % 4, e


# Column j of A is sign(A[j]) times basis vector |A[j]| (one-based).
def mul(a, b):
    return tuple(a[k - 1] if k > 0 else -a[-k - 1] for k in b)


def det(a):
    s = sum(t < 0 for t in a) + sum(abs(i) > abs(j) for i, j in combinations(a, 2))
    return (-1) ** s


def plane(i, h, flip):
    a, b = 2 * i + 1, 2 * i + 2
    x, y = ((a, b), (b, -a), (-a, -b), (-b, a))[h % 4]
    return x, (-y if flip else y)


def rho(g):
    a, b, e = g
    return sum((plane(i, h, e) for i, h in enumerate((a, b, a + b, a - b))), ())


def mirror(i, h):
    return I[: 2 * i] + plane(i, h, 1) + I[2 * i + 2 :]


D = mirror(0, 0)
MIRRORS = [mirror(i, h) for i, h in product(range(4), repeat=2)]


def twist(a):
    return mul(mul(D, a), D)


def both(a):
    return a, tuple(-k for k in a)


def skew(a, weighted=True):
    t = sum((k == j) - (k == -j) for j, k in enumerate(a, 1))
    if not weighted:
        t = 1
    b = [[0] * len(a) for _ in a]
    for i, k in enumerate(a):
        j = abs(k) - 1
        b[j][i] += t if k > 0 else -t
        b[i][j] -= t if k > 0 else -t
    return b


def pf(m):
    """Expand on the first row. No block-structure assumption."""
    if not m:
        return 1
    return sum(
        (-1) ** (j + 1)
        * m[0][j]
        * pf([r[1:j] + r[j + 1 :] for r in m[1:j] + m[j + 1 :]])
        for j in range(1, len(m))
        if m[0][j]
    )


def joint(x, y, weights=(1, 2, 4)):
    ks = (skew(x), skew(y), skew(mul(x, y)))
    return pf(
        [
            [sum(c * a for c, a in zip(weights, col)) for col in zip(*rows)]
            for rows in zip(*ks)
        ]
    )


def triple(g, h, k):
    return joint(rho(times(h, inv(g))), rho(times(k, inv(g))))


def witness(*args):
    """A *single* determinant +1 conjugator between the two restrictions."""
    for r in MIRRORS:
        a = mul(D, r)
        if all(mul(a, rho(g)) == mul(twist(rho(g)), a) for g in args):
            assert det(a) == 1
            return a
    return None


def predicted(g, h):
    a, b, e = g
    c, d, f = h
    if e or f or (a * d - b * c) % 2 == 0:
        return 0
    u, v = [
        w for w, (i, j, _) in zip((1, 2, 4), (g, h, times(g, h))) if (i + j) % 2 == 1
    ]
    return 256 * u * v * abs(u * u - v * v)


def mixed(x, y):
    """[u²v²] Pf(u(X-Xt) + v(Y-Yt)) over the integers by even part."""
    m, n = skew(x, False), skew(y, False)

    def val(t):
        return pf([[a + t * b for a, b in zip(s, r)] for s, r in zip(m, n)])

    top = val(1) + val(-1)
    assert top % 2 == 0
    return top // 2 - pf(m) - pf(n)


def uniform(x, y):
    z = mul(x, y)
    return mixed(x, y) - mixed(y, z)


def weights_from_moments():
    # Candidates for the four inverse pairs of A-weights. At order-two
    # characters allow repetitions (self-dual scalar characters).
    weights = list(product(range(4), repeat=2))
    real = [w for w in weights if all(a % 2 == 0 for a in w)]
    complexes = [(i, j) for i, j in weights if (i, j) < ((-i) % 4, (-j) % 4)]

    def tr(w, a, b):
        i, j = w
        return (1, 0, -1, 0)[(i * a + j * b) % 4]

    def enum(chars, bound):
        if not chars:
            if bound == 0:
                yield ()
            return
        cost = 1 if chars[0] in real else 2
        for n in range(0, bound + 1, cost):
            for rest in enum(chars[1:], bound - n):
                yield (n,) + rest

    filters = [(1, 0, 2), (0, 1, 2), (2, 0, -4), (0, 2, -4), (2, 2, 0), (1, 1, 0)]
    hist = [0] * (len(filters) + 1)
    good = []
    names = real + complexes
    for mult in enum(names, 8):
        hist[0] += 1
        for k, (a, b, t) in enumerate(filters):
            if sum(n * tr(w, a, b) for n, w in zip(mult, names)) != t:
                break
            hist[k + 1] += 1
        else:
            good.append([w for n, w in zip(mult, names) for _ in range(n // 2)])
    assert len(good) == 1 and set(good[0]) == {(1, 0), (0, 1), (1, 1), (1, 3)}
    return {
        "trace_constraints": filters,
        "remaining_dimensions": hist,
        "characters_up_to_sign": good[0],
    }


def census():
    assert len({x for g in G for x in both(rho(g))}) == 64
    for g in G:
        assert det(rho(g)) == 1 and witness(g)
        assert mul(rho(g), rho(inv(g))) == I
    values = Counter()
    integral = Counter()
    two_term = 0
    for g, h in product(G, repeat=2):
        x, y = rho(g), rho(h)
        assert mul(x, y) == rho(times(g, h))
        assert mul(twist(x), twist(y)) == twist(rho(times(g, h)))
        j = joint(x, y)
        assert joint(twist(x), twist(y)) == -j
        assert all(joint(u, v) == j for u, v in product(both(x), both(y)))
        assert (j == 0) == bool(witness(g, h))
        assert abs(j) == predicted(g, h)
        f = uniform(x, y)
        assert abs(f) in ((16, 32) if j else (0,))
        assert uniform(twist(x), twist(y)) == -f
        assert all(uniform(u, v) == f for u, v in product(both(x), both(y)))
        integral[f] += 1
        values[j] += 1
        two_term += joint(x, y, (1, 2, 0)) != 0
    assert (1024 - values[0], two_term) == (96, 32)
    # Exhaust based triples in the abstract group via their two ratios.
    triple_count = Counter(
        (times(h, inv(g)), times(k, inv(g))) for g, h, k in product(G, repeat=3)
    )
    assert len(triple_count) == len(G) ** 2 and set(triple_count.values()) == {len(G)}
    assert triple((0, 0, 1), (1, 0, 1), (0, 1, 1)) == -1536
    return {
        "integral_lifts": 64,
        "projective_image": len(G),
        "pairs_with_single_conjugator": values[0],
        "mixed_values": {str(k): v for k, v in integral.items()},
        "ratio_pair_values": {str(k): v for k, v in values.items()},
        "detected_by_omitting_product": two_term,
        "triples_with_distinct_values": sum(
            triple_count[g, h] for g, h in triple_count if predicted(g, h)
        ),
    }


def projective_center():
    weights = {
        (t * u % 4, t * v % 4)
        for u, v in [(1, 0), (0, 1), (1, 1), (1, -1)]
        for t in (-1, 1)
    }
    translations = [
        z
        for z in product([0, 2], repeat=2)
        if all(((a + z[0]) % 4, (b + z[1]) % 4) in weights for a, b in weights)
    ]
    assert len(weights) == 8 and translations == [(0, 0)]
    lifts = {
        ls for ls in product(range(4), repeat=4) if len({2 * l % 4 for l in ls}) == 1
    }
    z = {min(ls, tuple((l + 2) % 4 for l in ls)) for ls in lifts}
    assert (len(lifts), len(z)) == (32, 16)
    return {
        "weight_translations": translations,
        "centralizer_lifts": len(lifts),
        "centralizer": len(z),
    }


def ratio(s, a, q):
    return (s - a) * pow((s + a) % q, -1, q) % q


def split_frob(s, c, q, omega):
    roots = [pow(omega, j, q) for j in range(4)]
    assert len(set(roots)) == 4 and pow(omega, 4, q) == 1
    return tuple(roots.index(pow(ratio(s, a, q), (q - 1) // 4, q)) for a in (1, c)) + (
        0,
    )


def inert_frob(t, c, q):
    """F_{q^2} in basis 1,s, s^2=t. Extract actual parities for an inert point."""
    assert pow(t, (q - 1) // 2, q) == q - 1

    def times2(x, y):
        return (x[0] * y[0] + t * x[1] * y[1]) % q, (x[0] * y[1] + x[1] * y[0]) % q

    def power(x, n):
        r = (1, 0)
        for _ in range(n):
            r = times2(r, x)
        return r

    def parity(a):
        denom = pow((a * a - t) % q, -1, q)
        frac = times2((-a, 1), (a * denom, -denom))
        assert times2(frac, (a, 1)) == ((-a) % q, 1)
        v = power(frac, (q + 1) // 2)
        assert v[1] == 0 and v[0] == -pow((a * a - t) % q, (q - 1) // 2, q) % q
        return [1, q - 1].index(v[0])

    return parity(1), parity(c), 1


def choices(g):
    return {times(times(h, g), inv(h)) for h in G}


def curve(q, c, omega):
    assert q % 4 == 1 and c * c % q not in (0, 1)
    squares = {s * s % q for s in range(q)}
    split = {}
    inert = {}
    for t in range(q):
        if t in (0, 1, c * c % q):
            continue
        if t in squares:
            s = min(s for s in range(q) if s * s % q == t)
            g = inv(split_frob(s, c, q, omega))
            assert split_frob(-s, c, q, omega) == g
            split[t] = g
        else:
            g = inert_frob(t, c, q)
            assert len(choices(g)) == 4
            inert[t] = g
    ram = []
    for i, (s, a) in enumerate([(1, c), (c, 1)]):
        residual = ratio(s, a, q)
        phase = pow(residual, (q - 1) // 4, q)
        order = next(j for j in (1, 2, 4) if pow(phase, j, q) == 1)
        subgroup = [g for g in G if not g[2] and (g[1 - i] * order) % 4 == 0]
        assert len(subgroup) == 4 * order
        assert bool(witness(*subgroup)) == (order < 4)
        ram.append(
            {
                "s": s,
                "t": s * s % q,
                "residue": residual,
                "phase": phase,
                "order": order,
                "decomposition": len(subgroup),
                "conjugator": witness(*subgroup),
            }
        )
    return {
        "split": {str(t): x for t, x in split.items()},
        "inert_parities": {str(t): x for t, x in inert.items()},
        "ramified_quartics": ram,
    }


def run():
    good = curve(17, 3, 4)
    bad = curve(13, 5, 5)
    assert all(r["decomposition"] == 8 for r in good["ramified_quartics"])
    assert bad["ramified_quartics"][0]["decomposition"] == 16
    assert {pow(a, 4, 17) for a in range(17)} >= {1, 16}
    assert [good["split"][str(t)] for t in (8, 16)] == [(1, 0, 0), (0, 1, 0)]
    cosets = [choices(good["inert_parities"][str(t)]) for t in (6, 3, 7)]
    assert all(g in cs for g, cs in zip([(0, 0, 1), (1, 0, 1), (0, 1, 1)], cosets))
    values = Counter()
    for gs in product(*cosets):
        assert all(witness(g, h) for g, h in combinations(gs, 2))
        values[triple(*gs)] += 1
    assert set(values) == {1536, -1536} and sum(values.values()) == 64
    return {
        "group": census(),
        "center": projective_center(),
        "weight_search": weights_from_moments(),
        "F17": good,
        "F13_control": bad,
        "marked_inert_6_3_7": {str(k): v for k, v in values.items()},
    }
