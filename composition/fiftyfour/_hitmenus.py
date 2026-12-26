"""Minimum covers, with all ties after the optimum is known."""

from functools import cache

from ._reserve import bits


def narrow(req):
    out = []
    for t in sorted(set(req), key=lambda x: (x.bit_count(), x)):
        assert t
        if not any(t & s == s for s in out):
            out.append(t)
    return out


def hitting(req):
    cols = {}
    W = narrow(req)
    for i, t in enumerate(W):
        for j in bits(t):
            cols[j] = cols.get(j, 0) | (1 << i)

    @cache
    def size(left):
        if not left:
            return 0
        row = W[next(bits(left))]
        options = sorted(
            {cols[j] & left for j in bits(row)}, key=lambda t: (-t.bit_count(), t)
        )
        take = []
        for t in options:
            if not any((t & u) == t for u in take):
                take.append(t)
        return 1 + min(size(left ^ v) for v in take)

    @cache
    def optimal(left):
        if not left:
            return {0}
        n = size(left)
        out = set()
        # Restore every column for the tie count, including all those
        # dominated in the size calculation. Deduplicate unordered sets.
        for j in bits(W[next(bits(left))]):
            t = left & ~cols[j]
            if size(t) + 1 == n:
                out.update((1 << j) | v for v in optimal(t))
        return out

    full = (1 << len(W)) - 1
    n = size(full)
    ans = sorted(optimal(full))
    assert ans and all(x.bit_count() == n and all(x & v for v in W) for x in ans)
    size.cache_clear()
    optimal.cache_clear()
    return ans
