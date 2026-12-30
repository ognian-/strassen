"""Minimum early alphabets, with no free disclosure of the number protected."""

from functools import cache
from itertools import combinations

from .contextdate import BAD, SETS, U, bits, labels, spans

RADII = (73, 146, 292)
PAIRS = [i | j for r in RADII for i, j in combinations(bits(r), 2)]
NEEDS = PAIRS + sorted(BAD) + [U]


def covers(p, need):
    if need == U:
        return p.bit_count() < 6 or spans(p)
    return (need & ~p).bit_count() >= 2


def optimum(k):
    purchases = [p for p in SETS if p.bit_count() == k]
    response = {
        sum(1 << j for j, need in enumerate(NEEDS) if covers(p, need)): p
        for p in purchases
    }
    # Keep one representative for each undominated signature.
    actions = [
        m
        for m in sorted(response, reverse=True)
        if not any((m & b) == m and m != b for b in response)
    ]
    via = {i: [m for m in actions if m & i] for i in bits((1 << len(NEEDS)) - 1)}

    @cache
    def best(s):
        if not s:
            return ()
        i = min(bits(s), key=lambda x: len(via[x]))
        return min(((response[m],) + best(s & ~m) for m in via[i]), key=len)

    chosen = best((1 << len(NEEDS)) - 1)
    return chosen, best.cache_info().currsize


def certify(table):
    for s, row in table.items():
        first = 73 if (s & 73).bit_count() >= (s & 146).bit_count() else 146
        assert row[first] == row[0]
    results = []
    for k in range(7):
        answer, states = optimum(k)
        assert all(min(row[p] for p in answer) == row[0] for row in table.values())
        for need in NEEDS:
            row = table[U ^ need]
            assert all(
                (row[p] == row[0]) == covers(p, need)
                for p in SETS
                if p.bit_count() == k
            )
        results.append([len(answer), list(map(labels, answer)), states])
    return results
