"""Two exact scope checks for the occupancy and two-append conclusions."""

from collections import Counter
from itertools import pairwise, permutations
from time import perf_counter

from ..fiftyfour.bookupdate import (
    Group,
    N,
    best_rows,
    book,
    decode,
    gamma,
    pack,
    pieces,
    receipt,
)
from ..fiftyfour.common import past


def occ(word):
    return "".join(sorted(word))


def arcs(word):
    return Counter((occ(word[:i]), ch) for i, ch in enumerate(word))


def schedules():
    forbidden = {"A", "BC", "AABC", "ABBCD"}
    all_words = {"".join(p) for p in permutations("AABBCD")}
    legal = {
        w for w in all_words if not any(occ(w[:i]) in forbidden for i in range(1, 6))
    }
    x, y = "CABBAD", "CABDAB"
    start, target = ("BAC" + s[3:] for s in (x, y))
    assert x in legal and y in legal and start in legal
    paths = {start: [start]}
    todo = [start]
    for w in todo:
        for i in range(5):
            z = w[:i] + w[i : i + 2][::-1] + w[i + 2 :]
            if z in legal and z not in paths:
                todo.append(z)
                paths[z] = paths[w] + [z]
    assert len(legal) == 52 and legal - set(todo) == {x}
    path = paths[target]
    assert len(path) == 10
    squares = []
    boundary = Counter()
    for w, z in pairwise(path):
        i = next(i for i in range(5) if w[i] != z[i])
        base = occ(w[:i])
        a, b = w[i : i + 2]
        assert z == w[:i] + b + a + w[i + 2 :]
        squares.append([base, a, b])
        boundary.update([(base, a), (occ(base + a), b)])
        boundary.subtract([(base, b), (occ(base + b), a)])
    desired = arcs(x)
    desired.subtract(arcs(y))
    assert boundary == desired
    return {
        "forbidden": sorted(forbidden, key=lambda w: (len(w), w)),
        "all": len(all_words),
        "legal": len(legal),
        "connected": len(todo),
        "pair": [x, y],
        "path": path,
        "squares": squares,
    }


def appends(code):
    prices, winners = best_rows(code)
    assert prices[0] == 17

    def emit(y):
        if prices[y] == 17:
            return "0" + format(y, "016b")
        x = min(winners[y])
        return "1" + code[x] + gamma(y - x)

    bits = "".join(map(emit, range(N)))
    assert len(bits) == sum(prices)
    expected = b"".join(y.to_bytes(2, "big") for y in range(N))
    sizes = []
    tail = []
    for j in range(3):
        file = pack(bits)
        assert decode(file, N + j, code) == expected
        sizes.append([len(bits), len(file)])
        tail.append(file[137355:].hex())
        if j < 2:
            bits += emit(0)
            expected += b"\0\0"
    return {"lengths": sizes, "suffix": tail}


def gain(lengths):
    near = {x + d for x, b in lengths.items() if b == 12 for d in (-1, 1)}
    return sum(15 - b for b in lengths.values()) + len(near - lengths.keys())


def directories():
    groups = [Group.make(C) for C in pieces([x for x, _ in book() if x < N])]
    load = sum(g.load for g in groups)
    optimum = sum(g.score for g in groups)
    assert (load, optimum) == (12418, 29512)
    changes = past(54, "bookupdate")["changes"]
    patch = {}
    revised = []
    for group, request in zip(groups[:2], (3, 83), strict=True):
        first = group.sites[0]
        chosen = changes[str(request)][str(first)]
        assert len(set(chosen)) == len(chosen) and set(chosen) <= set(group.sites)
        z = sum(1 << (x - group.start) for x in chosen)
        new, old = group.lengths(z), group.lengths(group.plans[0])
        assert sum(1 << (14 - b) for b in new.values()) == group.load

        assert gain(old) - gain(new) == 1
        patch[first] = z
        revised.append([first, group.coordinates(group.plans[0]), chosen])
    a, b = (appends(receipt(groups, q)) for q in ({}, patch))
    assert 6 * (17 * N - a["lengths"][0][0]) == optimum + 5 * load
    assert b["lengths"][0][0] == a["lengths"][0][0] + 2
    assert [v[1] - u[1] for u, v in zip(a["lengths"], b["lengths"], strict=True)] == [
        0,
        0,
        1,
    ]
    return {
        "load": load,
        "max_score": optimum,
        "replacements": revised,
        "minimum": a,
        "rounded_tie": b,
    }


def run(times, inputs):
    begin = perf_counter()
    paths = schedules()
    times["paths"] = perf_counter() - begin
    begin = perf_counter()
    codes = directories()
    times["directories"] = perf_counter() - begin
    return {"schedules": paths, "directories": codes}
