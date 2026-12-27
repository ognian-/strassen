"""Length and state prices for a fixed labelled tree with supplied branch addresses."""

from itertools import combinations
from math import perm


def contact(x, y, q):
    assert x != y
    v = 0
    while x % q == y % q:
        x //= q
        y //= q
        v += 1
    return v


def score(points, q, weights):
    # Weighted Vandermonde length, also a maximum over subsets.
    # Split the prefix tree, merge the marginal rewards and subtract
    # one for each earlier selection in the same child.
    def marginals(pairs):
        groups = {}
        for x, w in pairs:
            groups.setdefault(x % q, []).append((x // q, w))
        v = []
        for group in groups.values():
            if len(group) == 1:
                v.append(group[0][1])
            else:
                v.extend(t - i for i, t in enumerate(marginals(group)))
        return sorted(v, reverse=True)

    assert len(set(points)) == len(points) == len(weights)
    return sum(max(0, y) for y in marginals(list(zip(points, weights))))


def rooted_count(points, pinned, q, N):
    assert len(set(points)) == len(points)
    total = 1
    fixed = set(pinned)
    for i in range(N):
        groups = {}
        for x in points:
            all_, given = groups.setdefault(x % q**i, (set(), set()))
            d = x // q**i % q
            all_.add(d)
            if x in fixed:
                given.add(d)
        for all_, given in groups.values():
            total *= perm(q - len(given), len(all_) - len(given))
    return total


def future(a, Z, q, N, *, anchors=2):
    # The first elements are fixed, including a colliding pair.
    assert anchors >= 2 and len({x % q for x in a}) == 1
    a = tuple(a)

    def h(v):
        return score(v, q, [N] * len(v))

    g = h(a)
    L = [N + g - h((*a, x)) for x in Z]
    fixed = a[:anchors]
    size = score((*fixed, *Z), q, [N] * anchors + L)
    # The total counts histories with this full tree, including
    # the prescribed contacts with every possible insertion.
    total = rooted_count((*a, *Z), (*fixed, *Z), q, N)
    block = q ** (g - size)
    assert total % block == 0
    return {
        "histories": total,
        "old_length": g,
        "seen": size,
        "capacity": L,
        "block": block,
        "states": total // block,
        "addresses": len({(j, x % q**j) for x, j in zip(Z, L)}),
    }


def equal_price(q, N, r, n, old, h, s):
    # One specified address per residue. The caller may choose any
    # s of the h distinct permitted leading residues, in any order.
    assert 0 < r < N and old + h <= q - 2 and 2 <= n <= 2 + old and 0 <= s <= h
    d = n - 2
    total = perm(old, d) * q ** ((N - r - 1) * d)
    e = [2 + min(h + j, d + s - 1) if s else 2 + j for j in range(d)]
    log = sum(max(0, N - r * t) for t in e)
    assert total % (q**log) == 0
    # All lifts per residue for the two address conventions.
    lm = min(N, (n + s - 1) * r)
    online = perm(h, s) * q ** (s * (lm - r - 1))
    joint = perm(h, s) * q ** sum(min(N, (n + j) * r) - r - 1 for j in range(s))
    return {
        "histories": total,
        "states": total // q**log,
        "block": q**log,
        "exponents": e,
        "live_digits": lm,
        "online": online,
        "joint": joint,
    }


def brute_score(points, q, weights):
    return max(
        sum(weights[i] for i in b)
        - sum(contact(points[i], points[j], q) for i, j in combinations(b, 2))
        for k in range(len(points) + 1)
        for b in combinations(range(len(points)), k)
    )


def steps(group, q):
    # Successive Newton costs of the supplied normalized addresses.
    unused = set(group)
    chosen = []
    costs = []
    while unused:
        k, v = min((sum(contact(x, y, q) for y in chosen), x) for x in unused)
        chosen.append(v)
        costs.append(k)
        unused.remove(v)
    return costs


def multi(q, N, r, n, groups, s):
    # Normalized groups may contain several positions with the same
    # leading residue. At most one is allowed per group in a continuation.
    h = len(groups)
    d = n - 2
    assert 1 <= s <= h and r < N and n + h <= q
    assert len({u % q for g in groups for u in g}) == h
    assert all(len({u % q for u in g}) == 1 for g in groups)
    D = max(0, N - 2 * r)
    stop = min(D, (d + s - 1) * r)
    levels = [stop] * (h - s + 1)
    levels.extend(min(D, (d + s - 1 - j) * r) for j in range(1, d))
    for group in groups:
        levels.extend(max(0, stop - v) for v in steps(group, q)[1:])
    best = sorted(levels, reverse=True)[:d]
    return {"precision": D, "levels": best, "block_log": d * D - sum(best)}
