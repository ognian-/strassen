"""Regenerate all suffix fibres, masks and deterministic binary query trees."""

from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import comb
from subprocess import check_output

from ._compass import BOARDS, ERRORS, packed, permitted, publics
from ._prioritysets import build


def width(n):
    assert n > 0
    return (n - 1).bit_length()


def signature(x):
    return sha256(repr(x).encode()).hexdigest()


def sets():
    schemes = defaultdict(list)
    for B in (8, 16, 32):
        for e in ERRORS:
            schemes[frozenset(permitted(B, e))].append((B, e))
    return list(schemes.items())


def enumerate_rows(laws):
    # The first context has no exclusion. All partial disclosures are
    # tested by restricting these same fibres to legal complete tuples.
    assert len(laws[0][0]) == 6544
    for b in BOARDS:
        for op in (1, 2, 3):
            U = publics(b, 32, 0, op)
            for (n, p, z), X in sorted(U.items()):
                m = n - len(p)
                ordered = [(p + x, packed(x)) for x in sorted(X)]
                for case, (legal, _) in enumerate(laws):
                    F = tuple(x for word, x in ordered if word in legal)
                    if F:
                        yield (b, op, case, m), (n, p, z), F


def census():
    laws = sets()
    frames = defaultdict(list)
    keys = set()
    for g, t, F in enumerate_rows(laws):
        frames[g].append((t, F))
        if len(F) > 1:
            keys.add((g[-1], F))
    for (b, o, j, m), L in frames.items():
        assert sum(len(f) for _, f in L) == sum(len(t) >= m for t in laws[j][0])
    return laws, frames, sorted(keys)


def replay(F, k, tree):
    # Each internal address occupies ceil(log2 k) bits if the tree is
    # stored in preorder. Null children are inferred from the public list.
    stream = iter(tree)
    visits = Counter()

    def descend(S, d):
        if len(S) == 1:
            visits[d] += 1
            return
        i = next(stream)
        assert 0 <= i < k
        A = [x for x in S if not (x >> i) & 1]
        B = [x for x in S if (x >> i) & 1]
        assert A and B
        descend(A, d + 1)
        descend(B, d + 1)

    descend(F, 0)
    assert next(stream, None) is None and sum(visits.values()) == len(F)
    return max(visits), sum(j * n for j, n in visits.items())


def policy_map(keys):
    """For every non-singleton keep every optimum fixed mask and a public tree."""
    data = "".join(f"{5 * m} {len(F)} " + " ".join(map(str, F)) + "\n" for m, F in keys)
    with build("tuplepolicy") as path:
        raw = check_output([path], input=data.encode())
    result = {}
    trials = 0
    for (m, F), line in zip(keys, raw.splitlines(), strict=True):
        d, v, z, *tail = map(int, line.split())
        masks = tuple(tail[:z])
        tree = tuple(tail[z:])
        assert len(tree) + 1 == len(F)
        assert masks == tuple(sorted(set(masks)))
        for h in masks:
            assert h.bit_count() == masks[0].bit_count()
            assert len({x & h for x in F}) == len(F)
        depth, total = replay(F, 5 * m, tree)
        assert depth == d and width(len(F)) <= d <= masks[0].bit_count()
        trials += v
        result[m, F] = (masks, tree, depth, total)
    return result, {
        "attempts": trials,
        "sha256": sha256(raw).hexdigest(),
        "unique": len(result),
        "positions": sum(len(F) for m, F in keys),
        "masks": sum(len(u) for u, _, _, _ in result.values()),
    }


def checksum(x, m):
    r = 0
    for i in range(m):
        a = (x >> (5 * i)) & 31
        r ^= (a << i) | (a >> (5 - i))
    return r & 7


def recover(m, F):
    # A public flag states whether the check answer indexes a collision.
    bins = defaultdict(list)
    for x in F:
        bins[checksum(x, m)].append(x)
    paid = hits = peak = 0
    for j, L in bins.items():
        h = int(len(L) > 1)
        for t, x in enumerate(L):
            assert checksum(x, m) == j and L[t if h else 0] == x
            paid += 4 + width(len(L))
            hits += h
        peak = max(peak, 4 + width(len(L)))
    return paid, hits, peak


def unpack(x, m):
    return tuple(1 + (x >> (5 * i) & 31) for i in range(m))


@cache
def installation(k, miss):
    # One physical subset must answer every list. Select the complement
    # that does not contain any entire difference support.
    banned = bytearray(1 << k)
    for u in miss:
        banned[u] = 1
    for i in range(k):
        n = 1 << i
        for start in range(0, 1 << k, 2 * n):
            for j in range(start, start + n):
                banned[j + n] |= banned[j]
    h = max(i.bit_count() for i, b in enumerate(banned) if not b)
    full = (1 << k) - 1
    return tuple(
        full - i
        for i in reversed(range(1 << k))
        if not banned[i] and i.bit_count() == h
    )


def shared(m, rows):
    # Exact alphabet for the fixed digit reader retaining every tied mask.
    diff = {}
    for t, F in rows:
        for x, y in combinations(F, 2):
            diff.setdefault(x ^ y, (t, x, y))
    masks = installation(5 * m, tuple(sorted(diff)))
    h = masks[0].bit_count()
    for a in masks[:1]:
        assert all(d & a for d in diff)
    witness = [
        [d, diff[d]]
        for d in sorted(diff, key=lambda x: (x.bit_count(), x))
        if d.bit_count() == 1
    ]
    return {"bits": h, "ties": masks, "directions": len(diff), "forced": witness}


def totals(m, F, prices):
    # Uniform measure over the literal assignments. The rank is a
    # fixed-width conditional field and truncated rank is prefix-free.
    n = len(F)
    if n == 1:
        return (1, 0, 0, 0, 0, 0, 0, 4, 0, 4, 0, 0)
    b = width(n)
    masks, tree, d, t = prices[m, F]
    c, h, w = recover(m, F)
    cost = masks[0].bit_count()
    return (
        n,
        n * b,
        n * b - ((1 << b) - n),
        n * cost,
        n * d,
        t,
        (1 + width(5 * m)) * t,
        c,
        h,
        w,
        comb(n, 2),
        len(tree) * width(5 * m),
    )
