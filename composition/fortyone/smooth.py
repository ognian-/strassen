"""Distinguishing traces for four-layer states with exact action price gaps."""

from ..thirtythree import smooth
from functools import cache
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

        def classify(sig):
            h = Counter()
            for group in groups.values():
                h.update(Counter(sig(i) for i in group).values())
            return sorted(h.items())

        @cache
        def gaps(i):
            return [q for _, q, _ in descs[i]]

        @cache
        def mark(i, depth):
            # One marker of mass 1 per menu. Its updated probability
            # 1/(2+sum gaps) recovers the marked total.
            return (
                sum(gaps(i)),
                tuple(mark(t, depth - 1) for x, q, g in descs[i] for t in g if t >= 0)
                if depth
                else (),
            )

        extra = []
        for g in groups.values():
            by = {}
            for i in g:
                by.setdefault(scales[i][1], []).append(i)
            for u, cls in by.items():
                if len(cls) < 2:
                    continue
                d = next(
                    d for d in range(10) if len({mark(i, d) for i in cls}) == len(cls)
                )
                extra.append(
                    [u, len(cls), d, [list(g[i]) for i in cls], witness(*cls[:2])]
                )
        return dict(
            classes=len(groups),
            global_gcd=classify(lambda i: scales[i][1]),
            levels=[classify(lambda i: (scales[i][1], mark(i, d))) for d in range(5)],
            marked_only=[classify(lambda i: mark(i, d)) for d in range(5)],
            extra=extra,
        )

    return dict(
        control=[len(roots), len(weights), ties(weights)],
        shared=quotient(False),
        local=quotient(True),
    )
