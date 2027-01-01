"""Three contacts, a single class of dated copies, and early deadlines."""

from collections import Counter
from itertools import combinations, permutations, product
from math import prod

from ..sixtythree.choicesdouble import activate, cat, intervals, tariffs
from ._write import emit


def erased(d):
    k = (d + 1) // 3
    s = (k - 1).bit_length()
    positions = list(intervals(d))
    live = [(a, b, j) for j, (a, b) in enumerate(positions) if a < b]
    trees = Counter()
    for w in permutations(range(d)):
        v = {}
        for i in range(d):
            m = i
            for j in range(i, d):
                if w[j] > w[m]:
                    m = j
                v[i, j] = m
        trees[bytes(v[x] for x in positions)] += 1
    assert len(trees) == cat(d)
    flags = {}
    for t in trees:
        mask = 0
        for a, b, j in live:
            l = a // 3
            assert l < k and a <= 2 + 3 * l <= b + 1
            if t[j] == a:
                mask ^= (1 << s) | l
        flags[t] = mask
    records = []
    for trio in combinations(sorted(live), 3):
        (a, b, _), (c, e, _), (f, g, _) = trio
        if b >= c or e >= f:
            continue
        i, j, h = sorted(x[-1] for x in trio)
        words = {}
        for t in trees:
            reduced = t[:i] + t[i + 1 : j] + t[j + 1 : h] + t[h + 1 :]
            q = words.setdefault(reduced, [])
            assert all(flags[t] != flags[u] for u in q)
            q.append(t)
        counts = Counter(map(len, words.values()))
        assert set(counts) <= {1, 2, 4, 8}
        r = [v - u + 1 for u, v, _ in trio]
        assert counts[8] == (c > b + 1 and f > e + 1) * prod(
            cat(x - 2) for x in r
        ) * cat(d - sum(r))
        records.append(
            [
                a,
                b,
                c,
                e,
                f,
                g,
                *[counts[x] for x in (2, 4, 8)],
                sum(trees[y] for q in words.values() if len(q) == 8 for y in q),
            ]
        )
    return [d, len(trees), k, 1 + s, records]


def gaps(mode):
    rows, loops = tariffs()
    return sorted(
        {
            tuple(u - v for u, v in zip(a, b))
            for client in (rows, loops)
            for (a, x), (b, y) in combinations(client, 2)
            if (a != b if mode == "audit" and client == rows else x != y)
        }
    )


def margin(diffs, c, i):
    return min(
        abs(c[i] * e[i]) + abs(sum(a * b for a, b in zip(c, e)) - c[i] * e[i])
        for e in diffs
    )


def tagged(mode):
    diffs = gaps(mode)
    cases = []
    for k in range(2, 38):
        grouped = [1, max(2, k - 1), k - 1, 1]
        early = [k, 1, k - 1, 1] if k > 2 else [k, -2, 1, 1]
        assert (
            margin(diffs, grouped, 1) == k
            and margin(diffs, early, 2 if k > 2 else 0) == k
        )
        cases.append([k, grouped, early])
    short = []
    for c in product(range(-2, 3), repeat=4):
        if not all(c) or sum(map(abs, c)) > 5:
            continue
        if sum(map(abs, c)) == 5 and abs(c[0]) != 2:
            continue
        for i in range(4):
            short.append([list(c), i, margin(diffs, c, i)])
    assert all(x < 2 for _, _, x in short)
    return [diffs, cases, short]


def run():
    return {
        "gaps": [erased(d) for d in range(6, 9)],
        "supplier": activate(),
        "copies": {mode: tagged(mode) for mode in ("price", "audit")},
    }


if __name__ == "__main__":
    emit(run)
