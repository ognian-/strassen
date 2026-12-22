"""Distinguishing traces for four-layer states with exact action price gaps."""

from ..thirtythree import smooth
from functools import cache
from fractions import Fraction
from collections import Counter


def run(times, inputs):
    ids = {}
    roots = Counter()
    pairs = Counter()
    examples = []

    @cache
    def colour(menu, k, r, remaining, floor):
        actions = [
            (max(floor, h.need), x, h.spent, u, v)
            for x, (h, u, v) in menu(k, r).items()
            if h.need <= remaining
        ]
        best = min((t[0] for t in actions), default=None)
        desc = tuple(
            sorted(
                (
                    x,
                    q - best,
                    tuple(
                        colour(menu, w, r - a, remaining - c, max(0, floor - c))
                        if w
                        else -1
                        for a, w in enumerate((v, u))
                    ),
                )
                for q, x, c, u, v in actions
            )
        )
        return ids.setdefault(desc, len(ids))

    def visit(menu, f, g, k, r, b, z):
        labels = []
        for t in (f, g):
            assert b >= t.need
            i = colour(menu, k, r, b - t.spent, max(0, t.need - t.spent))
            key = (k, r, b, t.need, t.spent)
            roots[key, i] += 1
            labels.append(i)
        same = f != g and f.at(z[0]) == g.at(z[0]) and f.at(z[-1]) == g.at(z[-1])
        pairs[same, labels[0] == labels[1]] += 1
        if same and labels[0] != labels[1]:
            examples.append([k, r, b, labels])

    smooth.run(times, inputs, visit)
    # Finite trace depth. Count each pair at its first distinguishing level.
    weights = Counter(i for k, i in roots)

    def ties(groups):
        return sum(n * (n - 1) // 2 for n in groups.values())

    descs = list(ids)

    from math import gcd

    # All positive gaps at all depths must share one scale.
    def quotient(separate):
        ranks = {}
        scales = []
        for sig in descs:
            unit = gcd(
                *(
                    a
                    for x, y, g in sig
                    for a in (y, *(scales[t][1] for t in g if t >= 0))
                )
            )

            def child(t):
                if t < 0:
                    return (-1, 0)
                c, z = scales[t]
                return c, 0 if separate else z // (unit or 1)

            u = gcd(*(q for _, q, g in sig)) if separate else unit
            h = tuple((x, q // (u or 1), tuple(map(child, g))) for x, q, g in sig)
            scales.append((ranks.setdefault(h, len(ranks)), unit))
        groups = {}
        for k, i in roots:
            groups.setdefault(scales[i][0], {}).setdefault(i, k)

        def witness(i, j):
            from collections import deque

            q = deque([(i, j, [])])
            while q:
                a, b, path = q.popleft()
                for (x, u, g), (y, v, h) in zip(descs[a], descs[b], strict=True):
                    assert x == y
                    if u != v:
                        return path + [[x, u, v]]
                    for e, (left, r) in enumerate(zip(g, h)):
                        if left != r:
                            q.append((left, r, path + [[x, e]]))
            raise AssertionError

        examples = []
        for group in groups.values():
            if len(group) > 1:
                a, *rest = group
                for b in rest:
                    w = witness(a, b)
                    examples.append([len(w), group[a], group[b], w])
        return [
            len(groups),
            ties(Counter(scales[i][0] for k, i in roots)),
            sum(len(t) > 1 for t in groups.values()),
            sorted(examples)[:3],
            sorted(Counter(map(len, groups.values())).items()),
            [[i, scales[i][1], k] for i, k in max(groups.values(), key=len).items()],
            sum(len({scales[i][1] for i in g}) != len(g) for g in groups.values()),
        ]

    return dict(
        histories=[
            [
                i,
                str(Fraction(i + 2, 2 * i + 2)),
                str(Fraction(1, i)),
            ]
            for i in range(1, 64, 2)
        ],
        control=[len(roots), len(weights), ties(weights)],
        global_scale=quotient(False),
        local_scale=quotient(True),
    )
