"""Verify every even-support trade on the whole issued code over the integers."""

import json
from itertools import combinations
from pathlib import Path

import numpy as np

from composition.sixtyone.triples import ADVANCED, FIRST, scan
from composition.sixtytwo.retire import decoder, read

from ._write import emit


def triples(v, p):
    def canonical(u):
        u = tuple(u)
        a = next((i % p for i in u if i % p), 0)
        if not a:
            return bytes(len(u))
        b = pow(a, -1, p)
        return bytes(i * b % p for i in u)

    index = {}
    for i, t in enumerate(v):
        a = canonical(t)
        if not any(a):
            return [i]
        if a in index:
            return [index[a], i]
        index[a] = i
    for i, j in combinations(range(len(v)), 2):
        for k in range(1, p):
            c = canonical(x + k * y for x, y in zip(v[i], v[j], strict=True))
            if c in index:
                return [i, j, index[c]]
    return []


def integral(ws, extra):
    # A retirement at the trailing signed unit leaves an integer left inverse.
    base = [w[1:] for w in ws] + ["o0123", "o4567"]
    old = np.array(list(map(read, base)), dtype=np.int64)
    trade = np.array([1 if w[0] == "+" else -1 for w in ws] + [-1, 1])
    # The first projected check and the original signed trade generate the
    # entire old kernel. Gather the projected new rows in a single call.
    pool = sorted({t for terms in extra for t in terms})
    h, _ = decoder(ws, pool, 71)
    basis = (trade.tolist(), h[0][:71] + [0])
    cuts = {w: h[1 + i][:71] + [0] for i, w in enumerate(pool)}
    assert not (np.array(basis) @ old).any()
    assert np.array_equal(
        np.array(list(cuts.values())) @ old, np.array(list(map(read, pool)))
    )
    cases = []
    for terms in extra:
        H = [r + [0] * 8 for r in basis] + [
            cuts[w] + [int(i == j) * -1 for j in range(8)] for i, w in enumerate(terms)
        ]
        cols = list(zip(*H, strict=True))
        for p in (3, 5, 7):
            v = triples(cols, p)
            if v:
                cases.append([p, v])
                break
        else:
            failures, _ = scan(H)
            cases.append(["gcd", failures])
    return cases


def run():
    data = json.loads(
        (Path(__file__).parents[2] / "artifacts/campaign63/trades.json").read_text()
    )
    return {
        key: integral(w, v)
        for key, w, v in zip(
            ("first", "advanced"), (FIRST, ADVANCED), data["survivors"], strict=True
        )
    }


if __name__ == "__main__":
    emit(run)
