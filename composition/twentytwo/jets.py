"""One common intertwinement across all marked endpoints and Witt truncations."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb

from .. import jets as prior
from .. import witt


def threshold(d, r):
    # v_3 of the smallest scalar clearing (x-3)^(-d) in Z_(3)[x]/x^r.
    return max(d+j-prior._valuation(comb(d+j-1, j)) for j in range(r))


def smith(d, r, u):
    """Eliminate by minimal local valuation, taking no inverses of nonunit quotients."""
    g = prior._g(d)
    m = [[Fraction(u*int(i == j)) for j in range(r)] for i in range(r)]
    m += [[Fraction(g[i-j] if i >= j else 0) for j in range(r)] for i in range(r)]
    answers = []
    while m[0]:
        v, i, j = min((prior._valuation(x.numerator), i, j)
                      for i, row in enumerate(m) for j, x in enumerate(row) if x)
        answers.append(v)
        a = m.pop(i)
        for k, row in enumerate(m):
            c = row[j]/a[j]
            assert c.denominator % 3
            m[k] = [x-c*y for h, (x, y) in enumerate(zip(row, a)) if h != j]
    return answers


def intertwiners(d):
    levels = [threshold(d, r) for r in range(1, d+1)]
    e = levels[-1]
    maps = prior.marked_map(0, 3**e, d)
    assert maps and prior.marked_map(0, 3**(e-1), d) is None
    a, b = maps
    assert b == [Fraction((-1)**d * comb(d+j-1, j)*3**e, 3**(d+j)) for j in range(d)]
    profiles = []
    for r, k in enumerate(levels, 1):
        row = [smith(d, r, u) for u in (0, 1, 2, 3**d, 3**(e-1))]
        assert row[1] == row[2] and max(row[0]) == k
        assert row[3] == [min(t, d) for t in row[0]]
        assert row[4] == [min(t, e-1) for t in row[0]]
        if r in (1, d):
            for u, values in ((0, row[0]), (3**(e-1), row[4])):
                assert prior.profile(d, r, u)["exponents"] == values
        profiles.append(row)
    checks = Counter()
    for order, h, prec in product(range(1, 2*d+1), (1, 3, 9), (1, 2, 3, e, e+1)):
        assert prior.check_map(0, 3**e, maps, d, order, h, prec)
        assert prior.check_map(1, 2, ([0], [0]), d, order, h, prec, 2, False)
        assert not prior.check_map(1, 2, ([0], [0]), d, order, h, prec, 2, True)
        checks["map"] += 1
        # Both endpoints commute after reducing precision, jet order and pulling T to T^3.
        # Pullback sends the block (i,j) to (i,3j), independently of x.
        if order > 1 and h > 1 and prec > 1:
            for poly in (a, b):
                for i, j in product(range(order-1), range(h//3)):
                    def column(degree, modulus, tower, offset):
                        return {(i+k)*tower+offset: (x.numerator * pow(x.denominator,-1,modulus)) % modulus
                                for k, x in enumerate(poly) if i+k < degree}
                    high = column(order, 3**prec, h, 3*j)
                    low = column(order-1, 3**(prec-1), h//3, j)
                    assert {q: z % 3**(prec-1) for q,z in high.items() if q < h*(order-1)} == {
                        3*q: z for q, z in low.items()}
                    checks["bond"] += 1
    # In the scalar ring one can solve independently for each x.
    q = 3**(e+1)
    for x in range(q):
        if x % 3:
            scalar = x**d
        elif x % 9:
            scalar = x**d
        else:
            scalar = (x-3)**d
        divisor = 3**prior._valuation(scalar)
        assert 3**d % divisor == 0
        multiplier = (3**d // divisor)*pow(scalar//divisor, -1, q)
        assert (multiplier*scalar - 3**d) % q == 0
        checks["scalar"] += 1
    return dict(d=d, levels=levels, profiles=profiles, a=[int(x) for x in a],
                b=[int(x) for x in b], checks=checks)


def fields(s):
    """Extract first translations by differentiating the integral ghost equations."""
    out = []
    for i in range(s):
        row = []
        for j in range(s):
            f = Counter({(0,)*s: 1}) if i == j else Counter()
            for h in range(j):
                for ex, v in row[h].items():
                    x = list(ex)
                    x[h] += 3**(j-h)-1
                    f[tuple(x)] -= v
            row.append({k: v % 3 for k,v in f.items() if v % 3})
        out.append(row)
    return out


def balanced(x, s):
    slots = []
    for j in range(s):
        a = (x+1) % 3 - 1
        slots.append(a)
        x = (x-a)//3
    return slots


def ghost_result(a, b, mul):
    """Lift via integral ghost equations, keeping enough precision for the top digit."""
    n = len(a)
    A = B = 0
    z = []
    for h in range(n):
        base = 3**h
        A += a[h]*base
        B += b[h]*base
        total = A*B if mul else A+B
        for j, y in enumerate(z):
            total -= 3**j * pow(y, 3**(h-j), 3**(n-j))
        assert total % base == 0
        z.append((total//base) % 3**(n-h))
    return sum(((x+1)%3 - 1)*3**j for j,x in enumerate(z)) % 3**n


def run(times, inputs):
    derivative = []
    for s in range(2, 7):
        a = fields(s)
        if s <= 4:
            assert a == witt.translations(3, witt.ghost_addition(3, s))
        for i, j in product(range(s), repeat=2):
            assert witt.iterate(3, a[i], witt._unit(s,j)) == (a[i+1][j] if i+1 < s else {})
        if s > 2:
            for i, j in product(range(s-1), repeat=2):
                assert a[i][j] == {(*k,0): v for k,v in fields(s-1)[i][j].items()}
        derivative.append([s, sum(len(poly) for f in a for poly in f), len(a[0][-1])])
    data = []
    for s in range(2, 7):
        modulus = 3**s
        reps = [balanced(x,s) for x in range(modulus)]
        changed = 0
        for x, y in product(range(modulus), repeat=2):
            add = ghost_result(reps[x], reps[y], False)
            mul = ghost_result(reps[x], reps[y], True)
            assert add == (x+y)%modulus and mul == x*y%modulus
            if s == 2:
                assert witt.section(3, x) == tuple(d % 3 for d in reps[x])
            shared = add*x % modulus
            fresh = add*(x+modulus//3) % modulus
            assert shared == (x*x+mul)%modulus
            assert (fresh-shared) % (modulus//3) == 0
            changed += shared != fresh
        assert 3*changed == 2*modulus**2
        data.append([s, modulus**2, changed])
    return dict(marked=[intertwiners(d) for d in range(2, 6)], derivatives=derivative, witt=data)
