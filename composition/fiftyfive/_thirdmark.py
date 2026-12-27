"""Literal decision trees with three walks, allowing marks on original inputs."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyfour.common import past


def engine():
    code = past(45, "jets")
    base = tuple(code["added"])
    raw = Counter(x for t in past(34, "optics")["jets"] for x in t)
    support = frozenset(raw) | set(base)
    truth = {x: sum((x & t) == t for t in code["code"]) % 2 for x in support}

    @cache
    def sub(group, marks):
        weight = sum(raw[x] for x in group)
        menu = {}
        if len({truth[x] for x in group}) == 1:
            lengths = {n for x, n in marks}
            if len(lengths) <= 1:
                w = max(lengths, default=0)
                menu[tuple((x, (9,) * w) for x, _ in marks)] = (w * weight, 1, (9, w))
            if not marks:
                return menu
        if any(n == 0 for x, n in marks):
            return menu
        for j in range(9):
            left = frozenset(x for x in group if x >> j & 1)
            if not left or left == group:
                continue
            L, R = [
                sub(g, tuple((x, n - 1) for x, n in marks if x in g))
                for g in (left, group - left)
            ]
            for (u, (a, i, t)), (v, (b, h, w)) in product(L.items(), R.items()):
                # Duplicated input marks are combined before entering the recursion.
                word = tuple(sorted((x, (j, *z)) for x, z in u + v))
                l = a + b + weight
                best, ct, _ = menu.get(word, (10**9, 0, None))
                if l <= best:
                    menu[word] = (l, i * h + (ct if best == l else 0), (j, t, w))
        return menu

    def walk(t, group):
        j = t[0]
        if j == 9:
            assert len({truth[x] for x in group}) == 1
            return {x: (9,) * t[1] for x in group}
        left = frozenset(x for x in group if x >> j & 1)
        assert left and left != group
        res = walk(t[1], left) | walk(t[2], group - left)
        return {x: (j,) + p for x, p in res.items()}

    def traces(x, len1, len2):
        marks = base + (x,)
        lengths = (len1, len2, len2)
        if x == base[0] and len1 != len2:
            return []
        wanted = tuple(sorted(set(zip(marks, lengths, strict=True))))
        out = []
        for key, (z, c, t) in sub(support, wanted).items():
            paths = walk(t, support)
            words = tuple(paths[y] for y in marks)
            assert tuple(map(len, words)) == lengths
            assert all(paths[y] == p for y, p in key)
            assert sum(len(paths[y]) * raw[y] for y in raw) == z
            slots = {}
            for i, (y, word) in enumerate(zip(marks, words, strict=True)):
                prefix = []
                for h, j in enumerate(word):
                    if j == 9:
                        break
                    e = slots.setdefault(tuple(prefix), [j, h, 0])
                    assert e[:2] == [j, h]
                    e[2] |= 1 << i
                    prefix.append((y >> j) & 1)
            out.append((words, z, c, list(slots.values()), t))
        return out

    return sorted(support), traces
