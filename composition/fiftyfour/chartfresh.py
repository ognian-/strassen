"""New chart keys, scores of frozen probe sequences and disjointness controls."""

from collections import Counter
from hashlib import sha256
from random import Random

from ..fiftythree._frames import (
    FRAMES,
    MENU,
    basis,
    direct,
    expand,
    frames,
    key,
    physical,
)
from ..fiftythree.pencils import solve
from ..fortyseven.common import get
from .chartlearn import (
    fastsummary,
    measure,
    mix,
    normalized,
    price,
    signature,
    survival,
    table,
)


def address(X):
    a, b, c, d = normalized(X)
    assert a ^ b ^ c ^ d == 65535
    return (a >> 4) + ((b >> 4) << 12) + ((c >> 4) << 24)


def diagonal():
    for k in range(7 * 7):
        a, b = divmod(k, 7)
        for U in frames():
            yield [
                sum(x << (4 * i) for i in range(4) if (1 + 2 * t) >> i & 1)
                for t, x in zip((7, 7, a, b), U, strict=True)
            ]


def fresh():
    old = {address(physical(i)) for i in range(2 * FRAMES * len(MENU))}
    initial = len(old)
    rng = Random(54201)
    ordinary = []
    skips = Counter()
    while len(ordinary) < 4096:
        v = sum(
            rng.randrange(16) << (12 * j + 4 * k) for k in range(3) for j in range(3)
        )
        if v in old:
            skips["random"] += 1
            continue
        old.add(v)
        ordinary.append(v)
    plus = []
    for W in diagonal():
        v = address(W)
        if v in old:
            skips["diagonal"] += 1
            continue
        old.add(v)
        plus.append(v)
        if len(plus) == 256:
            break
    assert len(plus) == 256 and len(old) == initial + 4096 + 256
    return ordinary, plus, initial, skips


def evaluation(counts, frozen, best):
    winner = price(counts, frozen["best"][1])
    natural = price(counts, frozen["natural"][1])
    assert winner[-1] == natural[-1] == 0
    return {"frozen": winner, "natural": natural, "refit": best}


def run(times, inputs):
    f = get("chartlearn", inputs)
    raw, good, old, skips = fresh()
    X = []
    yes = 0
    positives = 0
    for i, v in enumerate(raw + good):
        x = mix(expand(v))
        S = basis(x)
        assert v == address(x) == key(S)
        ok = direct(S)
        assert ok == (signature(x) == 127) == (solve(x)[0] is not None)
        if i >= len(raw):
            assert ok
            positives += 1
        elif ok:
            yes += 1
        else:
            X.append(x)
    N = survival([signature(x) for x in X])
    G = table(X)
    Z = measure(G)
    comparisons = {"known": evaluation(N, f["known"], fastsummary(N))}
    for label, q in Z.items():
        comparisons[label] = evaluation(G, f["general"][label], q)
    zeros = Counter(signature(x) for x in X)
    return {
        "previous": old,
        "randomPositive": yes,
        "addedPositive": positives,
        "discarded": skips,
        "prices": comparisons,
        "sha256": sha256(
            b"".join(v.to_bytes(5, "little") for v in raw + good)
        ).hexdigest(),
        "answers": sorted(zeros.items()),
        "samples": [raw[:3], good[:3]],
    }
