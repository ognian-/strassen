"""One physical installation, an irreversible extension, or a switch of inputs."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

from ..fiftynine._edge import I
from ..fiftynine.closures import SIGNS
from ..fiftyseven.rightsets import read
from ..sixty import movement_phase as p

BALANCED = {3, 5, 6}


def legal(mats, suffix):
    """Integer knot test and the exponent zero test use a common reduction."""
    m = [p.times(M, suffix) for M in mats]
    if not all(p.tr(x) % 2 and p.tr(x) % 13 != 2 for x in m):
        return None
    zero = [0] * 14
    for j, (a, b, c, d) in enumerate(m):
        for i in range(13):
            if (c * i * i + (d - a) * i - b) % 13 == 0:
                zero[i] |= 1 << j
        if c % 13 == 0:
            zero[13] |= 1 << j
    cuts = tuple(sorted({min(x, 15 - x) for x in zero} - {0}))
    return cuts, zero


def graph(mats):
    start = {I: ""}
    fifo = [I]
    for v in fifo:
        for a, t in SIGNS.items():
            w = tuple(q % 26 for q in p.times(v, t))
            if w not in start:
                start[w] = start[v] + a
                fifo.append(w)
    assert len(start) == 13104
    levels = Counter()
    slots = Counter()
    first = {}
    for v, w in start.items():
        outcome = legal(mats, v)
        if outcome is None:
            continue
        cuts, zeros = outcome
        b = len(BALANCED.intersection(cuts))
        slots[cuts] += 1
        levels[len(w), b] += 1
        first.setdefault(cuts, (w, zeros))
    assert len(slots) == 72 and sum(slots.values()) == 1578
    costs = [min(i for i, k in levels if k >= b) for b in range(4)]
    assert costs == [0, 4, 4, 10]
    return {
        "size": len(start),
        "levels": sorted(levels.items()),
        "minimum": costs,
        "menus": [[k, slots[k], *first[k]] for k in sorted(slots)],
    }


def columns(mats):
    out = []
    for word in ("", "aa", "AAAA", "AbbA", "AAAABB", "bbbAAAAbbb"):
        cuts, z = legal(mats, p.matrix(word))
        real = [p.times(m, p.matrix(word)) for m in mats]
        assert z == [
            sum(1 << j for j, t in enumerate(real) if p.area(t, v, 13) == 0)
            for v in p.DIRS
        ]
        out.append([word, cuts, z])
    assert out[1][1] == (1, 2, 4, 7)
    assert out[2][1] == (1, 3, 6, 7)
    assert [out[i][-1][q] for i, q in [(2, 3), (2, 5), (3, 11), (4, 9)]] == [
        6,
        3,
        5,
        10,
    ]
    assert BALANCED <= set(out[-1][1])
    return out


def balances(e):
    # x is one plus the remaining lie credit for a location, saturated at zero.
    @cache
    def worst(x):
        if len(x) == 1:
            return 3 * x[0] - 1
        yes = tuple(sorted([x[-1], *(a - 1 for a in x[:-1] if a > 1)]))
        no = tuple(sorted([*x[:-1], *([x[-1] - 1] if x[-1] > 1 else [])]))
        return 1 + max(worst(yes), worst(no))

    t = 8 * (e + 1)
    start = (e + 1,) * 8
    assert worst(start) == t + 1
    # Label only. If all answers are negative through e complete rounds,
    # read all eight second inputs just once. Otherwise use ordinary balance.
    z = t
    for i in range(8 * e):
        yes = tuple(sorted([start[-1], *(x - 1 for x in start[:-1] if x > 1)]))
        z = max(z, i + 1 + worst(yes))
        start = tuple(sorted([*start[:-1], start[-1] - 1]))
    assert start == (1,) * 8 and z == t
    return [e, z, t + 1, worst.cache_info().currsize]


def zeroes():
    out = []
    for j, (label, loc, r) in enumerate(p.records()):
        A = [d for d in range(8) if r[2 * d] == 0]
        B = [d for d in range(8) if r[2 * d + 1] == 0]
        assert A == [loc]
        assert B == ([(loc + (1 if j % 2 else -1)) % 8] if label else [])
        out.append([label, loc, 1 - 2 * (j % 2), B])
    assert len({(a, b, c) for a, b, c, _ in out}) == 32
    assert len({(a, b, tuple(d)) for a, b, c, d in out}) == 24
    return out


def fixed17(rows, e, r):
    d = 2 * e + r + 1
    a = [d // 2] + [(d + 1) // 2] * 7
    b = [d] * 8

    def code(t):
        return [i == t[1] for i, v in enumerate(a) for _ in range(v)] + [
            i in t[-1] for i, v in enumerate(b) for _ in range(v)
        ]

    words = [code(t) for t in rows]
    separate = Counter()
    for i, j in combinations(range(len(rows)), 2):
        x, y = rows[i], rows[j]
        if x[:2] == y[:2] and x[-1] == y[-1]:
            assert words[i] == words[j]
            continue
        dist = sum(a != b for a, b in zip(words[i], words[j], strict=True))
        assert dist >= d
        separate[dist] += 1
    return [e, r, a, b, sorted(separate.items())]


def run():
    old = read("movement_phase", 60)
    mats = p.quartet()
    assert [[v % 13 for v in m] for m in mats] == old["matrices"]
    assert old["first_failure"]["order"] == [[4, 11, False, 803], [11, 4, False, 803]]
    assert p.matrix("aba") == p.matrix("bab")
    assert p.matrix("aabbaa") != p.matrix("bbaabb")
    assert p.matrix("aabbAABB") == (13, 8, 8, 5)
    signed = old["signed"]
    assert [[r[2], r[3]] for r in signed[0][2][-2:]] == [[48, 0], [48, 48]]
    assert old["commutator"]["pair"][-1] == ["aabb", 0, 16]
    lost = [row[:4] for row, _ in read("movement_gauge2", 60)["adaptive"]]
    assert lost == [[0, 4, 7, -1], [1, 4, 6, -1]]
    rows = zeroes()
    return {
        "graph": graph(mats),
        "short": columns(mats),
        "opening": old["first_failure"]["order"],
        "signed": signed,
        "locator": lost,
        "statuses": rows,
        "balance": [balances(e) for e in range(13)],
        "fixed": [fixed17(rows, e, r) for e in range(5) for r in range(3)],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
