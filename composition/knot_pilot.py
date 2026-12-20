"""Exact three-strand experiments for the XXVI scope assessment.

Words use a,b for Work 65 generators and upper case for inverses.
Products and concatenation are in written order.
"""

from itertools import combinations, count, product
from math import isqrt

from .route_words import commutator, magnus

IDENTITY = (1, 0, 0, 1)
A = (1, 1, 0, 1)
B = (1, 0, -1, 1)


def mul(m, n):
    a, b, c, d = m
    e, f, g, h = n
    return a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h


def inv(m):
    a, b, c, d = m
    return d, -b, -c, a


def matrix(word):
    m = IDENTITY
    for letter in word:
        m = mul(m, GENERATORS[letter])
    return m


GENERATORS = dict(a=A, b=B, A=inv(A), B=inv(B))
X, Y = matrix("aa"), matrix("bb")
Z = "ab" * 3
K = "ba"
GRID = (K, K + "aa", K + "bb", K + "aabb")
TRIPLE = (K, K + Z + "a" * 6, K + "bb")
PURE = {"x": X, "y": Y, "X": inv(X), "Y": inv(Y)}


def closure(m):
    return abs(2 - m[0] - m[3])


def observe(m, panel):
    return tuple(closure(mul(m, suffix)) for suffix in panel)


def decode(readings):
    """Invert the three absolute values. Reject any inconsistent input."""
    if len(readings) != 3 or any(v <= 0 or v % 2 == 0 for v in readings):
        raise ValueError("need three positive odd determinants")
    u, v, w = readings
    # The first two signed values agree mod 4 and their sum is 4 mod 6.
    if (u - v) % 4:
        v = -v
    if (u - w) % 4 == 0:
        w = -w
    if (u + v) % 6 == 2:
        u, v, w = -u, -v, -w
    if (u + v) % 6 != 4:
        raise ValueError("no valid choice of signs")
    b, c, trace = (w - u) // 2, (u + v - 4) // 6, 2 - u
    disc = trace**2 - 4 * (1 + b * c)
    if disc < 0 or isqrt(disc) ** 2 != disc:
        raise ValueError("invalid discriminant")
    a = (trace + isqrt(disc)) // 2
    if a % 2 == 0:
        a = trace - a
    if b % 2 == 0 or c % 2 == 0:
        raise ValueError("wrong endpoint permutation")
    return mul((a, b, c, trace - a), inv(matrix(K)))


def two_probe_collision(k, second):
    """Both histories give the first answer of the empty braid, for any second choice."""
    h = mul(inv(k), second)
    if h in (IDENTITY, matrix(Z)):
        h = X
    n = k
    if mul(h, k) == mul(k, h):
        n = mul(mul(X, k), inv(X))
    partner = mul(mul(h, n), inv(h))
    m, other = (mul(v, inv(k)) for v in (n, partner))
    assert m != other and observe(m, (k, second)) == observe(other, (k, second))
    assert closure(k) == closure(n)
    assert all(tuple(x % 2 for x in t) == IDENTITY for t in (m, other))
    return m, other


def histories(limit):
    """Both central signs of reduced words on X,Y through the given length."""
    layer = [("", IDENTITY)]
    for depth in range(limit + 1):
        for word, m in layer:
            yield word, m
            yield "z" + word, tuple(-x for x in m)
        if depth < limit:
            layer = [
                (word + s, mul(m, r))
                for word, m in layer
                for s, r in PURE.items()
                if not word.endswith(s.swapcase())
            ]


def equal_diagonal(u, v):
    """Matrix of x^u y^v x^u, without expanding the braid word."""
    a = 1 - 4 * u * v
    return a, 2 * u * (1 + a), -2 * v, a


def redundant_panel(size):
    """Any three rows work. Optimize reading count only, not word lengths."""
    if size < 3:
        raise ValueError("need at least three readings")
    primes = (p for p in count(size + 1) if all(p % i for i in range(2, isqrt(p) + 1)))
    base = next(primes)
    residues = [[(base, i, 1)] for i in range(size)]
    for i, j in combinations(range(size), 2):
        q = next(primes)
        residues[i].append((q, 0, 1))
        residues[j].append((q, (q - 1) // 2, -1))
    result = []
    for row in residues:
        u, v, modulus = 0, 0, 1
        for q, x, y in row:
            inv_mod = pow(modulus, -1, q)
            u += modulus * ((x - u) * inv_mod % q)
            v += modulus * ((y - v) * inv_mod % q)
            modulus *= q
        result.append((u, v))
    return result


def check_redundancy(parameters, histories_to_test):
    panel = [mul(matrix(K), equal_diagonal(*p)) for p in parameters]
    vectors = [observe(m, panel) for _, m in histories_to_test]
    for i, j, k in combinations(range(len(panel)), 3):
        assert len({(v[i], v[j], v[k]) for v in vectors}) == len(vectors)
    return parameters


def run():
    assert matrix("aba") == matrix("bab") and matrix(Z) == (-1, 0, 0, -1)
    grid, triple = (tuple(map(matrix, panel)) for panel in (GRID, TRIPLE))
    assert all(tuple(v % 2 for v in m) == (1, 1, 1, 0) for m in grid + triple)
    seen, signatures = set(), set()
    deleted = [{} for _ in grid]
    examples = {}
    for word, m in histories(7):
        assert m not in seen
        seen.add(m)
        ans = observe(m, grid)
        assert ans not in signatures
        signatures.add(ans)
        assert decode(observe(m, triple)) == m
        for i, index in enumerate(deleted):
            key = ans[:i] + ans[i + 1 :]
            if key in index:
                examples.setdefault(GRID[i], (index[key], (word, ans)))
            else:
                index[key] = (word, ans)
    assert len(examples) == 4
    pair = mul(X, Y), mul(Y, X)
    continuations = {"": IDENTITY, **PURE, "xy": pair[0], "ba": matrix(K)}
    values = {w: [closure(mul(t, s)) for t in pair] for w, s in continuations.items()}
    ordered = magnus(commutator((1,), (2,)), 2)
    assert ordered == {(): 1, (0, 1): 1, (1, 0): -1}
    comm = mul(pair[0], inv(pair[1]))
    probes = sorted({mul(matrix(s), m) for s in ("ab", "ba") for _, m in histories(2)})
    for k, second in product(probes, repeat=2):
        two_probe_collision(k, second)
    return dict(
        matrices=len(seen),
        grid=GRID,
        omitted=examples,
        triple=TRIPLE,
        one_erasure=check_redundancy([(0, 1), (3, 1), (1, -1), (-2, -1)], histories(7)),
        one_error=check_redundancy(redundant_panel(5), histories(7)),
        ordered_probe_pairs=len(probes) ** 2,
        continuations=values,
        commutator=comm,
        commutator_closure=closure(comm),
    )
