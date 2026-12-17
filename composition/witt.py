"""Small exact marked extensions and ordinary p-typical Witt polynomials."""
from functools import lru_cache
from itertools import product
from math import comb, isqrt


@lru_cache(maxsize=32)
def check_prime(p):
    if type(p) is not int or p < 2 or any(p % k == 0 for k in range(2, isqrt(p)+1)):
        raise ValueError("prime required")


def delta(p, n):
    check_prime(p)
    return (n - n**p) // p


def carry(p, a, b):
    check_prime(p)
    return ((a+b)**p - a**p - b**p) // p


def section(p, n, m=1, *, full=False):
    """Graph over Z/p² if full, otherwise reduce the first slot to F_p."""
    check_prime(p)
    return n % (p*p if full else p), m*delta(p, n) % p


def add(p, left, right, m=1, *, full=False):
    a, u = left
    b, v = right
    return (a+b) % (p*p if full else p), (u+v-m*carry(p, a, b)) % p


def mul(p, left, right, *, full=False):
    check_prime(p)
    a, u = left
    b, v = right
    return a*b % (p*p if full else p), (pow(a, p, p)*v + pow(b, p, p)*u) % p


# Sparse Z[X_0,...,X_{s-1},Y_0,...,Y_{s-1}], with exponent tuples as keys.
# No identifications between different formal powers over a finite field.
def _accumulate(target, source, scalar=1):
    for ex, v in source.items():
        new = target.get(ex, 0) + scalar*v
        if new:
            target[ex] = new
        else:
            target.pop(ex, None)
    return target


def _divide(poly, divisor):
    if any(v % divisor for v in poly.values()):
        raise ArithmeticError("nonintegral coefficient")
    return {ex: v//divisor for ex, v in poly.items()}


def _product(a, b):
    result = {}
    for x, u in a.items():
        for y, v in b.items():
            e = tuple(i+j for i, j in zip(x, y))
            result[e] = result.get(e, 0) + u*v
    return {e: n for e, n in result.items() if n}


def _power(poly, n):
    if n == 1:
        return poly
    half = _power(poly, n//2)
    square = _product(half, half)
    return _product(square, poly) if n % 2 else square


def _unit(n, i):
    return tuple(int(k == i) for k in range(n))


def ghost_addition(p, length):
    """Solve w_n(S) = w_n(X) + w_n(Y) in integers, never in the residue field."""
    check_prime(p)
    if type(length) is not int or length < 1:
        raise ValueError("positive length required")
    result = []
    for n in range(length):
        poly = {}
        for j in range(n+1):
            power = p**(n-j)
            for i in (j, length+j):
                ex = tuple(x*power for x in _unit(2*length, i))
                _accumulate(poly, {ex: p**j})
            if j < n:
                _accumulate(poly, _power(result[j], power), -(p**j))
        result.append(_divide(poly, p**n))
    return result


def translations(p, sums):
    """Extract the coefficient of Y_i alone in S_j(X,Y) for every i,j."""
    s = len(sums)
    return [[{e[:s]: v % p for e, v in f.items()
              if e[s:] == _unit(s, i) and v % p} for f in sums] for i in range(s)]


def derive(p, field, poly):
    out = {}
    for e, n in poly.items():
        for i, power in enumerate(e):
            if power % p:
                de = e[:i] + (power-1,) + e[i+1:]
                _accumulate(out, _product({de: power*n}, field[i]))
    return {e: n % p for e, n in out.items() if n % p}


def iterate(p, field, ex):
    poly = {ex: 1}
    for _ in range(p):
        poly = derive(p, field, poly)
    return poly


def check_ghosts(p, length):
    previous = []
    sizes = []
    for s in range(1, length+1):
        sums = ghost_addition(p, s)
        weights = tuple(p**j for j in range(s))*2
        for j, poly in enumerate(sums):
            if any(sum(a*b for a, b in zip(e, weights)) != p**j for e in poly):
                raise ArithmeticError("incorrect weight")
            if j < s-1:
                padded = {e[:s-1] + (0,) + e[s-1:] + (0,): v
                          for e, v in previous[j].items()}
                if padded != poly:
                    raise ArithmeticError("addition fails truncation")
        fields = translations(p, sums)
        for i, field in enumerate(fields):
            for j in range(s):
                expected = fields[i+1][j] if i+1 < s else {}
                if iterate(p, field, _unit(s, j)) != expected:
                    raise ArithmeticError("wrong p-fold translation derivative")
        sizes.append(len(sums[-1]))
        previous = sums
    return sizes


def check_integral(p):
    """Two Theory 162 fixtures on Z[t], with phi(t) = t^p."""
    def correction(f):
        phi = {(i*p,): v for (i,), v in f.items()}
        return _divide(_accumulate(phi, _power(f, p), -1), p)

    for a, b in (({(0,): 1, (1,): 1}, {(0,): 2, (2,): 1}),
                 ({(1,): 2, (3,): 1}, {(0,): -1, (1,): 1})):
        da, db = correction(a), correction(b)
        total = _accumulate(a.copy(), b)
        diff = _accumulate(_power(total, p), _power(a, p), -1)
        cp = _divide(_accumulate(diff, _power(b, p), -1), p)
        if correction(total) != _accumulate(_accumulate(da.copy(), db), cp, -1):
            raise ArithmeticError("polynomial delta addition")
        expected = _accumulate(_product(_power(a, p), db), _product(_power(b, p), da))
        if correction(_product(a, b)) != _accumulate(expected, _product(da, db), p):
            raise ArithmeticError("polynomial delta multiplication")


def check_marked(p):
    check_prime(p)
    check_integral(p)
    sums = ghost_addition(p, 2)
    for i in range(1, p):
        if p*sums[1][(i, 0, p-i, 0)] != -comb(p, i):
            raise ArithmeticError("wrong carry coefficient")
    unit_field = translations(p, sums)[0]
    for m in range(p):
        field = [unit_field[0], {e: m*v % p for e, v in unit_field[1].items() if m*v % p}]
        for i, j in product(range(2*p+1), repeat=2):
            expected = {(i, j-1): m*j % p} if m*j % p else {}
            if iterate(p, field, (i, j)) != expected:
                raise ArithmeticError("marked derivation failed")
        for a, b in product(range(p*p), repeat=2):
            x, y = section(p, a, m, full=True), section(p, b, m, full=True)
            if (add(p, x, y, m, full=True) != section(p, a+b, m, full=True)
                    or mul(p, x, y, full=True) != section(p, a*b, m, full=True)):
                raise ArithmeticError("section failed")
            # In split coordinates the extra mark obeys the square-zero law.
            u, v = a % p, b % p
            x, y = (a, (x[1]+u) % p), (b, (y[1]+v) % p)
            for (z, w), split in ((add(p, x, y, m, full=True), u+v),
                                  (mul(p, x, y, full=True), a*v+b*u)):
                if (w-m*delta(p, z)-split) % p:
                    raise ArithmeticError("full law does not split")
        for c in range(1, p):
            def scale(x):
                return x[0], x[1]*c % p

            for a, b in product(range(p), repeat=2):
                x, y = (a, b), (b, a)
                if (scale(add(p, x, y, m)) != add(p, scale(x), scale(y), c*m)
                        or scale(mul(p, x, y)) != mul(p, scale(x), scale(y))):
                    raise ArithmeticError("frame change failed")
    return dict(pairs_per_mark=p**4, monomials=p*(2*p+1)**2)


def paired_rings(p, c):
    """t² = cp. Enumerate images p(a+bt) and the residual divided by p."""
    check_prime(p)
    defects = set()
    for a, b in product(range(p), repeat=2):
        u, v = p*a, p*b
        defects.add((((u*u + c*p*v*v - c*p)//p) % p, (2*u*v//p) % p))
    if defects != {(-c % p, 0)}:
        raise ArithmeticError("obstruction depends on the lift")
    return dict(class_vector=defects.pop(), lifts=p*p if c % p == 0 else 0)


def circuits(p):
    """Replay (x+y)x = x²+yx with shared inputs, then break one copy."""
    for a, b in product(range(p*p), repeat=2):
        x, y = section(p, a), section(p, b)
        left = mul(p, add(p, x, y), x)
        right = add(p, mul(p, x, x), mul(p, y, x))
        if left != right or left != section(p, (a+b)*a):
            raise ArithmeticError("circuit disagreement")
    x, y = section(p, 1), section(p, 0)
    return dict(shared=mul(p, add(p, x, y), x),
                independent=mul(p, add(p, x, y), section(p, 1+p)))
