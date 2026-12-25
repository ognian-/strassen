"""Exact interval states. Slots are numbered 1 to m, with zero for an empty row."""

from functools import cache
from itertools import combinations_with_replacement
from math import comb


def words(n):
    def extend(w, k):
        if len(w) == n:
            yield w
            return
        for c in range(k + 1):
            yield from extend(w + (c,), max(k, c + 1))

    yield from extend((), 0)


def to_rooks(w):
    last = {}
    a = [0] * (len(w) - 1)
    for i, c in enumerate(w):
        if c in last:
            a[last[c]] = i
        last[c] = i
    return tuple(a)


def partition(R):
    names = [None] * (len(R) + 1)
    k = 0
    for i in range(len(names)):
        if names[i] is None:
            names[i], k = k, k + 1
        if i < len(R) and R[i]:
            assert R[i] >= i + 1 and names[R[i]] is None
            names[R[i]] = names[i]
    return tuple(names)


@cache
def slots(m):
    return tuple(combinations_with_replacement(range(1, m + 1), 2))


def rank(R, l, r):
    return sum(not 0 < R[i - 1] <= r for i in range(l, r + 1))


def arc_count(w):
    # Number of returning symbols with all other names seen in between.
    k = max(w) + 1
    pos = {}
    n = 0
    for i, c in enumerate(w):
        if c in pos:
            n += len(set(w[pos[c] + 1 : i])) + 1 == k
        pos[c] = i
    return n


def representative(w, spare):
    R = to_rooks(w)
    k = max(w)
    out = []
    for i, x in enumerate(R, 1):
        if x and spare and rank(R, i, x) == k:
            spare -= 1
        elif x:
            out.append((i, x))
    assert not spare
    return tuple(out)


def update(A, e):
    # Mutates in place. All earlier changed rows have both endpoints
    # inside the right cut, so both queried ranks are still valid.
    l, r = e
    if not rank(A, l, r):
        return None

    def fired(i, j):
        return rank(A, i, j) == rank(A, min(i, l), max(j, r))

    i = j = 1
    while not fired(i, j):
        j += 1
    count = 0
    while True:
        assert i <= j and fired(i, j)
        while i < j and fired(i + 1, j):
            i += 1
        old = A[i - 1]
        A[i - 1] = j
        count += 1
        if not old:
            return count
        assert j < old <= len(A)
        i, j = i + 1, old


@cache
def stir(n, k):
    if n == 0:
        return int(not k)
    if k == 0 or k > n:
        return 0
    return k * stir(n - 1, k) + stir(n - 1, k - 1)


@cache
def spectrum(m, k):
    # k blocks. Time s is the last introduction.
    return tuple(
        sum(
            stir(s - 1, k - 1) * comb(m + 1 - s, r) * (k - 1) ** (m + 1 - s - r)
            for s in range(k, m + 2 - r)
        )
        for r in range(m + 2 - k)
    )


def states(m, n, t):
    return sum(spectrum(m, n - t + 1)[m - n :])


def literal(F, m):
    return all(sum(l <= a and b <= r for a, b in F) <= r - l + 1 for l, r in slots(m))


def canonical(F, m):
    # Slow direct construction from every hull; independent of the update.
    slack = {
        I: I[1] - I[0] + 1 - sum(I[0] <= a and b <= I[1] for a, b in F)
        for I in slots(m)
    }
    if min(slack.values()) < 0:
        return None

    def v(i, j):
        return (
            0 if i > j else min(q for (l, r), q in slack.items() if l <= i and j <= r)
        )

    R = [0] * m
    for i, j in slots(m):
        z = int(i == j) - v(i, j) + v(i + 1, j) + v(i, j - 1) - v(i + 1, j - 1)
        if z:
            assert z == 1 and not R[i - 1]
            R[i - 1] = j
    return tuple(R)
