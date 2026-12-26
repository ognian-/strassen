"""Exact interval queries with a public total. Track the full response, including negative leaves."""

from collections import Counter
from functools import cache
from itertools import combinations


@cache
def masks(n, total, i, j):
    b = (1 << j) - (1 << i)
    G = Counter()
    for a, x in enumerate(x for x in range(1 << n) if x.bit_count() == total):
        G[(x & b).bit_count()] |= 1 << a
    return tuple(G.items())


def panel(n, truth, total, cap, cuts=None):
    """Given the total, complements permit us to omit all final suffixes.

    Optional cuts restrict the upper search only.
    """
    W = [x for x in range(1 << n) if x.bit_count() == total]
    H = (1 << len(W)) - 1
    Y = sum(1 << i for i, x in enumerate(W) if truth >> x & 1)
    if not Y or Y == H:
        return bool(Y), 0
    if cuts is None:
        cuts = range(n)
    rows = []
    for i, j in combinations(cuts, 2):
        rows.append(
            (
                (i, j - 1),
                tuple(
                    sorted(
                        masks(n, total, i, j),
                        key=lambda e: (
                            -(e[1] & Y).bit_count() * (e[1] & ~Y).bit_count(),
                            e[0],
                        ),
                    )
                ),
            )
        )

    @cache
    def fit(R, c):
        Z = R & Y
        if not Z:
            return False
        if Z == R:
            return True
        if not c:
            return None
        Q = R ^ Z
        if c == 1:
            for I, G in rows:
                if all(not (d & Z and d & Q) for y, d in G):
                    return [I, [(y, bool(d & Z)) for y, d in G if d & R]]
            return None
        for I, G in rows:
            U = []
            for y, d in G:
                w = d & R
                if w:
                    if w == R:
                        break
                    solution = fit(w, c - 1)
                    if solution is None:
                        break
                    U.append((y, solution))
            else:
                return [I, U]
        return None

    b = fit(H, cap)
    m = fit.cache_info().currsize
    fit.cache_clear()
    return b, m


def depth(tree, x):
    d = 0
    while not isinstance(tree, bool):
        (i, j), choices = tree
        m = ((2 << j) - (1 << i)) & x
        tree = dict(choices)[m.bit_count()]
        d += 1
    return d, int(tree)


def flag(S, T):
    """At each paired position j, compare both singletons with the double."""
    needs = []
    for k in (1, 3, 5):
        a, b = T.X[k : k + 2]  # a is own, b cross
        both = (b & ~a) & S & ~(S >> (1 << k))
        assert not both
        add = (a & ~b) & S & ~(S >> (2 << k))
        if add:
            x = (add & -add).bit_length() - 1
            needs.append([(k + 3) // 2, x, x + (2 << k)])
    assert len(needs) <= 1
    return needs
