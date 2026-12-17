"""Marked polynomial presentation maps, a cubic join and a loop control."""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, gcd

from exact_linalg import Z, determinant, matrix_multiply, transpose


def _valuation(x):
    if not x:
        raise ValueError("use a nonzero determinantal divisor")
    v = 0
    while x % 3 == 0:
        v += 1
        x //= 3
    return v


def _g(power):
    return [comb(power, i)*(-3)**(power-i) for i in range(power+1)]


def _convolve(a, b):
    values = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            values[i+j] += x*y
    return values


def marked_map(u, v, power=2):
    """Solve v-u = a*x^power + b*(x-3)^power with both end maps fixed."""
    g = _g(power)
    b = []
    for i in range(power):
        rhs = (v-u if i == 0 else 0)-sum(b[j]*g[i-j] for j in range(i))
        x = Fraction(rhs, g[0])
        if x.denominator % 3 == 0:
            return None
        b.append(x)
    bg = _convolve(b, g)
    a = [-x for x in bg[power:]]
    if bg[:power] != [v-u]+[0]*(power-1):
        raise ArithmeticError("failed coefficient comparison")
    return a, b


def check_map(u, v, maps, power, order, h, precision, scale=1, marked=True):
    """Check L C_u = C_v R and the end maps on every quotient basis vector.

    Use the basis T^j x^i, x=T^h-3, ordered in blocks j. Only coefficients
    of degrees below order remain. All entries use the same local ring.
    """
    if h < 1 or order < 1 or precision < 1 or scale % 3 == 0:
        raise ValueError("invalid stage or nonunit")
    modulus = 3**precision
    a, b = maps
    if marked and (scale-1) % modulus:
        return False

    def apply(poly, i, j):
        col = [0]*(h*order)
        for k, x in enumerate(poly[:order-i]):
            col[(k+i)*h+j] = x.numerator*pow(x.denominator, -1, modulus) % modulus
        return col

    # L = [[scale,b],[0,1]], R = [[scale,-a],[0,1]].
    # On first summands the maps are scale. Both quotients are identities.
    f = [0]*power+[1]
    g = _g(power)
    for j, i in product(range(h), range(order)):
        if apply([scale*u], i, j) != [(x-y-z) % modulus for x, y, z in zip(
                apply([v], i, j), apply(_convolve(a, f), i, j),
                apply(_convolve(b, g), i, j))]:
            return False
    return True


def profile(power, order, u):
    """Smith exponents at three of the nonzero block, computed by minors."""
    if not 1 <= order <= power:
        raise ValueError("the first block must vanish")
    g = _g(power)
    rows = [[u*int(i == j) for j in range(order)] for i in range(order)]
    rows += [[g[i-j] if i >= j else 0 for j in range(order)] for i in range(order)]
    prev, exponents = 1, []
    for k in range(1, order+1):
        d = 0
        for rs in combinations(rows, k):
            for js in combinations(range(order), k):
                d = gcd(d, determinant([[r[j] for j in js] for r in rs], Z))
        exponents.append(_valuation(d//prev))
        prev = d
    return dict(exponents=exponents, index_at_three=3**sum(exponents),
                norm_squared=sum(x*x for row in rows for x in row))


def join():
    """Swap two letters in all slots. Track top cycles in the difference basis."""
    words = tuple(product(range(3), repeat=3))
    swap = (1, 0, 2, 3)
    image = [words.index(tuple(swap[x] for x in w)) for w in words]
    if sorted(image) != list(range(27)):
        raise ArithmeticError("top map is not a permutation")
    # e_i-e_3 in each slot maps to e_swap(i)-e_3. Word differences in
    # each symmetric fibre generate the kernel of commutativization.
    fibres = {}
    for w in words:
        fibres.setdefault(tuple(sorted(w)), []).append(w)
    pairs = [(group[0], w) for group in fibres.values() for w in group[1:]]
    for a, b in pairs:
        if sorted(words[image[words.index(a)]]) != sorted(words[image[words.index(b)]]):
            raise ArithmeticError("map fails to preserve the polynomial kernel")
    alternating = {}
    for p in permutations(range(4)):
        sign = (-1)**sum(p[i] > p[j] for i, j in combinations(range(4), 2))
        alternating[p[:3]] = sign
    for i, j, k in product(range(4), repeat=3):
        value = alternating.get((i, j, k), 0)
        if value != -alternating.get((swap[i], swap[j], swap[k]), 0):
            raise ArithmeticError("wrong orientation")
        if value + alternating.get((j, i, k), 0):
            raise ArithmeticError("first derivative visible")
        if sum(alternating.get((i, j, v), 0) for v in range(4)):
            raise ArithmeticError("nonzero boundary")
    return dict(top_image=image, kernel=len(pairs), norm_squared=len(alternating),
                mixed=alternating[0, 1, 2])


def controls():
    tower = {}
    for power in (2, 3):
        threshold = 3**(power+1)
        maps = marked_map(0, threshold, power)
        if not maps or marked_map(0, threshold//3, power) is not None:
            raise ArithmeticError("unexpected extension threshold")
        for h, s, order in product((1, 3, 9), (1, 2, 3, 4, 5), range(1, 2*power+1)):
            if not check_map(0, threshold, maps, power, order, h, s):
                raise ArithmeticError("invalid marked map")
        tower[power] = dict(a=maps[0], b=maps[1], profiles={
            order: {u: profile(power, order, u) for u in (0, 1, 3, 9, 27, 81)}
            for order in range(1, power+1)})
    for marked in (True, False):
        if check_map(1, 2, ([0], [0]), 2, 2, 3, 4, 2, marked) == marked:
            raise ArithmeticError("end marks ignored")
    a = [[2, 0], [0, 1]]
    moments = []
    for m in (a, a[::-1]):
        left = matrix_multiply(m, transpose(m), Z)
        right = matrix_multiply(transpose(m), m, Z)
        moments.append([[x-y for x, y in zip(l, r)] for l, r in zip(left, right)])
    return dict(tower=tower, join=join(), moments=moments)
