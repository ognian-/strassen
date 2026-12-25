"""Exact incoming and suffix tests for positive shortcut trajectories."""

from collections import Counter
from fractions import Fraction as Q

from ..collatz_fractal import offset, walk, word
from ..fiftytwo.guard import from_bits


def advance(d):
    return d // 2 if d % 2 else 3 * d // 2


def closure(bound):
    domain = set()
    for d in range(bound + 1):
        while d not in domain:
            domain.add(d)
            d = advance(d)
    assert all(advance(d) in domain for d in domain)
    return sorted(domain)


def threshold(H, bound, different):
    # Every incoming deficit > bound increases the scaled cost
    # at least this much on both transitions. A nonzero initial lag
    # can divide the starting charge by at most 3**different.
    beta = Q(3 * bound + 2, 2 * bound + 2)
    return -(-(bound + 1) * beta**H // 3**different)


def reverse_tree(C, T):
    """Test 3**t*(d+1) >= T without knowing the suffix weight a+t.

    For a reverse substring e of length i, B(1**(m-i) + e)
    is an upper bound on the offset of every completion.
    """
    m = len(C)
    a = C.count("1")
    b = offset(map(int, C))
    limit = b + (1 << m) + (T - 1) * 3**a
    # Only residues of precision equal to the eventual weight are required.
    x = (b - 3**a) * pow(2, -m, 3**m) % (3**m)
    # i, ending residue, 3**(m-i+h), 2**(m-i)*(B(e)+2**i-3**h), 3**h
    todo = [(0, x, 3**m, 0, 1)]
    by_depth = Counter()
    seen = 0
    survivors = []
    while todo:
        i, x, scale, debt, w = todo.pop()
        seen += 1
        if scale + debt < limit:
            continue
        by_depth[i] += 1
        if i == m:
            survivors.append([x, w, scale + debt - (1 << m)])
            continue
        todo.append((i + 1, 2 * x, scale // 3, debt + (w << (m - i - 1)), w))
        if x % 3 == 2:
            todo.append((i + 1, (2 * x - 1) // 3, scale, debt, w * 3))
    return {"visits": seen, "depths": sorted(by_depth.items()), "leaves": survivors}


def ending(C, H, bound, different):
    """Split at the forward closure. For the reference prefix test skip d=0."""
    T = threshold(H, bound, different)
    large = reverse_tree(C, T)
    assert not large["leaves"]
    E = closure(bound)
    m = len(C)
    Z = C.count("0")
    a = m - Z
    y = from_bits(C)
    assert word(walk(y, m)) == tuple(map(int, C))
    L = 1 << m
    b = offset(map(int, C)) - 3**a
    passed = []
    visits = 0
    # Positive d gives 3**t (d+1) >= lambda**H * delta/2**different.
    # In a six-bit start the small end test needs only positive t.
    if different:
        assert different == 6 and 3**H > ((max(E) + 1) * 64) ** 3
    for t in range(int(bool(different)), Z + 1):
        P = 3**t
        if (P * (max(E) + 1) * (1 << different)) ** 3 < 3**H:
            domain = E[: int(bool(different))]
        else:
            domain = E
        low = ((y + 1) * pow(P, -1, L) - 1) % L
        mult = 3 ** (a + t)
        for d in domain:
            if d + 1 >= 1 << (Z - t):
                break
            if not d:
                if not different:
                    continue
            elif (P * (d + 1) * (1 << different)) ** 3 < 3**H:
                continue
            visits += 1
            r = (low - d) % L
            target = b + mult * (r + 1 + d)
            assert target % L == 0
            remaining = Z - t
            for _ in range(m):
                if r & 1:
                    r = 3 * r + 1
                elif not remaining:
                    break
                else:
                    remaining -= 1
                r >>= 1
            else:
                if not remaining and r * L == target:
                    passed.append([t, d])
    return {
        "threshold": str(T),
        "large": large,
        "set": E,
        "tested": visits,
        "passed": passed,
    }
