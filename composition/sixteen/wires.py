"""Unequal records via the cyclic part of the evaluation matroid."""

from itertools import product
from math import comb
from ..fifteen.wires import profiles, pilot, points, modular_rank


def population():
    shapes = profiles()
    out = set()
    for m, r in shapes:
        for k, t in shapes:
            if k < m and k * r > m * t and r - t <= m - k:
                if k - t != m - r:
                    raise ArithmeticError("proper nullity")
                out.add((k, t, m - k))
    return sorted(out)


def series(c, r, extra, n):
    # A prefix with <= h coloop positions is a lower ideal.
    v = [0] * (2 * n + 1)
    for j in range(n + 1):
        a = comb(n, j) * extra**j
        for i, k in enumerate(pilot.power([1, r - 1, c - r], n - j)):
            v[j + i] += a * k
        acc = 0
        row = []
        for x in v:
            acc += x
            row.append(acc)
        yield row


def scan(c, r, extra, depth):
    old = [[0], [1]]
    out = []
    for n in range(1, depth + 1):
        rows = []
        full = (2 << n) - 1
        for mask in range(full + 1):
            # Extend by zeros on the left and saturate on the right.
            a = old[mask & (full >> 1)]
            b = old[mask >> 1]
            u = [0, 0] + a + [a[-1]] * 2
            v = [0, 0] + b + [b[-1]] * 2
            row = [
                (r - 1) * u[j + 1]
                + (c - r) * u[j]
                + (extra - 1) * v[j + 1]
                + max(u[j + 2] + v[j + 1], v[j + 2] + u[j + 1])
                for j in range(2 * n + 1)
            ]
            if row[-1] != c * a[-1] + extra * b[-1]:
                raise ArithmeticError("saturation")
            rows.append(row)
        old = rows
        prefix = list(series(c, r, extra, n))
        if any(rows[(2 << i) - 1] != v for i, v in enumerate(prefix)):
            raise ArithmeticError("ideal")
        lo = []
        hi = []
        controls = []
        layers = []
        for j in range(2 * n + 1):
            bounds = [(v[-1] + v[j] - 1) // v[j] for v in prefix]
            lo.append(max(bounds))
            controls.append(bounds[-1])
            layers.append(bounds.index(lo[-1]))
            hi.append(max((v[-1] + v[j] - 1) // v[j] for v in rows[1:]))
        out.append(dict(n=n, whole=controls, lower=lo, upper=hi, layers=layers))
    return out


def core(h):
    return classify(points(h))


def classify(group):
    """Return size, degree-six rank and indices of the coloops."""
    rows = [
        [x**i * y**j % 7 for i, j in product(range(6), repeat=2) if i + j <= 6] for x, y in group
    ]
    r = modular_rank(rows, 7)
    ids = [i for i in range(len(rows)) if modular_rank(rows[:i] + rows[i + 1 :], 7) < r]
    return len(rows), r, ids


def record_bounds(partition, n, b, *, enumerate_layers=False):
    """Wire bounds for a repeated partition. Layer enumeration is exponential in n."""
    groups = [list(map(tuple, block)) for block in partition]
    if any(not block for block in groups) or sorted(p for block in groups for p in block) != list(
        product(range(1, 7), repeat=2)
    ):
        raise ValueError("expected a partition of the 36 directions")
    if not isinstance(n, int) or not isinstance(b, int) or n < 1 or b < 0:
        raise ValueError("expected positive copies and a nonnegative integer allowance")
    m, rank, ids = classify(max(groups, key=len))
    k = len(ids)
    c, r = m - k, rank - k

    def endpoint(size, degree):
        coeff = pilot.power([1, degree - 1, size - degree], n)
        return pilot.ceil_ratio(size**n, sum(coeff[: b + 1]))

    whole = endpoint(m, rank)
    lower = max(whole, endpoint(c, r)) if c else whole
    if n <= 12 or not k or not c or b >= n or b * (c - r) <= (n - b) * (r - 1):
        return lower, lower
    if enumerate_layers:
        row = scan(c, r, k, n)[-1]
        return row["lower"][b], row["upper"][b]
    # Forget the group mark, or allocate one state per letter in the
    # uncovered copies and use the exact central decoder on the others.
    return lower, min(endpoint(36, 26), m ** (n - b) * record_bounds(groups, b, b)[1])


def run(times, inputs):
    panel = []
    gaps = []
    disagreements = []
    for c, r, extra in population():
        data = scan(c, r, extra, 12)
        panel.append(dict(c=c, r=r, l=extra, values=data))
        for row in data:
            for j, (x, y, z) in enumerate(
                zip(row["whole"], row["lower"], row["upper"], strict=True)
            ):
                if x != y:
                    gaps.append([c, r, extra, row["n"], j, x, y, row["layers"][j]])
                if y != z:
                    disagreements.append([c, r, extra, row["n"], j, y, z])
    examples = []
    for (m, r), h in sorted(profiles().items()):
        if m < 18:
            continue
        n, t, coloops = core(h)
        if (n, t) != (m, r):
            raise ArithmeticError("rank")
        if coloops and r < m:
            examples.append([m, r, h, coloops])
    return dict(panel=panel, gaps=gaps, open=disagreements, examples=examples)
