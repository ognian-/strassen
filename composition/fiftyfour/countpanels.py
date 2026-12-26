"""Test the general prefix-component criterion on every two-window decision."""

from collections import Counter
from random import Random

import numpy as np

from ..fortyseven.common import get
from ._clauses import Table, recover
from ._cutcounts import Prefixes, exhaustive


def channels(S):
    y = np.arange(1 << 14)
    x = ((y & 1) << 1) | ((y & 2) << 2) | ((y & 4) << 3) | ((y >> 3) << 7)
    a = np.unpackbits(
        np.frombuffer(S.to_bytes(32768, "little"), dtype=np.uint8), bitorder="little"
    )
    Y = []
    for f in range(16):
        g = sum(((f >> j) & 1) << (2 * j) for j in range(4))
        Y.append(int.from_bytes(np.packbits(a[x | g], bitorder="little"), "little"))
    return Y


def check(truth, panel):
    # Independent forward check. Does each answer to the proposed
    # measurements determine the decision for every public flag word?
    x = np.arange(1 << 14, dtype=np.uint32)
    key = np.bitwise_count(x).astype(np.uint64)
    for i, j in panel:
        mask = (2 << j) - (1 << i)
        key = key * 15 + np.bitwise_count(x & mask)
    ix = np.argsort(key)
    same = key[ix[:-1]] == key[ix[1:]]
    table = np.unpackbits(
        np.frombuffer(
            b"".join(y.to_bytes(2048, "little") for y in truth), dtype=np.uint8
        ),
        bitorder="little",
    ).reshape(-1, 1 << 14)
    assert np.array_equal(table[:, ix[:-1][same]], table[:, ix[1:][same]])


def run(times, inputs):
    trials = []
    r = Random(892)
    for n in range(2, 7):
        G = Prefixes(n)
        counter = Counter()
        for i in range(28):
            values = [r.getrandbits(1 << n) for j in range(1 + i % 3)]
            if i >= 14:
                mask = r.randrange(1 << n)
                values = [
                    sum(
                        1 << x for x in range(1 << n) if (x & mask).bit_count() <= i % 3
                    )
                ]
            _, _, panel, _, _ = G.solve(values)
            assert len(panel) == exhaustive(n, values)
            counter[len(panel)] += 1
        trials.append([n, sorted(counter.items())])
    T = Table()
    Q = Prefixes(14)
    counts = Counter()
    records = []
    peak = -1
    certificate = None
    for i, M in enumerate(get("twoblocks", inputs)["classes"]):
        truth = channels(recover(M, T))
        a, b, P, n, W = Q.solve(truth)
        U, V, H, _, _ = Q.solve(truth[:1])
        assert len(H) <= len(P)
        check(truth, P)
        check(truth[:1], H)
        counts[len(H), len(P), len(a)] += M["permissions"]
        records.append([a, b, P, n, len(W), U, V, H])
        if len(P) > peak or (len(P) == peak and len(H) > certificate[1]):
            peak = len(P)
            certificate = [i, len(H), W]
    return {
        "controls": trials,
        "counts": sorted(counts.items()),
        "rows": records,
        "worst": certificate,
    }
