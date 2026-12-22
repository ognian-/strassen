"""Common initialization and static fold updates for both prescribed orders."""

from collections import Counter
from itertools import combinations
from math import prod
from .thirtyeight.common import past
from .twentyfour.fold import BITS, intersections

ORDERS = ((2, 256), (256, 2))
PAIR = (391, 422)
CORE = (390, 391, 398, 399, 406, 407, 414, 422, 423, 430, 454, 462, 470, 486)


def image(group, letter):
    return frozenset(v | letter for v in group)


def groups():
    # Use the old maximal groups to propose a cover. The lower bound
    # below checks its own witnesses against the raw 25 answer masks.
    left, right = past(37, "fold")
    common = {
        frozenset(a).intersection(b) for a in left["maximal"] for b in right["maximal"]
    }
    return sorted((a for a in common if not any(a < b for b in common)), key=sorted)


def lower(blocks, cells):
    def ok(g):
        return all(intersections(g, cells))

    owners = Counter(v for g in blocks for v in g)
    assert set(owners) == set(range(512))
    assert Counter(owners.values()) == {1: 496, 2: 12, 4: 4}
    private = [sorted(v for v in g if owners[v] == 1) for g in blocks]
    assert len(private) == 244 and all(private)
    # No two private inputs of distinct blocks can share an initial
    # state, even in a different partition. Check every possible prefix.
    masks = [0, 2, 256] + sorted({258 | e | f for e in BITS for f in BITS})
    for i, g in enumerate(private):
        for h in private[:i]:
            for v in g:
                for w in h:
                    assert any(
                        (row[v | t] & row[w | t]) == 0 for t in masks for row in cells
                    )

    starts = [p for p in private if image(p, 258) == set(PAIR)]
    assert len(starts) == 4 and all(len(p) == 2 for p in starts)
    # Even 245 states cannot split every one of these four pairs.
    base = [tuple(g) for g in private if set(CORE).intersection(g)]
    assert set(base) == {PAIR} | {(v,) for v in CORE if v not in PAIR}
    assert [121] in private
    assert all(v | 258 == v for v in CORE)
    separated = []
    for a, b in combinations(CORE, 2):
        if (a, b) != PAIR:
            t = next(t for t in masks[3:] if not ok((a | t, b | t)))
            separated.append([a, b, t])
    # Each packet needs both an immediate output and one further
    # transition for the values listed in its second component.
    jobs = [(g, g) for g in base]
    special = []
    for e, u in ((16, 407), (64, 486)):
        p = tuple(sorted(image(PAIR, e)))
        allowed = [v for v in CORE if all(ok(image((*p, v), f)) for f in BITS)]
        assert allowed == [u]
        special.extend([(p, p), (tuple(sorted(image(p, 8))), (u | 8,))])
    # At most one extra host. All four special packets are mutually
    # incompatible, and a forced second packet cannot use any core host.
    for (_, a), (_, b) in combinations(special, 2):
        assert any(not ok(image((*a, *b), t)) for t in BITS)
    for _, a in special[1::2]:
        assert all(any(not ok(image((*a, v), t)) for t in BITS) for v in CORE)
    jobs.extend(special)
    # The private 121 host can read both possible first letters.
    assert all(
        any(not ok(image((*after, 121), t)) for t in (2, 256)) for _, after in jobs
    )
    exclude = []
    for p in private:
        if tuple(p) in base or p == [121]:
            continue
        exclude.append(next(x for x in p if all(not ok((*now, x)) for now, _ in jobs)))
    assert len(exclude) == 230
    return dict(
        blocks=len(private),
        private=sum(map(len, private)),
        choices=prod(owners.values()),
        starts=starts,
        excluded=exclude,
        separated=separated,
        special=special,
        lower=len(exclude) + 1 + len(base) + 2,
    )


def construct(blocks, source):
    old = next(t for t in past(37, "fold") if t["order"] == source["order"])
    oldgroups = list(map(frozenset, old["maximal"])) + [frozenset()]
    suffix = {i for layer in source["layers"][2:4] for i, v in layer}
    single = frozenset([121])
    # The duplicate key deliberately directs suffix references to
    # the fresh copy of 121, leaving the original for either first letter.
    assert single in blocks and frozenset() not in blocks
    destinations = {g: i for i, g in enumerate([*blocks, single, frozenset()])}
    mapped = {i: destinations[oldgroups[i]] for i in suffix}
    table = [[0] * len(BITS) for _ in range(len(blocks) + 2)]
    for i, g in enumerate(blocks):
        if i not in mapped.values():
            for e in (2, 256):
                table[i][BITS.index(e)] = next(
                    j for j, h in enumerate(blocks) if image(g, e) <= h
                )
    for i, j in mapped.items():
        table[j] = [destinations[oldgroups[k]] for k in source["table"][i]]
    return table


def replay(blocks, table, cells):
    n = len(table)
    assert n >= len(blocks) and all(
        len(row) == 9 and all(0 <= j < n for j in row) for row in table
    )
    init = {(i, v) for i, g in enumerate(blocks) for v in g}
    assert {v for _, v in init} == set(range(512))
    seen = [set() for _ in range(n)]
    counts = []
    for x, y in ORDERS:
        reached = init
        sizes = []
        for alphabet in (None, [x], [y], BITS, BITS):
            if alphabet:
                reached = {
                    (table[i][BITS.index(e)], v | e)
                    for i, v in reached
                    for e in alphabet
                }
            sizes.append(len(reached))
            for i, v in reached:
                seen[i].add(v)
        counts.append(sizes)
    assert all(g and all(intersections(g, cells)) for g in seen)
    return counts


def run():
    cells = past(24, "dispatch")["cells"]
    assert len(cells) == 25 and all(len(row) == 512 for row in cells)
    blocks = groups()
    cert = lower(blocks, cells)
    machines = []
    for order, source in zip(ORDERS, past(38, "fold"), strict=True):
        assert tuple(source["order"]) == order
        table = construct(blocks, source)
        assert len(table) == cert["lower"]
        machines.append(
            dict(seed=source["order"], table=table, counts=replay(blocks, table, cells))
        )
    return dict(groups=list(map(sorted, blocks)), certificate=cert, machines=machines)


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1))
