"""Common integral encoders for every centre at a given square jump."""

from itertools import combinations, product
from math import prod

from ..liv_pilot.shells import index, point
from ._ringgraph import bits, graphs
from ._wirelists import audit, inverse


def width(R, r):
    if not 1 <= r <= 2 * R:
        raise ValueError("use a nonempty jump distance")
    return 8 * r if r <= R else 4 * R + 1


def edge(R, r, p):
    """Send e_b - e_a for a < b. Ground coordinate 0 unless a loss is allowed."""
    x, y = p
    if r > R:
        # Distinct vertices for the two axes. A receiver sees part of a cross.
        return x + R, 2 * R + 1 + y + R
    m = 2 * r + 1
    i, j = x % m, y % m
    a = 1 + 2 * i
    if j == 0:
        return 0, a
    if j == m - 1:
        return a, a + 1
    side = x // (2 * r) % 2
    return a + j % 2, 2 * m + side * (m - 2) + j


def largest_centre(R, r):
    if r <= R:
        return 0, 0
    return r - R, r - R


def board(R):
    """Replay the actual later lists, including every coefficient of each inverse."""
    n = (2 * R + 1) ** 2
    points = [point(i + 1) for i in range(n)]
    records = []
    for r, stars, _ in graphs(n):
        k = width(R, r)
        centre = largest_centre(R, r)
        start = index(*centre)
        F = [
            i
            for i, (x, y) in enumerate(points)
            if i + 1 > start and max(abs(x - centre[0]), abs(y - centre[1])) == r
        ]
        assert len(F) == k == max(s.bit_count() for s in stars)
        assert sum(1 << i for i in F) in stars
        code = [edge(R, r, p) for p in points]
        reads = []
        damaged = 0
        for star in stars:
            names = tuple(bits(star))
            cuts = inverse(names, code, k)
            audit(names, code, cuts)
            reads.extend(w.bit_count() for _, w in cuts.values())
            if len(names) == k:
                # The two sides of each tree cut are complementary read sets.
                for _, w in cuts.values():
                    t = w.bit_count()
                    damaged = max(damaged, t, k + 1 - t)
        assert damaged == k
        records.append(
            {
                "board": R,
                "jump": r,
                "dimension": k,
                "largest_at": start,
                "lists": len(stars),
                "recovered": len(reads),
                "reads_total": sum(reads),
                "reads_max": max(reads),
                "reads_max_one_loss": damaged,
            }
        )
    return records


def volume(radii):
    return prod(2 * r + 1 for r in radii) - prod(2 * r - 1 for r in radii)


def column(radii, p):
    """Sparse integral column on a translated box boundary in any dimension."""
    if len(radii) == 1:
        return {p[0] // (2 * radii[0]) % 2: 1}
    base = radii[:-1]
    i, count = 0, 1
    for x, r in zip(p[:-1], base, strict=True):
        m = 2 * r + 1
        i = m * i + x % m
        count *= m
    j = p[-1] % (2 * radii[-1] + 1)
    if j == 0:
        return {2 * i: 1}
    if j == 2 * radii[-1]:
        return {2 * i: -1, 2 * i + 1: 1}
    first = 2 * count + (j - 1) * volume(base)
    result = {first + a: value for a, value in column(base, p[:-1]).items()}
    result[2 * i + j % 2] = -1
    return result


def boundary(radii, centre):
    values = [range(x - r, x + r + 1) for r, x in zip(radii, centre, strict=True)]
    return [
        p
        for p in product(*values)
        if any(abs(x - y) == r for x, y, r in zip(p, centre, radii, strict=True))
    ]


def eliminate(cols):
    """Exact sparse unit pivots on the examples. Return determinant magnitude."""
    rows = [{} for _ in cols]
    for j, C in enumerate(cols):
        for i, c in C.items():
            rows[i][j] = c
    while rows:
        pivot = min(rows, key=len)
        rows.remove(pivot)
        j = next(j for j in pivot if abs(pivot[j]) == 1)
        for row in rows:
            if j in row:
                scale = row[j] * pivot[j]
                for i, c in pivot.items():
                    value = row.get(i, 0) - c * scale
                    if value:
                        row[i] = value
                    else:
                        row.pop(i, None)
    return 1


def boxes():
    out = []
    for radii in ((2, 5), (1, 2, 3), (2, 1, 2, 1), (1, 1, 1, 1, 1)):
        k = volume(radii)
        for t in range(-3, 4):
            centre = tuple(t * i - 1 for i in range(1, len(radii) + 1))
            L = [column(radii, p) for p in boundary(radii, centre)]
            assert len(L) == k and max(map(len, L)) <= len(radii)
            out.append(
                {
                    "radii": radii,
                    "centre": centre,
                    "width": k,
                    "support": max(map(len, L)),
                    "absolute_determinant": eliminate(L),
                }
            )
    return out


def checks(k, losses):
    """Bit masks for columns of a parity check matrix H with final block I."""
    if losses not in (2, 3):
        raise ValueError("only pairs and triples here")
    b = 1
    while k + b > (2**b - 1 if losses == 2 else 2 ** (b - 1)):
        b += 1
    dense = [
        c
        for c in range(1, 2**b)
        if c.bit_count() > 1 and (losses == 2 or c.bit_count() % 2)
    ]
    assert len(dense) >= k
    return dense[:k] + [1 << i for i in range(b)]


def loss_tests():
    out = []
    for k in (5, 8, 13, 16, 29, 32, 96):
        for e in (2, 3):
            H = checks(k, e)
            totals = []
            for t in range(1, e + 1):
                count = 0
                for C in combinations(H, t):
                    assert t < 2 or C[0] != C[1]
                    assert t < 3 or (C[0] ^ C[1]) != C[2]
                    count += 1
                totals.append(count)
            out.append({"k": k, "lost": e, "check_columns": H, "patterns": totals})
    return out


def balanced(k):
    """A readback on ONE full list, written as subsets of the k nonground rows."""
    split = k // 2
    base = (1 << split) - 1
    return (
        [base]
        + [base | (1 << j) for j in range(split, k)]
        + [(base ^ (1 << j)) | (1 << split) for j in range(split - 1)]
    )


def read_tests():
    out = []
    for k in range(2, 97):
        B = balanced(k)
        assert len(B) == k
        cost = max(max(row.bit_count(), k + 1 - row.bit_count()) for row in B)
        assert cost == (k + 2) // 2 + k % 2
        # Construct unit rows by subtraction, including the last inside row.
        outside = [row ^ B[0] for row in B[1 : 1 + k - k // 2]]
        inside = [row ^ B[1] for row in B[1 + k - k // 2 :]]
        units = outside + inside + [B[0] - sum(inside)]
        assert sorted(units) == [1 << i for i in range(k)]
        out.append([k, cost])
    return out


def run(times, inputs):
    results = [row for R in range(1, 13) for row in board(R)]
    return {
        "boards": results,
        "lists": sum(row["lists"] for row in results),
        "recovered": sum(row["recovered"] for row in results),
        "box_boundaries": boxes(),
        "losses": loss_tests(),
        "balanced_reads": read_tests(),
    }
