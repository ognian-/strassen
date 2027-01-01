"""Parity projections at 78 and the only one-change retirement in the trade census."""

import json
from itertools import combinations
from pathlib import Path

import numpy as np

from composition.sixtyone.triples import FIRST, STATES
from composition.sixtytwo.retire import decoder, read, scan

from ._write import emit
from .integral import triples
from .survive import stock


def matching(s):
    if not s:
        yield []
        return
    for i in range(1, len(s)):
        for t in matching(s[1:i] + s[i + 1 :]):
            yield [s[0] + s[i]] + t


def rank(m, p):
    x = m.copy() % p
    k = 0
    for i in range(x.shape[1]):
        t = np.flatnonzero(x[k:, i])
        if len(t):
            j = k + t[0]
            x[[k, j]] = x[[j, k]]
            z = x[k] * pow(int(x[k, i]), -1, p) % p
            x = (x - x[:, i, None] * z) % p
            x[k] = z
            k += 1
    return k


def check():
    _, items = stock()
    data = np.array([read(w) for w in items])
    vertices = np.array([[int(a in t) for a in "01234567"] for t in STATES])
    support = np.array([STATES.index("".join(sorted(w[-4:]))) for w in items])
    residual = (data @ vertices - vertices[support]) % 2
    assert residual[:70].all() and not residual[70:].any()
    cuts = np.array(
        [
            [int(all(len(set(p) & set(t)) == 1 for p in m)) for t in STATES]
            for m in matching("01234567")
        ]
    )
    assert np.array_equal(data @ cuts.T % 2, cuts.T[support])
    pairs = list(combinations("01234567", 2))
    inc = np.array([[int(a in t and b in t) for t in STATES] for a, b in pairs])
    return {
        "vertices": rank(vertices, 2),
        "transversals": len(cuts),
        "matching_rank": rank(cuts, 2),
        "ord7": rank(data[:70], 7),
        "pairs": rank(inc, 7),
    }


def run():
    record = json.loads(
        (Path(__file__).parents[2] / "artifacts/campaign63/survive.json").read_text()
    )
    out = []
    for j, c in enumerate(record["retire"]):
        for i, (_, words) in enumerate(c["trials"]):
            for word in words:
                assert j < 13
                h, _ = decoder(FIRST, c["extra"] + [word], i)
                fail = triples(list(zip(*h, strict=True)), 3)
                out.append([j, i, word, fail or scan(h)])
    return {"retire": out, "direct": check()}


if __name__ == "__main__":
    emit(run)
