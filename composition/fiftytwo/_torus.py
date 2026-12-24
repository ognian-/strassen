"""Eight-cycle replacement of the Margulis graph for three-coloured exchanges.

See the spectral and width arguments in ../campaign52_proofs.md. Points
are enumerated by n*x+y. Port i on the left has one external edge going
to port i on the right, and two internal edges with offsets 1 and 2.
"""

from itertools import pairwise, product
from math import isqrt


def graph(n):
    if n < 1:
        raise ValueError(n)
    m = 4 * n * n
    E = []
    for x, y in product(range(n), repeat=2):
        v = x * n + y
        for i in range(4):
            a = 4 * v + i
            E.extend((a, m + 4 * v + (i + 1 + c) % 4, c) for c in (0, 1))
            if i < 2:
                target = (x + 2 * y + i) % n * n + y
            else:
                target = x * n + (y + 2 * x + i - 2) % n
            E.append((a, m + 4 * target + i, 2))
    return [0] * m + [1] * m, E


def balanced(m):
    """Make two parts of m blocks by an even subdivision of one edge."""
    if m < 4:
        raise ValueError(m)
    sides, edges = graph(isqrt(m // 4))
    a, b, c = edges.pop(0)
    assert sides[a] == c == 0 and sides[b] == 1
    path = [a, *range(len(sides), 2 * m), b]
    sides.extend([1, 0] * ((len(path) - 2) // 2))
    edges.extend(
        (min(i, j), max(i, j), d % 2) for d, (i, j) in enumerate(pairwise(path))
    )
    return sides, edges


def cone_count(n):
    # All four images must be disjoint even when a frequency lies on
    # a diagonal. The strict low cutoff avoids wraparound at n/2.
    H = set()
    V = set()
    images = set()
    r = (n - 1) // 6
    for a, b in product(range(-r, r + 1), repeat=2):
        if not (a or b):
            continue
        if abs(a) >= abs(b):
            H.add((a, b))
            pairs = ((a, b + 2 * a), (a, b - 2 * a))
            assert all(abs(y) >= abs(x) for x, y in pairs)
        else:
            V.add((a, b))
            pairs = ((a + 2 * b, b), (a - 2 * b, b))
            assert all(abs(x) > abs(y) for x, y in pairs)
        for x, y in pairs:
            assert 2 * max(abs(x), abs(y)) < n
            images.add((x % n, y % n))
    count = len(H) + len(V)
    assert len(images) == 2 * count and count == (2 * r + 1) ** 2 - 1
    return [n, len(H), len(V), len(images)]


def examples(control):
    rows = []
    for n in (1, 2, 3, 4, 5, 8, 11, 16, 32):
        sides, E = graph(n)
        assert len({(i, j) for i, j, c in E}) == len(E) == 12 * n * n
        adj = [set() for _ in sides]
        ports = [set() for _ in sides]
        for x, y, c in E:
            assert sides[x] != sides[y]
            adj[x].add(y)
            adj[y].add(x)
            ports[x].add(c)
            ports[y].add(c)
        assert all(len(p) == 3 for p in ports)
        seen = {0}
        queue = [0]
        for i in queue:
            for j in adj[i] - seen:
                seen.add(j)
                queue.append(j)
        assert len(seen) == len(sides)
        # Process all edges of each point before moving to the next.
        remaining = [3] * len(sides)
        width = live = 0
        for x, y, c in E:
            for k in (x, y):
                live += (0, -1, 0, 1)[remaining[k]]
                remaining[k] -= 1
            width = max(live, width)
        assert not live and not any(remaining)
        rows.append([n, len(sides), len(E), width])
    sides, E = graph(2)
    replay = control(sides, E, range(len(E)))
    assert replay[2] == rows[1][3]
    return {
        "orders": rows,
        "physical": replay,
        "cones": [
            cone_count(n) for n in (6, 7, 12, 13, 31, 32, 63, 64, 127, 128, 255, 256)
        ],
    }
