"""Largest complete boards for individual pairs, with a direct order check."""

from math import gcd, isqrt

from ..fortyseven.common import get

REQUIRES = ("slopepairs",)


def ordered(pairs):
    return sorted({a for x, y in pairs for a in ((x, y), (y, x))})


def covered(p, g, d, pairs):
    """Test simultaneous visibility in every last sibling set."""
    M, scale = p**g, p**d
    if g == 1 and p == 2:
        return True
    targets = set()
    inverses = {}
    for a, b in pairs:
        if a % scale or not a % (scale * p) or not b % p:
            continue
        if b not in inverses:
            inverses[b] = pow(b, -1, M)
        t = a // scale * inverses[b] % M
        targets.update((t, M - t))
    if g == 1:
        return len(targets) >= p - 2
    from collections import Counter

    children = Counter(t % (M // p) for t in targets)
    return len(children) == M // p - M // (p * p) and min(children.values()) >= p - 1


def direct(p, g, d, pairs):
    """Enumerate all unit ratios, measure actual orders on this local board."""
    L = p**g
    N = L * p**d
    profiles = set()
    for u in range(1, L):
        if not u % p:
            continue
        v = tuple(
            N // gcd(a + s * b * u * p**d, N) for a, b in pairs for s in (-1, 1)
        )
        if v in profiles:
            return False
        profiles.add(v)
    return True


def largest(pairs):
    maximum = 2 * len(pairs) + 2
    axes = []
    faults = []
    direct_count = 0
    for p in range(2, maximum + 1):
        if any(p % d == 0 for d in range(2, isqrt(p) + 1)):
            continue
        h = 1
        while True:
            bad = None
            for g in range(1, h + 1):
                d = h - g
                ok = covered(p, g, d, pairs)
                if p**h <= 95 and len(pairs) <= 210:
                    assert ok == direct(p, g, d, pairs)
                    direct_count += 1
                if not ok:
                    bad = g, d
                    break
            if bad:
                if h > 1:
                    axes.append([p, h - 1])
                    faults.append([p, *bad])
                break
            h += 1
    return {"axes": axes, "faults": faults, "controls": direct_count, "last": maximum}


def run(times, inputs):
    results = []
    A = {(1, 1)}
    B = A.copy()
    for b, freq in enumerate([None, *get("slopepairs", inputs)]):
        if b:
            A.update((x, y) for x, y, *_ in freq["fresh"])
            B.update(map(tuple, freq["scaled_first"]))
            assert B <= A and freq["counts"] == [len(A), len(B), len(B)]
        X = largest(ordered(A))
        Y = X if A == B else largest(ordered(B))
        diff = sorted(set(map(tuple, X["axes"])) - set(map(tuple, Y["axes"])))
        results.append({"cycles": b, "joint": X, "forward": Y, "new": diff})
    return results
