"""Six different observations on the same labels, corners and tuple continuations."""

from collections import Counter
from itertools import combinations, product
from math import comb

from ._compass import (
    BOARDS,
    ERRORS,
    P,
    address,
    admitted,
    back,
    board,
    book,
    heading,
    moves,
    order,
    place,
    publics,
    ring,
)


def shell_audit(kind):
    n = 4096
    points = set()
    sides = []
    for i in range(1, n + 1):
        p = place(kind, i)
        assert address(kind, *p) == i
        points.add(p)
        r = ring(kind, *p)
        if r == 0:
            continue
        if kind == "triangle":
            pre = r * (r + 1) // 2
            size = r + 1
        elif kind == "hex":
            pre = 1 + 3 * (r - 1) * r
            size = 6 * r
        else:
            pre = (2 * r - 1) ** 2
            size = 8 * r
        assert pre < i <= pre + size
        if i == pre + size:
            sides.append([r, size, i])
    assert len(points) == n
    return {"count": n, "last_full": sides[-1], "rest": n - sides[-1][2]}


def transition(kind):
    b = board(kind)
    assert len(set(b.coords)) == 32
    assert [address(kind, *p) for p in b.coords] == [
        order(kind, i) for i in range(1, 33)
    ]
    flat = moves(kind)
    counts = []
    for op in range(6):
        keys = Counter(row[op] for row in flat.values())
        counts.append(
            [len(keys), max(keys.values()), sum(comb(t, 2) for t in keys.values())]
        )
    # Inside a fixed previous label compare pairs with identical observation.
    axes = [Counter() for _ in range(6)]
    covers = [set() for _ in range(6)]
    for i in range(1, 33):
        for j in range(i, 33):
            row = flat[i, j]
            for o, v in enumerate(row):
                axes[o][i, v] += 1
            if j == i:
                assert row == (0, 0, 0, 0, (0, 0), (0, 0))
            for k in range(i, j):
                for o, v in enumerate(row):
                    if v == flat[i, k][o]:
                        covers[o].add((i, k, j))
            for h in range(4):
                t = b.observe(i, j, h)
                assert t[:5] == row[:5] and back(*t[5], -h) == t[4]
                if not any(t[5]):
                    assert heading(*t[4], h) == h
    compare = []
    for i, j in combinations(range(6), 2):
        A, B = covers[i], covers[j]
        compare.append(
            [
                i,
                j,
                len(A & B),
                len(A - B),
                len(B - A),
                min(A - B, default=None),
                min(B - A, default=None),
            ]
        )
    assert not any(covers[i] for i in (0, 4, 5))
    return {
        "coordinates": b.coords,
        "global": counts,
        "with_previous": [
            [len(x), max(x.values()), len(y)] for x, y in zip(axes, covers)
        ],
        "pairs": compare,
        "revolution_delta": sorted(Counter(t[1] for t in flat.values()).items()),
    }


def run(times, inputs):
    labels = [(v, t) for v, t in book()]
    assert len({v for v, t in labels}) == len(labels) == 6544
    audit = {k: shell_audit(k) for k in ("square", "hex", "triangle")}
    integer = []
    for start in (1, 2):
        c = [place("square", i + 1 - start) for i in range(2, 33)]
        # 32 consecutive integers, rebased at their own first value, give the
        # identical sequence. Apply the same placement rule to the prime markings.
        assert [
            place("square", z + 1 - start) for z in range(start, start + 32)
        ] == list(board("square").coords)
        assert [place("square", z + 1 - start) for z in P] == list(
            board(f"prime{start}").coords
        )
        integer.append(
            [
                start,
                sorted(Counter(ring("square", *p) for p in c).items()),
                sorted(
                    Counter(
                        max(abs(x - u), abs(y - v))
                        for (x, y), (u, v) in combinations(c, 2)
                    ).items()
                ),
            ]
        )
    allow = []
    for B, e in product((8, 16, 32), ERRORS):
        vals = Counter(len(t) for v, t in labels if admitted(v, B, e))
        allow.append([B, e, *[vals[j] for j in range(1, 4)]])
    shapes = {}
    for kind in BOARDS:
        t = transition(kind)
        strata = []
        for op in range(6):
            all_ = publics(kind, 32, 0, op)
            assert sum(map(len, all_.values())) == sum(len(v) for _, v in labels)
            if op in (0, 4, 5):
                assert max(map(len, all_.values())) == 1
            stats = []
            for n in (1, 2, 3):
                w = Counter(len(F) for (a, p, _), F in all_.items() if a == n and not p)
                assert sum(j * x for j, x in w.items()) == comb(31 + n, n)
                stats.append(
                    [sum(w.values()), max(w), sum(x * comb(j, 2) for j, x in w.items())]
                )
            strata.append(stats)
        t["whole"] = strata
        shapes[kind] = t
    return {
        "measurements": "gap signed_ring recoiled_gap distance vector transported",
        "triples": "lists largest pairs",
        "shells": audit,
        "common_integers": integer,
        "allowed": allow,
        "boards": shapes,
    }
