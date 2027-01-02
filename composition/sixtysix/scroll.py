"""Reconstruct local kernels before exposing global plane or scroll labels."""

from itertools import product

from ._write import emit


def threshold(k):
    # Minimal possible Hilbert increments if deficient at 2k+27
    d, a = 2 * k + 27, k + 31
    return [min(i + 1, d + 2 - max(i, a - 1)) for i in range(d + 2)]


def quartic():
    # Deliberately reverse many columns. Use independent unknown row units.
    hidden = [(-1) ** ((i * i + 17 * i + i // 7) % 5) for i in range(128)]
    columns = range(128)
    rows = [
        [r * hidden[i] * (-1) ** ((i & r).bit_count()) for i in columns]
        for r in range(1, 128)
    ]
    # Recover the unmeasured orthogonal ray by projection of delta_0.
    ray = [
        128 * (i == 0)
        - sum(row[0] * row[i] // (r * r) for r, row in enumerate(rows, 1))
        for i in columns
    ]
    assert set(ray) == {-1, 1} and ray == [s * hidden[0] for s in hidden]
    assert all(not sum(x * y for x, y in zip(row, ray)) for row in rows)
    # Loss of singleton characters. A comparison is a ratio to site zero.
    probes = [sum(1 << (i - 1) for i in range(1, 8) if i & (1 << b)) for b in range(3)]
    choices = [0] + [1 << i for i in range(7)]
    records = []
    for r in choices:
        u = [x * (-1) ** (i & r != 0) for i, x in enumerate(ray)]
        assert all(
            not sum(x * y for x, y in zip(row, u))
            for j, row in enumerate(rows, 1)
            if j not in choices
        )
        records.append([u[i] for i in probes])
    assert len({tuple(v) for v in records}) == 8
    return {"unmarked": ray, "comparisons": probes, "records": records}


def cubic():
    # b^3=1 and a^2=b via harmless scaling of the affine chart.
    # z is a sixth root mod 13, a=z, b=z^2 and A=z^-1.
    nodes = [(pow(4, i, 13), pow(4, 2 * i, 13)) for i in range(6)]
    assert len(set(nodes)) == 6
    table = [[1, b, pow(b, -1, 13), a, pow(a, -1, 13)] for a, b in nodes]
    kernel = [a * b % 13 for a, b in nodes]
    assert all(sum(x * y for x, y in zip(kernel, row)) % 13 == 0 for row in zip(*table))
    return {"evaluation": table, "missing": kernel}


def correction(p, global_term, count, ambient):
    e_square = 0 if p % 2 == 0 else 1
    for u, v in product(range(-2, 3), repeat=2):
        pairing = e_square * (u * u + v * v) + (1 - e_square) * 2 * u * v
        assert (u + v) ** 2 - 2 * pairing == (-1) ** p * (u - v) ** 2
    square = global_term + (-1) ** p * count
    return square, square - ambient


def run():
    return {
        "thresholds": {k: sum(threshold(k)) for k in range(34, 51)},
        "quartic": quartic(),
        "cubic": cubic(),
        "square": {
            "plane": correction(3, 128, 128, 64),
            "scroll": correction(2, 1, 6, 3),
        },
    }


if __name__ == "__main__":
    emit(run)
