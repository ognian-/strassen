"""Public interval graphs with no prescribed pivot. Cyclic transport with isotropy."""

from collections import Counter
from itertools import combinations, product


def audit(n, q):
    edges = list(combinations(range(n), 2))

    def orbit(x):
        return min(x, tuple(-v % q for v in x))

    cases = sorted({orbit((0, *x)) for x in product(range(q), repeat=n - 1)})
    rows = [
        [min((u[i] - u[j]) % q, (u[j] - u[i]) % q) for i, j in edges] for u in cases
    ]
    result = Counter()
    for mask in range(1 << len(edges)):
        seen = {0}
        selected = [i for i in range(len(edges)) if mask >> i & 1]
        for _ in range(n):
            for i in selected:
                if set(edges[i]) & seen:
                    seen.update(edges[i])
        unique = len({tuple(t[i] for i in selected) for t in rows}) == len(rows)
        assert unique == (len(seen) == n if q == 2 else len(selected) == len(edges))
        if unique:
            result[len(selected)] += 1
    return [n, q, len(cases), dict(result)]


def run(times, inputs):
    # C4 acts by (2x,-y) on Z5 x Z3. Match a difference up to this same action.
    def act(p, t):
        x, y = p
        return (x * 2**t % 5, y * (-1) ** t % 3)

    def orbit(p):
        return min(act(p, t) for t in range(4))

    sites = sorted({orbit(p) for p in product(range(5), range(3)) if p != (0, 0)})
    examples = {}
    for pts in product(sites, repeat=3):
        if len({len({act(p, t) for t in range(4)}) for p in pts}) < 2:
            continue
        L = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            by = {}
            for t in range(4):
                x, y = act(b, t)
                by.setdefault(orbit(((x - a[0]) % 5, (y - a[1]) % 3)), []).append(t)
            L.append(by)
        for readings in product(*L):
            shifts = [d[k] for d, k in zip(L, readings)]
            possible = [s for s in product(*shifts) if sum(s) % 4 == 0]
            classes = set()
            for u, v, w in possible:
                T = (pts[0], act(pts[1], u), act(pts[2], u + v))
                classes.add(min(tuple(act(p, t) for p in T) for t in range(4)))
            examples.setdefault(len(classes), [pts, readings, shifts, sorted(classes)])
    assert 0 in examples
    return {"graphs": [audit(5, q) for q in (2, 3, 4, 5)], "cycles": examples}
