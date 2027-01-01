"""Two double hits in the Laurent directory and repeated physical observations."""

from collections import Counter
from itertools import combinations, permutations, product

from ..sixtyone.choicescurrent import activate, cat, intervals
from ..sixtytwo.choicesrelay import addresses, past
from ._write import emit


def directories(d):
    places = list(intervals(d))
    live = [(h, i, j) for h, (i, j) in enumerate(places) if i < j]
    trees = Counter(
        tuple(max(range(i, j + 1), key=w.__getitem__) for i, j in places)
        for w in permutations(range(d))
    )
    assert len(trees) == cat(d)
    k = (d + 1) // 3

    def mark(i, j):
        return min(k, i // 3 + 1)

    # Choose the first hitting point 2,5,8,... meeting [i,j+1].
    flags = {}
    for tree in trees:
        m = 0
        for h, i, j in live:
            assert i <= 3 * mark(i, j) - 1 <= j + 1
            if tree[h] == i:
                m ^= mark(i, j)
        flags[tree] = m
    out = []
    for a, i, j in live:
        for b, p, q in live:
            if j >= p:
                continue
            groups = {}
            for t in trees:
                u = t[:a] + t[a + 1 : b] + t[b + 1 :]
                c = groups.setdefault(u, [])
                assert all(flags[t] != flags[y] for y in c)
                c.append(t)
            c = Counter(map(len, groups.values()))
            assert set(c) <= {1, 2, 4}
            assert c[4] == (
                int(p > j + 1)
                * cat(j - i - 1)
                * cat(q - p - 1)
                * cat(d - (j - i + 1) - (q - p + 1))
            )
            out.append(
                [
                    i,
                    j,
                    p,
                    q,
                    c[2],
                    c[4],
                    sum(trees[y] for e in groups.values() if len(e) == 4 for y in e),
                ]
            )
    return [d, len(trees), k, k.bit_length(), out]


def tariffs():
    actions = past(61, "choicesquotes")["actions"]
    for row, source in zip(addresses(), actions, strict=True):
        span, _, V, q, t, panel, _ = row
        name, p, ops, _ = source
        assert span == name and [v for v, _ in panel] == p
        assert (
            (q, t) == (56, 84)
            and V[q : q + 2] == [92, 97]
            and V[t : t + 2] == [116, 121]
        )
        rows = [
            ((u == 92, u == 92, v == 116, v == 116), price - p[0])
            for (u, v), price in zip(ops, p, strict=True)
        ]
        assert all(c == int(any(x)) for x, c in rows)
    b = past(60, "choicesstops")["calibrated"]
    loops = sorted({(tuple(v[1] for v in x), sign) for _, sign, _, x in b})
    assert len(loops) == 4
    return rows, loops


def reader():
    rows, loops = tariffs()
    controls = {}
    for mode in ("price", "audit"):

        def conv(row, mode=mode):
            return row[1] if mode == "price" else row[0]

        events = set()
        for P in [rows, loops]:
            for a, b in combinations(P, 2):
                if conv(a) == conv(b) if P == rows else a[1] == b[1]:
                    continue
                events.add(tuple(u - v for u, v in zip(a[0], b[0])))

        def margin(c, events=events):
            return min(abs(sum(x * y for x, y in zip(c, e))) for e in events)

        details = []
        for k in range(2, 38):
            c = [-1, k + 1, 1, k - 1] if mode == "price" else [1, 2 * k - 1, -1, 1 - k]
            assert margin(c) == k
            details.append([k, c, sum(map(abs, c))])
        small = []
        for m in range(4, 8):
            wins = []
            for lengths in product(range(1, m - 2), repeat=4):
                if sum(lengths) != m or sum(x > 1 for x in lengths) > 1:
                    continue
                for c in product(*(range(-n, n + 1, 2) for n in lengths)):
                    if margin(c) >= 2:
                        wins.append(c)
            small.append([m, wins])
        controls[mode] = [sorted(events), details, small]
    return controls


def run():
    return {
        "gaps": [directories(d) for d in range(4, 8)],
        "supplier": activate(),
        "repeats": reader(),
    }


if __name__ == "__main__":
    emit(run)
