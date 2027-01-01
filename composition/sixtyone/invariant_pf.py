"""Exact periods and integral transport in the marked Fermat quartic comparison."""

from fractions import Fraction as F
from math import gcd

from ._write import emit


def residue(i, j, pole):
    """Fermat reduction with initial Y=0, B=1."""
    assert i + j == 4 * (pole - 1)
    coeff = F(1)
    while max(i, j) >= 3:
        if j > i:
            i, j = j, i
        if i == 3:
            return F(0)
        coeff *= F(i - 3, 4 * (pole - 1))
        i -= 4
        pole -= 1
    assert (i, j, pole) in ((0, 0, 1), (2, 2, 2))
    return coeff if pole == 2 else F(0)


def expansion(n):
    return (
        [(-1) ** q * residue(3 * q, q, q + 1) for q in range(n + 1)],
        [(-1) ** q * (q + 1) * residue(3 * q + 2, q + 2, q + 2) for q in range(n + 1)],
    )


def connection(n):
    y = [F(0)] * (n + 1)
    b = [F(1)] + [F(0)] * n
    for j in range(2, n + 1):
        y[j] = F(3, 4 * j) * b[j - 2]
        b[j] = F(5, 64 * j) * y[j - 2]
        if j >= 4:
            b[j] += F(27, 256) * b[j - 4]
    return y, b


def differentiated(row, m):
    """D after t=s^m. Use integer polynomials as degree-to-coefficient maps."""
    out = [{}, {}]

    def term(col, degree, coeff):
        if coeff:
            out[col][degree] = out[col].get(degree, 0) + coeff

    for j, poly in enumerate(row):
        for i, v in poly.items():
            term(j, i - 1, 256 * i * v)
            term(j, i - 1 + 4 * m, -27 * i * v)
            if j == 0:
                term(1, i + 2 * m - 1, 192 * m * v)
                term(1, i + 6 * m - 1, F(-81, 4) * m * v)
            else:
                term(0, i + 2 * m - 1, 20 * m * v)
                term(1, i + 4 * m - 1, 108 * m * v)
    return [{i: coeff for i, coeff in poly.items() if coeff} for poly in out]


def lengths(m):
    row = [{0: 1}, {}]
    remaining = []
    for _ in range(2 * m):
        row = differentiated(row, m)
        remaining.append(min(row[1]))
    assert remaining == list(reversed(range(2 * m)))
    return {"upper": 6 * m, "remaining_lengths": remaining, "order": len(remaining)}


def pairing(u, v):
    return sum(u) * sum(v) - 3 * sum(a * b for a, b in zip(u, v, strict=True))


def orbit(v, step=1):
    seen = []
    while v not in seen:
        seen.append(v)
        v = v[step:] + v[:step]
    return seen


def table():
    h = (1, 1, 1, 1)
    alpha = (3, -1, -1, -1)
    vectors = orbit(alpha)
    assert len(vectors) == 4 and all(pairing(v, h) == 0 for v in vectors)
    gram = [[pairing(v, w) for w in vectors] for v in vectors]
    assert all(sum(row) == 0 for row in gram)
    marked = tuple(u + 4 * v for u, v in zip(alpha, vectors[2], strict=True))
    cover = orbit(marked, 2)
    assert len(cover) == 2 and pairing(*cover) ** 2 != pairing(marked, marked) ** 2
    read_mod3 = sorted({tuple(a % 3 for a in v) for v in cover})
    assert len(read_mod3) == 1 and marked[0] % 3 != 0
    direction = (-1, 0, 1, 0)
    probe_indices = [1, 0]
    saturated = [alpha, direction]
    probes = [[v[i] for v in saturated] for i in probe_indices]
    assert probes[0][0] * probes[1][1] - probes[1][0] * probes[0][1] == 1
    # A probe line at index i reads the i-th line coefficient.
    coords = []
    for v in cover:
        u = -v[1]
        w = 3 * u - v[0]
        assert all(u * alpha[i] + w * direction[i] == v[i] for i in range(4))
        coords.append((u, w))
    (a, b), (c, d) = coords
    first = gcd(a, b, c, d)
    return {
        "marked": alpha,
        "rotations": vectors,
        "gram": gram,
        "two_step_orbit": cover,
        "two_step_ambient_mod3": read_mod3,
        "two_step_orbit_basis_mod3": [[1, 0], [0, 1]],
        "two_step_mod3_probe_line": marked[0] % 3,
        "saturation_probes": probes,
        "orbit_in_saturation": coords,
        "smith": [first, abs(a * d - b * c) // first],
    }


def run():
    y, b = expansion(32)
    assert (y, b) == connection(32)
    return {
        "through": 32,
        "Y_over_B0": {str(i): str(t) for i, t in enumerate(y) if t},
        "B_over_B0": {str(i): str(t) for i, t in enumerate(b) if t},
        "ramification": {str(m): lengths(m) for m in (1, 2, 3, 8)},
        "integral": table(),
    }


if __name__ == "__main__":
    emit(run)
