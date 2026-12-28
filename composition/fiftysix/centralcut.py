"""One fixed supported pure braid on an unbounded same-edge family."""

import json
from collections import Counter
from itertools import pairwise, product
from pathlib import Path

from ..fiftyfive import peripheral as p
from ..lvi_pilot import transport as t

P = (1, 2, 3, 4)
W = (2, 3, 4)
BETA = (-3, -3, -2, -2)
X, Y = p.X, p.Y


def spelling(path):
    unit = [p.POINTS[ord(x) - 65] for x in path]
    edges = list(pairwise(unit))
    return Counter(edges), p.reduce_word(sum((p.TREE[ab] for ab in edges), ()))


def signed(w):
    g = 0
    d = [0] * 5
    for v in w:
        s = 1 if v > 0 else -1
        if abs(v) == 3:
            g += s
        else:
            d[abs(v)] += s * g
    assert g == 0
    return [d[j] - d[1] for j in (2, 4)]


def power(q):
    return W * q if q >= 0 else p.inverse(W) * (-q)


def based(q):
    return p.reduce_word((1,) + power(1 - q) + (-3,) + power(q))


def steps(q):
    return BETA * q if q >= 0 else p.inverse(BETA) * (-q)


def chart(q):
    g = steps(q)
    h = tuple(p.motion(w, g) for w in p.canonical(4))
    assert p.reduce_word(sum(h, ())) == P and [v[len(v) // 2] for v in h] == list(P)
    assert p.realize(h) is not None
    assert p.motion(W, g) == W and p.motion((1,), g) == (1,)
    assert p.motion((3,), g) == p.reduce_word(power(-q) + (3,) + power(q))
    assert p.motion(X, g) == based(q)
    assert signed(based(q)) == [-q, 1 - q]
    # Two oriented winding differences on the overlap with labeled first leg.
    overlap = []
    for rev in [1, -1]:
        turn = (q - rev * q) % 4
        assert turn in (0, 2)
        overlap.append([q, rev * q, turn, 1 + int(turn == 2)])
    return {"q": q, "word": based(q), "images": h, "overlap": overlap}


def frame(w):
    g = t.I
    images = [t.I, t.B, t.compose(t.A, t.A), t.I]
    for v in w:
        x = images[abs(v) - 1]
        g = t.compose(x if v > 0 else t.inverse(x), g)
    return g


def runs():
    for i in [1, 2]:
        assert [p.motion((j,), seq) for j in P for seq in [(i, i + 1, i)]] == [
            p.motion((j,), (i + 1, i, i + 1)) for j in P
        ]
    assert all(p.motion((j,), (1, 3)) == p.motion((j,), (3, 1)) for j in P)
    a, x = spelling("ABCDEFDBFA")
    b, y = spelling("ABFDBCDEFA")
    _, z = spelling("ABCDBFDEFA")
    _, v = spelling("ABCDEFA")
    assert a == b and (x, y, z, v) == (X, Y, p.Z, P)
    left, right = frame(X), frame(Y)
    assert left[1] == 4 and right[1] == -4
    assert frame(X * 2) == frame(Y * 2) == t.I
    receipts = []
    for n in range(1, 8):
        seen = set()
        for code in product((0, 1), repeat=n):
            first = sum((X if j else P for j in code), ())
            second = sum((Y if j else P for j in code), ())
            assert p.motion(first, BETA) == second
            assert p.motion(second, p.inverse(BETA)) == first
            assert (p.P.conjugacy(first) != p.P.conjugacy(second)) == bool(sum(code))
            seen.add(p.P.conjugacy(first))
        receipts.append([n, 2**n, len(seen)])
    return [receipts, left, right]


def run(times, inputs):
    hist = json.loads(
        (
            Path(__file__).resolve().parents[2] / "artifacts/campaign55/peripheral.json"
        ).read_text()
    )
    counts, table = p.analyze()
    assert counts == hist["walks"] and json.loads(json.dumps(table)) == hist["charts"]
    return {
        "walks": counts,
        "routes": runs(),
        "lifts": [chart(i) for i in range(-4, 5)],
    }
