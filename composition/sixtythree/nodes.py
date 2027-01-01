"""Independent specialization of a 78-node incidence and its deformation rank."""

from itertools import product

from ._write import emit


def rank(rows, p):
    base = {}
    for row in rows:
        v = [x % p for x in row]
        for j, c in enumerate(v):
            if c == 0:
                continue
            if j not in base:
                base[j] = [(x * pow(c, -1, p)) % p for x in v]
                break
            v[:] = [(x - c * y) % p for x, y in zip(v, base[j], strict=True)]
    return len(base)


def test(p):
    def weight(x):
        return (x[0] ** 6 + x[1] ** 6 + x[2] ** 6) % p

    def gauss(x, c):
        return tuple(v * t**5 % p for v, t in zip(c, x, strict=True))

    def proportional(x, y):
        return all((a * y[0] - b * x[0]) % p == 0 for a, b in zip(x, y, strict=True))

    inv = pow(-4, -1, p)
    candidates = []
    # All contacts have first coordinate nonzero in the construction.
    for i, j in product(range(p), repeat=2):
        x = (1, i, j)
        if weight(x):
            continue
        y = gauss(x, (1, 1, 1))
        if not proportional(x, gauss(y, (1, 1, inv))):
            continue
        assert (y[0] ** 6 + y[1] ** 6 + inv * y[2] ** 6) % p == 0
        assert sum(a * b for a, b in zip(x, y, strict=True)) % p == 0
        candidates.append((x, y))
    if len(candidates) != 78:
        return None

    def evaluations(x):
        return [
            pow(x[1], a, p) * pow(x[2], b, p) % p
            for a in range(7)
            for b in range(7 - a)
        ]

    jac = [evaluations(x) + evaluations(y) for x, y in candidates]
    nonzero = [v for v, (x, y) in zip(jac, candidates, strict=True) if x[2]]
    return {
        "field": p,
        "counts": [len(nonzero), len(jac)],
        "ranks": [rank(nonzero, p), rank(jac, p)],
        "sixth_powers": sorted(
            {(pow(x[1], 6, p), pow(x[2], 6, p)) for x, y in candidates}
        ),
    }


def run():
    for p in (73, 97, 193, 241, 313, 337, 409, 433, 457, 577, 601, 673, 769):
        data = test(p)
        if data:
            assert data["ranks"] == [45, 46]
            return data
    raise AssertionError


if __name__ == "__main__":
    emit(run)
