"""Independent integral reconstruction from marginals and paid slots.

The route calculation in bridge.py uses an explicit basis and determinant.
Here only the incidence equations and complement signs are used. The output
also gives the exact sup norm of the inverse on normalized measurements.
"""

from functools import cache
from itertools import combinations, groupby
from math import comb, gcd
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def mask(labels):
    return sum(1 << i for i in labels)


def reconstruct(p, observations):
    """Eliminate folded marginal equations and give all rows of the inverse."""
    n = 2 * p
    full = (1 << n) - 1
    parity = (-1) ** p

    def fold(x):
        return min(x, full ^ x)

    def sign(x):
        return 1 if x == fold(x) else parity

    def add_scaled(row, source, scale):
        for i, v in source.items():
            value = row.get(i, 0) + v * scale
            if value:
                row[i] = value
            else:
                row.pop(i, None)

    universe = [mask(a) for a in combinations(range(n), p)]
    known = {fold(x): {i: sign(x)} for i, x in enumerate(observations)}
    assert len(known) == len(observations)
    pending = {fold(x) for x in universe} - known.keys()
    equations = []
    for subset in combinations(range(n), p - 1):
        a = mask(subset)
        row = {}
        for j in range(n):
            if not (a >> j) & 1:
                b = a | (1 << j)
                add_scaled(row, {fold(b): sign(b)}, 1)
        equations.append(row)
    original = [row.copy() for row in equations]
    pivots = []
    while pending:
        eq = min(
            (
                r
                for r in equations
                if any(x in pending and abs(v) == 1 for x, v in r.items())
            ),
            key=len,
            default=None,
        )
        # This is a certificate for the displayed panels. Unit pivots
        # are not promised on arbitrary observation sets.
        assert eq is not None
        x = next(k for k, v in eq.items() if k in pending and abs(v) == 1)
        pending.remove(x)
        equations.remove(eq)
        pivots.append((x, eq))
        for r in equations:
            if x not in r:
                continue
            add_scaled(r, eq, -r[x] * eq[x])
            if r and (factor := gcd(*r.values())) > 1:
                for k in r:
                    r[k] //= factor
    assert not any(equations)
    for x, row in reversed(pivots):
        ans = {}
        for k, v in row.items():
            if k != x:
                add_scaled(ans, known[k], -v * row[x])
        known[x] = ans
    for row in original:
        residual = {}
        for k, v in row.items():
            add_scaled(residual, known[k], v)
        assert not residual
    result = {x: {k: sign(x) * v for k, v in known[fold(x)].items()} for x in universe}
    assert all(result[u] == {i: 1} for i, u in enumerate(observations))
    return result


def positive_inverse(p, measured, rows):
    """Compare every coefficient with the nonnegative series in the note."""

    @cache
    def coefficient(lengths, exponents):
        if not lengths:
            return 1
        a, n = lengths[0], exponents[0]
        if len(lengths) == 1:
            return comb(a + n - 1, n)
        # Exponent r from (1-z_i z_{i+1})^{-1} spans a neighbouring pair.
        return sum(
            comb(a + n - r - 1, n - r)
            * coefficient(lengths[1:], (exponents[1] - r,) + exponents[2:])
            for r in range(min(n, exponents[1]) + 1)
        )

    for address, row in rows.items():

        def negative(i, address=address):
            return (address % (1 << (2 * i - 1))).bit_count() < i

        seen = 0
        lengths = []
        prefixes = []
        for down, part in groupby(range(1, p + 1), negative):
            run = list(part)
            lengths.append(len(run))
            labels = mask(range(2 * run[0] - 2, 2 * run[-1]))
            up = labels & (~address if down else address)
            assert up.bit_count() == len(run)
            prefixes.append((seen | up, sum(lengths)))
            seen |= labels
        orientation = (-1) ** sum(map(negative, range(1, p + 1)))
        for i, x in enumerate(measured):
            q = tuple((x & region).bit_count() - height for region, height in prefixes)
            value = 0
            if q[0] == q[-1] == 0 and min(q) >= 0:
                value = orientation * coefficient(tuple(lengths[1:-1]), q[1:-1])
            assert value == row.get(i, 0)
    return len(measured) * len(rows)


def bounds(rows):
    norms = {x: sum(map(abs, r.values())) for x, r in rows.items()}
    norm = max(norms.values())
    address = min(x for x, v in norms.items() if v == norm)
    return {
        "sup": norm,
        "attaining_mask": address,
        "max_coefficient": max(abs(v) for row in rows.values() for v in row.values()),
    }


def run(routes):
    result = []
    for panel in routes:
        p = panel["p"]
        queries = []
        for sample in panel["samples"]:
            order = sample["order"] * 2
            queries.extend(mask(order[j + p : j + 2 * p]) for j in sample["roots"])
        assert len(queries) == panel["dimension"]
        paid = reconstruct(p, queries)
        dyck = [
            u
            for u in sorted(paid)
            if all((u % (1 << (2 * i - 1))).bit_count() >= i for i in range(1, p + 1))
        ]
        assert len(dyck) == len(queries)
        ordered = reconstruct(p, dyck)
        result.append(
            {
                "p": p,
                "paid": bounds(paid),
                "dyck": bounds(ordered),
                "series_entries": positive_inverse(p, dyck, ordered),
            }
        )
    return result


def ballot(solved):
    """Independent triangular expansion and permutation counts."""
    with TemporaryDirectory() as td:
        binary = Path(td) / "ballot"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("ballot.cpp"),
                "-o",
                binary,
            ]
        )
        lines = check_output([binary], text=True).splitlines()
    result = []
    assert len(lines) == 9
    for i, line in enumerate(lines, 1):
        p, m, d, a, b = map(int, line.split())
        assert (p, m, d) == (i, comb(2 * i, i), comb(2 * i, i) // (i + 1))
        if p <= len(solved):
            sample = solved[p - 1]["dyck"]
            assert (a, b) == (sample["max_coefficient"], sample["sup"])
        result.append(
            {"p": p, "coordinates": m, "dimension": d, "max_coefficient": a, "sup": b}
        )
    return result
