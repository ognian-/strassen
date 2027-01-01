"""Two decision dates on the actual depth-one nonlinear Jones chart."""

from fractions import Fraction

from composition.sixtyone.contact import residue
from composition.sixtyone.lifts import HALVES, E, I, pentagon

from ._write import emit


def amplitudes(z, n):
    t = Fraction(2, 1009)
    y = t * Fraction(2, 1009 + 8 * z)
    u = 1 + t
    q = (1 + u * u * (u * u - 1)) ** 2 - 1
    x = 0
    d = 1 << n
    for j in range(1, n):
        if (x * (1 + x) - residue(q, d)) % (2 << j):
            x += 1 << j
    assert (x * (1 + x) - residue(q, d)) % d == 0
    a = t * y**4
    P = residue(a * (2 * (1 + 2 * x) + a), d)
    Q = residue(q * y * (20 - y) / 25, d)
    assert P % 2048 == Q % 2048 == 1024
    return P, Q


def run():
    assert not (E[4] @ E[6] + E[6] @ E[4]).any()
    A, B = HALVES
    J = A + B
    H = A - B
    assert (J == E[4] @ E[5]).all() and (H == -(E[6] @ E[7])).all()
    for i in [4, 5, 6, 7]:
        comm = [m @ E[i] - E[i] @ m for m in (J, H)]
        assert not comm[int(i < 6)].any() and abs(comm[int(i >= 6)]).max() == 2
    table = []
    for z in range(256):
        P, Q = amplitudes(z, 24)
        table.append([((P + Q) >> 11) % 256, ((P - Q) >> 11) % 256])
    assert all(len(set(col)) == 256 for col in zip(*table))
    roots = []
    for j in [0, 1]:
        z = 0
        for k in range(1, 17):
            n = k + 11
            P, Q = amplitudes(z, n)
            if (P + (-1) ** j * Q) % (1 << n):
                z += 1 << (k - 1)
            P, Q = amplitudes(z, n)
            assert (P + (-1) ** j * Q) % (1 << n) == 0
            roots.append([j, k, z])
    examples = []
    for r in [0, 4, 9, 10, 11, 15]:
        z = next(z for j, k, z in roots if j == 1 and k == r + 1) ^ (1 << r)
        p, q = amplitudes(z, 30)
        assert ((p - q) % (2 ** (12 + r))) == 1 << (11 + r)
        maps = []
        for a, b in [(p, q), (q, p)]:
            x, y = (
                I.astype(object) + a * E[4].astype(object),
                I.astype(object) + b * E[6].astype(object),
            )
            maps.extend([x @ y, y @ x])
        for e in range(1, 30):
            size = len({tuple((m % (1 << e)).flat) for m in maps})
            assert size == 2 ** (int(e >= 12 + r) + int(e >= 22))
        examples.append([z, 12 + r, 22])
    return {
        "first_eight": table,
        "signed_roots": roots,
        "dates": examples,
        "two_inputs": pentagon(),
    }


if __name__ == "__main__":
    emit(run)
