"""Optimal slices in a finite three-circle cover and their possible common centers."""

from itertools import product

from ._write import emit

R = range(8)
GOOD = (0, 2, 4)
ALL = list(product(R, repeat=3))
OFF = list(product((-1, 0, 1), repeat=3))


def lines():
    # Coordinates on the circle refer to centers throughout.
    for slope, b in product((3, 5), R):
        for c in R:
            yield {0: (slope, b), 2: (8 - slope, c), 4: (slope, (b + 4) % 8)}


def f(line, t):
    return (line[0] * t + line[1]) % 8


def mutual(x, y):
    return all(f(x[i], j) == f(y[j], i) for i in GOOD for j in GOOD)


def dual(lines):
    return {i: (s, -s * b % 8) for i, (s, b) in lines.items()}


def profiles():
    possible = list(lines())
    compat = [[b for b in possible if mutual(a, b)] for a in possible]
    for i, x in enumerate(possible):
        for y in compat[i]:
            for z in compat[possible.index(dual(x))]:
                if mutual(dual(y), dual(z)):
                    yield x, y, z


def meets(a, b):
    return (a - b) % 8 in (0, 1, 7)


def allowed(rows, x, y, z):
    return all(
        f(g[i], b) == c
        for g, (a, b, c) in zip(rows, [(x, y, z), (y, x, z), (z, x, y)], strict=True)
        for i in GOOD
        if meets(i, a)
    )


def ball(c):
    x, y, z = c
    return sum(
        1 << (((x + i) % 8) * 64 + ((y + j) % 8) * 8 + (z + k) % 8) for i, j, k in OFF
    )


def forced(rows):
    centers = [c for c in ALL if allowed(rows, *c)]
    masks = list(map(ball, centers))
    out = []
    for i, c in enumerate(centers):
        u = 0
        for j, m in enumerate(masks):
            if i != j:
                u |= m
        a = masks[i] & ~u
        if a:
            out.append([c, (a & -a).bit_length() - 1])
    return {
        "axes": [list(g.values()) for g in rows],
        "available": len(centers),
        "required": out,
    }


def run():
    data = list(map(forced, profiles()))
    assert len(data) == 16 and {len(item["required"]) for item in data} == {24}
    return data


if __name__ == "__main__":
    emit(run)
