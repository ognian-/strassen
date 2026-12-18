"""Campaign IX scope check. Count prime neighbours under a change of one digit."""

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, isqrt, lcm, sqrt
from pathlib import Path

from .campaign6 import report_json
from .parsimony import walsh
from .prime_search import sieve

CENTRE = 294001
WIDTH = 12
GROUPS = (1, 2, 3, 4)
BOUNDS = (2, 31, 97, 251)


def small_divisor(n, primes):
    """Return the first divisor, or zero for a prime, on the finite test range."""
    if n < 2:
        raise ValueError(n)
    for p in primes:
        if p * p > n:
            return 0
        if n % p == 0:
            return p
    if primes[-1] ** 2 <= n:
        raise ValueError("short prime list")
    return 0


def edits(n, base):
    """All same-length one-position replacements as signed increments."""
    if n < base or base < 2:
        raise ValueError("use a numeral with at least two digits")
    place = 1
    while place <= n:
        digit = n // place % base
        yield [(x - digit) * place for x in range(int(place * base > n), base) if x != digit]
        place *= base


def star(n, base, primes):
    axes = list(edits(n, base))
    if small_divisor(n, primes):
        raise ValueError("the centre must be prime")
    single = {u: small_divisor(n + u, primes) for row in axes for u in row}
    faces = Counter()
    example = None
    for a, b in combinations(axes, 2):
        for u, v in product(a, b):
            # Corners in the order 00, 10, 01, 11. Both new digits
            # are chosen before forming the Boolean square, for any base.
            f = [
                1,
                int(not single[u]),
                int(not single[v]),
                int(not small_divisor(n + u + v, primes)),
            ]
            mixed = walsh(f)[3]
            if mixed != f[0] - f[1] - f[2] + f[3]:
                raise ArithmeticError("mixed coefficient")
            faces[mixed] += 1
            if mixed == 2 and example is None:
                example = [n, n + u, n + v, n + u + v]
    return dict(
        base=base,
        singles=len(single),
        prime_neighbours=sorted(n + u for u, x in single.items() if not x),
        survive31=sum(x == 0 or x > 31 for x in single.values()),
        faces=sorted(faces.items()),
        return_example=example,
    )


def matched_faces(primes):
    """Two witnessed decimal squares in the first block with opposite signs."""
    faces = []
    for prefix in (2629, 2640):
        vertices = [100 * prefix + i for i in (1, 7, 31, 37)]
        divisors = [small_divisor(n, primes) for n in vertices]
        signs = walsh([int(not d) for d in divisors])
        if any(0 < d <= 97 for d in divisors):
            raise ArithmeticError("screen")
        faces.append(dict(vertices=vertices, divisors=divisors, walsh=signs))
    if [row["walsh"] for row in faces] != [[2, 0, 0, 2], [2, 0, 0, -2]]:
        raise ArithmeticError("matched margins")
    return faces


def support_orders(width, k):
    """Number of nonzero base-2^k frequency digits in each Walsh mask."""
    if k <= 0 or width % k:
        raise ValueError("incomplete digit")
    return [
        sum(bool(s & (((1 << k) - 1) << j)) for j in range(0, width, k)) for s in range(1 << width)
    ]


def spectral_edges(powers, orders, k, width):
    """Compressed quadratic form for unordered prime-prime edges."""
    b = 1 << k
    degree = (b - 1) * (width // k)
    weights = [0] * (width // k + 1)
    for w, power in zip(orders, powers, strict=True):
        weights[w] += power
    total = sum((degree - b * w) * power for w, power in enumerate(weights))
    edges, rem = divmod(total, 2 << width)
    if rem:
        raise ArithmeticError("fractional edge count")
    return edges, weights


def incidence(vertices, k, width):
    """Direct digit lines by zeroing one digit at a time."""
    degrees = dict.fromkeys(vertices, 0)
    for start in range(0, width, k):
        keep = ~(((1 << k) - 1) << start)
        counts = Counter(x & keep for x in vertices)
        for x in vertices:
            degrees[x] += counts[x & keep] - 1
    return sum(degrees.values()) // 2, sum(d * (d - 1) // 2 for d in degrees.values())


def moments(n, m, edges, wedges):
    """Randomly select exactly m of n vertices without replacement."""

    def inclusion(r):
        return Fraction(comb(m, r), comb(n, r)) if m >= r else Fraction(0)

    mu = edges * inclusion(2)
    second = mu + 2 * (wedges * inclusion(3) + (comb(edges, 2) - wedges) * inclusion(4))
    return mu, second - mu * mu


def panel(lo, hi, flags, orders):
    size = 1 << WIDTH
    if lo % size or hi % size:
        raise ValueError("unaligned blocks")
    totals = {k: [0] * (WIDTH // k + 1) for k in GROUPS}
    edges = Counter()
    means, variances = Counter(), Counter()
    for start in range(lo, hi, size):
        f = flags[0][start : start + size]
        pts = [i for i, x in enumerate(f) if x]
        powers = [x * x for x in walsh(f)]
        if sum(powers) != size * len(pts):
            raise ArithmeticError("Parseval")
        eligible = {
            q: [i for i, x in enumerate(flags[q][start : start + size]) if x] for q in BOUNDS
        }
        for k in GROUPS:
            value, weights = spectral_edges(powers, orders[k], k, WIDTH)
            if value != incidence(pts, k, WIDTH)[0]:
                raise ArithmeticError("line counts")
            edges[k] += value
            for j, count in enumerate(weights):
                totals[k][j] += count
            for q, v in eligible.items():
                mu, var = moments(len(v), len(pts), *incidence(v, k, WIDTH))
                means[k, q] += mu
                variances[k, q] += var

    def summary(k, q):
        mu, var = means[k, q], variances[k, q]
        return dict(
            screen=q,
            expected=round(float(mu), 3),
            sd=round(sqrt(var), 3),
            standardized=round(float(edges[k] - mu) / sqrt(var), 3),
        )

    return dict(
        interval=[lo, hi],
        blocks=(hi - lo) // size,
        primes=sum(flags[0][lo:hi]),
        rows=[
            dict(
                base=1 << k,
                edges=edges[k],
                power_by_order=totals[k],
                controls=[summary(k, q) for q in BOUNDS],
            )
            for k in GROUPS
        ],
    )


def archive_checks(root, primes):
    """Check concrete labels, shift identities and collisions independently."""

    if not __debug__:
        raise RuntimeError("archive checks require assertions")

    def read(name):
        return json.loads((root / f"theory189-{name}.json").read_text())

    # Archive position 0 is the most significant digit.
    mutations = read("digitally-delicate-factor-cover")["mutations"]
    expected = {CENTRE + d for axis in edits(CENTRE, 10) for d in axis}
    assert len(mutations) == len(expected) == 53 and {r["value"] for r in mutations} == expected
    for r in mutations:
        digits = list(str(CENTRE))
        assert int(digits[r["position"]]) == r["from"]
        digits[r["position"]] = str(r["to"])
        assert int("".join(digits)) == r["value"]
        assert small_divisor(r["value"], primes) == r["least_factor"] > 1 and not r["prime"]

    shifts = read("digit-shift-factorization")["rows"]
    for r in shifts:
        b, d, p, n = r["base"], r["digit"], r["parent"], r["N"]
        assert n == b * p + d and r["prime"] == (small_divisor(n, primes) == 0)
        if r["shift"] == "N-1":
            assert n - 1 == b * p
        elif r["shift"] == "N+1":
            assert n + 1 == b * (p + 1)
        else:
            assert d not in (1, b - 1)

    cases = read("finite-observer-blindness")["cases"]
    for r in cases:
        m = lcm(r["base"] ** r["suffix_digits"], *sieve(r["sieve_bound"]))
        assert not small_divisor(r["prime"], primes) and r["composite"] == r["prime"] * (1 + m)
        assert r["common_modulus"] == m
    tree = read("certificate-truncatable-tree")
    assert tree["levels"][0] == [2, 3, 5, 7]
    pairs = set()
    for r in tree["edges"]:
        n = r["child"]
        pairs.add((r["parent"], r["digit"]))
        assert n == 10 * r["parent"] + r["digit"] and r["prime"] == (small_divisor(n, primes) == 0)
        if not r["prime"]:
            assert n % r["witness"]["factor"] == 0 and 1 < r["witness"]["factor"] < n
    assert len(pairs) == len(tree["edges"]) and pairs == {
        (p, d) for level in tree["levels"][:-1] for p in level for d in (1, 3, 7, 9)
    }
    assert sorted(n for level in tree["levels"][1:] for n in level) == sorted(
        r["child"] for r in tree["edges"] if r["prime"]
    )
    return dict(
        mutations=len(mutations), shifts=len(shifts), collisions=len(cases), append_edges=len(pairs)
    )


def run():
    hi = 1 << 20
    # Every substitution at this centre is below 12^6 in the six bases.
    primes = sieve(2000)
    stars = [star(CENTRE, b, primes) for b in (2, 4, 8, 10, 12, 16)]
    flags = {}
    for q in (*BOUNDS, 0):
        v = bytearray(b"\x01") * hi
        v[0:2] = b"\x00\x00"
        for p in primes:
            if p > (q or isqrt(hi)):
                break
            v[p * p :: p] = bytes((hi - 1 - p * p) // p + 1)
        flags[q] = v
    orders = {k: support_orders(WIDTH, k) for k in GROUPS}
    panels = [panel(1 << j, 1 << (j + 1), flags, orders) for j in (18, 19)]
    return dict(
        centre=CENTRE, stars=stars, matched=matched_faces(primes), width=WIDTH, panels=panels
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="read-only poly_complex archive root")
    args = parser.parse_args()
    if args.archive:
        print(report_json(archive_checks(args.archive, sieve(2000))), file=sys.stderr)
    print(report_json(run()))
