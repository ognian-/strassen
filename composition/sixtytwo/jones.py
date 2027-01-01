"""Resolve cancellations by pairing physical rows in the signed Jones installation."""

from collections import defaultdict
from itertools import combinations
from math import comb

from composition.sixty.joint import ADVANCED, FIRST, ROLES, STATES

from ._write import emit

O = ["o" + w for w in STATES]
WORDS = O + ROLES


def mask(w):
    if w[0] == "o":
        return sum(
            ((1 + comb(len(set(t) & set(w[1:])), 2) + int(t == w[1:])) % 2) << i
            for i, t in enumerate(STATES)
        )
    a, b, c, d = w
    return sum(
        int(a in t and (b in t or (c in t and d in t))) << i
        for i, t in enumerate(STATES)
    )


def installation(word, rows):
    red = {}

    def reduce(x, witness):
        while x and x.bit_length() in red:
            a, b = red[x.bit_length()]
            x, witness = x ^ a, witness ^ b
        return x, witness

    old = [w[1:] for w in word] + [O[0], O[-1]]
    checks = []
    for i, w in enumerate(old):
        x, b = reduce(rows[w], 1 << i)
        if x:
            red[x.bit_length()] = (x, b)
        else:
            checks.append(b)
    assert len(red) == 70 and len(checks) == 2
    assert (1 << 72) - 1 in [*checks, checks[0] ^ checks[1]]
    r = next(relation for relation in checks if relation != (1 << 72) - 1)
    groups = [sum(1 << j for j in range(72) if (r >> j) & 1 == bit) for bit in (0, 1)]
    cuts = {w: reduce(rows[w], 0)[1] for w in WORDS}
    return groups, cuts


def candidates(rows):
    by = defaultdict(list)
    for w in ROLES:
        by["o" + "".join(sorted(w))].append(w)
    pairs = [
        (rows[a] ^ rows[b], a, b)
        for words in by.values()
        for a, b in combinations(words, 2)
    ]
    starters = [(rows[a] ^ rows[w], a, w) for a, words in by.items() for w in words]
    sums = defaultdict(list)
    for (x, a, b), (y, c, d) in combinations(starters, 2):
        if a != c:
            sums[x ^ y].append((a, b, c, d))
    for (x, a, b), (y, c, d) in combinations(pairs, 2):
        for v in sums.get(x ^ y, ()):
            terms = (*v, a, b, c, d)
            if len(set(terms)) == 8:
                yield terms


def accepts(terms, groups, cuts):
    # All words have constant parity inside each group, so seven cuts suffice.
    parts = groups
    for i, w in enumerate(terms[:7]):
        cut = cuts[w]
        next_parts = []
        for x in parts:
            y = x & cut
            if max(y.bit_count(), (x ^ y).bit_count()) > 1 << (6 - i):
                return False
            if y & (y - 1):
                next_parts.append(y)
            z = x ^ y
            if z & (z - 1):
                next_parts.append(z)
        parts = next_parts
    return True


def run():
    rows = {w: mask(w) for w in WORDS}
    inputs = [installation(words, rows) for words in (FIRST, ADVANCED)]
    valid = [set(), set()]
    n = 0
    for t in candidates(rows):
        n += 1
        for i, (groups, cuts) in enumerate(inputs):
            if accepts(t, groups, cuts):
                valid[i].add(tuple(sorted(t)))
    return {"decompositions": n, "binary": [sorted(g) for g in valid]}


if __name__ == "__main__":
    emit(run)
