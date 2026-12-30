"""A three-colour double cover on actual Pappus repairs and the parity transfer."""

from collections import Counter
from itertools import combinations, product
from math import comb

from ._triangle import S, labels
from .planes import partitions

RADII = ("adg", "beh", "cfi")
LINES = ("abc", "def", "ghi", "aei", "afh", "bdi", "bfg", "cdh", "ceg")
ASKS = LINES + tuple("".join(p) for r in RADII for p in combinations(r, 2))
ARM = ("adg", "beh")


def demands(t):
    return {i for i, f in enumerate(ASKS) if len(set(f) & set(t)) >= 2}


def double():
    bank = {
        "".join(t): demands(t)
        for t in combinations("abcdefghi", 3)
        if any(not set(t) & set(p) for p in ARM)
    }
    assert all(len(v) == 3 for v in bank.values())

    def search(pool, holes, chosen):
        if not any(holes):
            yield chosen
            return
        best = min(
            (
                [t for t in pool if i in bank[t] and all(holes[k] for k in bank[t])]
                for i, r in enumerate(holes)
                if r
            ),
            key=len,
        )
        used = set()
        for t in best:
            yield from search(
                [u for u in pool if u not in used],
                tuple(h - int(j in bank[t]) for j, h in enumerate(holes)),
                chosen + (t,),
            )
            used.add(t)

    def paint(words, c):
        if len(c) == len(words):
            return c
        t = words[len(c)]
        for j in range(min(3, max(c, default=-1) + 2)):
            if c.count(j) < 4 and all(
                k != j or not bank[t] & bank[words[i]] for i, k in enumerate(c)
            ):
                trial = paint(words, c + (j,))
                if trial is not None:
                    return trial
        return None

    for words in search(list(bank), (2,) * 18, ()):
        colors = paint(words, ())
        if colors is not None:
            rows = [
                [t, next(q for q in ARM if not set(q) & set(t)), j, sorted(bank[t])]
                for t, j in zip(words, colors, strict=True)
            ]
            options = [[i for i, q in enumerate(rows) if x in q[3]] for x in range(18)]
            assert all(
                len(item) == len({rows[i][2] for i in item}) == 2 for item in options
            )
            return rows, options
    raise AssertionError


def colors(adjacency):
    n = len(adjacency)
    for s in range(2**n):
        parities = [(b & s).bit_count() % 2 for b in adjacency]
        if all(not (p and s >> i & 1) for i, p in enumerate(parities)):
            yield tuple(0 if s >> i & 1 else 2 - p for i, p in enumerate(parities))


def build(n):
    """Fix one graph edge at a time by the conditional expectation of even sets."""
    adj = [0] * n
    active = [(1 << n) - 1 - (1 << i) for i in range(n)]

    def scaled():
        total = 0
        for s in range(1 << n):
            rem = s
            parts = 0
            while rem:
                part = rem & -rem
                nexts = part
                while nexts:
                    x = nexts & -nexts
                    add = active[x.bit_length() - 1] & s & ~part
                    part |= add
                    nexts = (nexts ^ x) | add
                if (
                    sum((a & s).bit_count() for i, a in enumerate(adj) if part >> i & 1)
                    % 2
                ):
                    break
                rem ^= part
                parts += 1
            else:
                total += 1 << (n + parts - s.bit_count())
        return total

    expectation = scaled()
    assert expectation == 2 * 3**n - 2**n
    trajectory = [expectation]
    for i, j in combinations(range(n), 2):
        active[i] ^= 1 << j
        active[j] ^= 1 << i
        cost = scaled()
        if cost > expectation:
            adj[i] ^= 1 << j
            adj[j] ^= 1 << i
            cost = 2 * expectation - cost
        trajectory.append(cost)
        expectation = cost
    size = sum(1 for _ in colors(adj))
    assert size * 2**n == expectation
    return {
        "graph": adj,
        "scaled": trajectory,
        "colors": size,
        "capacity": size * 4**n,
        "projection_floor": projection(n) * 4**n,
    }


def projection(n):
    t = 1
    for _ in range(n):
        t = (3 * t + 1) // 2
    return t


def reverse():
    # The common edge of a compatible pair selects its spoke or side.
    a, b = partitions()
    rows = []
    for p, q in product(a, b):
        x = S[p] & S[q]
        assert x.bit_count() == 1
        rows.append(
            [labels(p), labels(q), x.bit_length() - 1, (p & q).bit_count() >= 2]
        )
    tally = []
    for x in range(9):
        choices = [
            i
            for i, v in enumerate(rows)
            if v[2] in (3, 4, 5) and any(S[t] >> x & 1 for t in (a[i // 3], b[i % 3]))
        ]
        tally.append([x, choices])
    assert [len(q) for _, q in tally] == [2] * 3 + [1] * 3 + [2] * 3
    return {"matches": rows, "choices": tally}


def run(times, inputs):
    rows, choices = double()
    missing = [3 - sum(rows[j][2] for j in pair) for pair in choices]
    assert set(missing) == {0, 1, 2}
    return {
        "words": rows,
        "choices": choices,
        "forbidden": missing,
        "color_counts": sorted(Counter(missing).items()),
        "graphs": [build(n) for n in range(1, 11)],
        "triangle": reverse(),
        "random_moments": [
            [n, sum(comb(n, k) * 2 ** (n + 1 - k) for k in range(1, n + 1)) + 2**n]
            for n in (5, 10, 50)
        ],
    }
