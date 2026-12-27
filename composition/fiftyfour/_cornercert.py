"""Integral sums of squares certifying an alphabet penalty on ordered turns."""

from collections import Counter
from hashlib import sha256
from math import gcd

from ..liv_pilot.shells import point
from ._ringgraph import bits, mask, physical, valid


def place(x, y, shift, seam):
    if seam:
        return y + shift + 1, -x - shift
    return x + shift, y + shift


def view(top, p):
    x, y = p
    return (y, -x) if top else p


def original(top, x, y):
    return (-y, x) if top else (x, y)


def members(r, clique):
    top, X, Y, t = clique
    assert 0 <= t <= 2 * r
    if top:
        assert X + Y >= r
    else:
        assert X - Y >= 3 * r
    for i in range(r + 1):
        for j in range(t if i == 0 else 0, t + 1 if i == r else 2 * r + 1):
            yield original(top, X + i, Y + j)


def path(r, top, first, last):
    """Expand e_first - e_last as a sum of signed maximum cliques."""
    if first == last:
        return
    m = r * (2 * r + 1) + 1
    x, y = view(top, first)
    u, v = view(top, last)
    dx, dy = u - x, v - y
    i, a = divmod(2 * r * dx + (r + 1) * dy, m)
    j, b = divmod(dx - r * dy, m)
    assert a == b == 0
    steps = [(r, 1), (r + 1, -2 * r)]

    def gain(d):
        x, y = d
        return x + y if top else x - y

    # Push both endpoints far enough from the bend for either step.
    push = [(0, 1)] * 2 if top else [(1, 1)]
    main = [
        (h, 1 if e > 0 else -1) for h, e in enumerate((i, j)) for _ in range(abs(e))
    ]
    main.sort(key=lambda t: -gain(steps[t[0]]) * t[1])
    for h, sign in push + main + [(h, -s) for h, s in reversed(push)]:
        a, b = steps[h]
        X, Y = (x, y) if sign > 0 else (x - a, y - b)
        if h == 0:
            t = 0 if top else 2 * r - 1
            yield (top, X, Y - t, t), sign
            yield (top, X, Y - t, t + 1), -sign
        else:
            yield (top, X, Y - 2 * r, 2 * r), sign
            yield (top, X + 1, Y - 2 * r, 0), -sign
        x, y = x + sign * a, y + sign * b
    assert (x, y) == (u, v)


def crosses(r):
    """One crossing per right residue. Every top endpoint has residue r."""
    L = 2 * r + 1
    m = r * L + 1
    g = gcd(m, 2 * r)
    out = {}
    for beta in range(0, r, g):
        b = -(beta // g) * pow(2 * r // g, -1, m // g) % (m // g)
        if 2 * b > m // g:
            b -= m // g
        q = (b - r - beta, b)
        assert (L * q[1] - q[0]) % m == r
        for d in range(beta - r, r):
            a = b - d
            for alpha in range(r - d + 1):
                p = (a, a - r - alpha)
                residue = (L * p[0] + p[1]) % m
                E = r * alpha + (r + 1) * beta + (r - 1) * d
                assert (r * residue - (r + 1) * r + E - 1) % m == 0
                candidate = (abs(a) + abs(b), p, q)
                if residue not in out or candidate < out[residue]:
                    out[residue] = candidate
    assert len(out) == m
    return [(p, q) for k, (_, p, q) in sorted(out.items())]


def squares(r):
    """Each counted triple is an integer square (T 1_K + sign e_a)^2."""
    L = 2 * r + 1
    m = r * L + 1
    reference = (False, 3 * r, 0, 2 * r)
    A = {(L * x + y) % m: (x, y) for x, y in members(r, reference)}
    assert len(A) == m
    Q = (-r, 0)
    terms = Counter({(reference, Q): 1})
    targets = crosses(r)
    for k, (p, q) in enumerate(targets):
        for K, s in path(r, True, q, Q):
            terms[K, p] += s
        for K, s in path(r, False, p, A[k]):
            terms[K, Q] += s
    flat = [(K, v, t) for (K, v), t in sorted(terms.items()) if t]
    return flat, targets


def verify(r):
    expr, pairs = squares(r)
    m = r * (2 * r + 1) + 1
    T = sum(abs(t) for _, _, t in expr)
    sets = {K: list(members(r, K)) for K in sorted({K for K, _, _ in expr})}
    vertices = sorted(
        {p for V in sets.values() for p in V}
        | {v for _, v, _ in expr}
        | {p for pair in pairs for p in pair}
    )
    D = {p: i for i, p in enumerate(vertices)}
    cliques = {K: mask(D[p] for p in V) for K, V in sets.items()}

    # Check the formal polynomial identity on commuting variables, including
    # coefficient cancellations on all diagonals and unobserved pairs.
    def key(i, j):
        return (min(i, j), max(i, j))

    target = Counter(key(D[p], D[q]) for p, q in pairs)
    actual = Counter()
    for K, v, t in expr:
        j = D[v]
        for i in bits(cliques[K]):
            actual[key(i, j)] += t
    assert actual == target and sum(target.values()) == m
    lo = min(min(p) for p in vertices)
    hi = max(max(p) for p in vertices)
    shift = 4 * r + 1 - lo
    assert max(-lo, hi) < 4 * m + 24 * r
    stats = []
    H = None
    for seam in (False, True):
        positions = [place(x, y, shift, seam) for x, y in vertices]
        lists, G = physical(positions, r)
        assert H is None or H == G
        H = G
        assert all(min(map(abs, point(k))) > 3 * r for k in lists)
        assert all(C.bit_count() == m and valid(G, C) for C in cliques.values())
        assert all(i != j and G[i] >> j & 1 for i, j in target)
        R = max(max(map(abs, p)) for p in positions)
        stats.append([R, len(lists), max(g.bit_count() for g in lists.values())])
    # Normalize with T^2 removed. Ratio = M + (M+1)/(M*T^2+1).
    trace = T * (m * T * T + 1)
    total = T**3 * m * m + 2 * T * m + T
    assert (total - m * trace) == (m + 1) * T
    return {
        "radius": r,
        "straight": m,
        "sites": len(vertices),
        "edges": sum(g.bit_count() for g in H) // 2,
        "cliques": len(sets),
        "squares": T,
        "shift": shift,
        "corners": stats,
        "ratio": [total // T, trace // T],
        "certificate": sha256(repr((expr, pairs)).encode("ascii")).hexdigest(),
        "sample": expr if r == 2 else None,
    }
