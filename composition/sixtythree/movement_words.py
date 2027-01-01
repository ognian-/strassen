"""Simultaneous covers of the frozen and movable six-drop intervals."""

from fractions import Fraction as Q
from functools import cache

from ..sixtytwo import movement_fifteen as prior
from ._write import emit

z = prior.z
D = prior.D


def bank():
    return [
        (u, 1 << len(u), 3 ** u.count("1"), -z.old.update(0, 0, u), l, h)
        for l, h, u in z.parts(1, Q(9, 5))
        if u[0] == "0" and len(u) <= 15
    ]


def allowed(cells):
    rights = []
    for u, m, p, g, l, h in bank():
        for j, (a, b) in enumerate(cells):
            left = max(l, (a * m + g) / p)
            right = min(h, (b * m + g) / p)
            if left < right:
                rights.append((left, right, u, j))
    return sorted(rights)


def compulsory(cells, R):
    masks = {}
    requires = [set() for _ in cells]
    for s, (a, b) in enumerate(cells):
        short = [e for e in R if e[0] <= b and a <= e[1]]
        bounds = sorted(
            {a, b, *(t for l, h, _, _ in short for t in (l, h) if a < t < b)}
        )
        for y in bounds:
            choices = [(u, j) for l, h, u, j in short if l < y < h]
            at = frozenset(u for u, j in choices)
            requires[s].add(sum(1 << j for j in {j for u, j in choices}))
            assert at, (s, y)
            masks.setdefault(at, [s, str(y)])
    return {k: v for k, v in masks.items() if not any(w < k for w in masks)}, requires


def shrink(requires, inside):
    # Greatest subfamily permitted by relaxed transitions after deleting a given cell.
    while True:
        outside = [
            i
            for i in inside
            if any(not (m & sum(1 << j for j in inside)) for m in requires[i])
        ]
        if not outside:
            return sorted(inside)
        inside.difference_update(outside)


def solve(masks):
    @cache
    def cover(todo):
        if not todo:
            return ()
        return min(
            (
                tuple(sorted((u,) + cover(tuple(w for w in todo if u not in w))))
                for u in todo[0]
            ),
            key=lambda row: (len(row), row),
        )

    return cover(
        tuple(sorted((tuple(sorted(w)) for w in masks), key=lambda w: (len(w), w)))
    )


def frozen():
    data = z.old.read("movement_fifteen", 62)
    cells = [(Q(a, D), Q(b, D)) for a, b in data["cells"]]
    R = allowed(cells)
    my, requires = compulsory(cells, R)
    words = solve(my)
    initial = {x["sample"]["trail"][0][0] for x in data["entries"]}
    forced = sorted(initial | set(solve({m for m in my if not initial & m})))
    assert len(forced) == len(words)
    j = 10
    assert all(cells[j][0] < Q(x["height"]) < cells[j][1] for x in data["entries"])
    drops = [shrink(requires, set(range(len(cells))) - {z}) for z in range(len(cells))]
    print(
        "minimum",
        len(words),
        len(my),
        [z for z, a in enumerate(drops) if j in a],
        flush=True,
    )
    return cells, forced, R, my, drops


def certify(cells, words, R):
    charts = []
    for i, (l, h) in enumerate(cells):
        while l <= h:
            far, near, u, j = max(
                (b, a, u, j) for a, b, u, j in R if a < l < b and u in words
            )
            # Use positive overlap even if the outer endpoint is an obligation.
            other = max(
                (b for a, b, w, k in R if a < far < b and w in words), default=far
            )
            if far > h:
                y = h
            else:
                y = (
                    far
                    + max(
                        l,
                        min(
                            a
                            for a, b, w, k in R
                            if a < far and b == other and w in words
                        ),
                    )
                ) / 2

            def chart(x, y, level, near=near, far=far, u=u, i=i, j=j):
                gap = min((x - near) / 10, (far - y) / 10, Q(1, 10000000))
                try:
                    row = z.chart(x - gap, y + gap, u)
                except AssertionError:
                    if level == 0:
                        raise ValueError([x, y, u])
                    chart(x, (x + y) / 2, level - 1)
                    chart((x + y) / 2, y, level - 1)
                else:
                    charts.append([i, j, *row])

            chart(l, y, 5)
            if y >= h:
                break
            assert l < y
            l = y
    assert {row[4] for row in charts} == set(words)
    return charts


def run():
    cells, words, R, masks, drops = frozen()
    charts = certify(cells, words, R)
    prev = z.old.read("movement_fifteen", 62)
    samples = []
    roots = z.old.read("movement_entry", 58)["entrance"]["progressions"][-1][2]
    for v in prev["entries"]:
        u, _, q = v["sample"]["trail"][0]
        samples.append(prior.sample(v["entry"], roots[0][0], charts, (u, q), 32))
    receipts = [
        [sorted(w), p]
        for w, p in sorted(masks.items(), key=lambda z: (len(z[0]), sorted(z[0])))
    ]
    weight = max(Q(m, p) for u, m, p, g, l, h in bank())
    assert 16 * weight < 1 and 17 * weight > 1
    return {
        "lessons": receipts,
        "words": words,
        "dilution": str(weight),
        "charts": charts,
        "samples": samples,
        "after_deletion": drops,
    }


if __name__ == "__main__":
    emit(run)
