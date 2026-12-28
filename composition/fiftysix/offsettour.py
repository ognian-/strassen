"""Pay all first replies, then one contingent address for each class still tied."""

import json
from base64 import b85decode
from itertools import combinations
from zlib import decompress

import numpy as np

from ..fiftyfour.common import past
from .nocolumn import WIDTH, antichain, partition, weighted

REQUIRES = ("nocolumn",)


def data(panel):
    P = json.loads(decompress(b85decode("".join(panel["payload"]))))
    A = np.full((2092, WIDTH), -(2**31), np.int32)
    index = {}
    for i, (r, s, row) in enumerate(P["rows"]):
        A[i, : len(row)] = row
        index[r, s] = i
    return A, index, P["ties"]


def obligations(A, groups):
    # All pair differences inside a class must hold at the same address.
    pairs = [p for g in groups for p in combinations(g, 2)]
    i, j = map(list, zip(*pairs, strict=True))
    start = np.cumsum([0] + [len(g) * (len(g) - 1) // 2 for g in groups[:-1]])
    H = np.logical_and.reduceat(A[i] != A[j], start)
    return [
        int.from_bytes(q.tobytes(), "little")
        for q in np.packbits(H, axis=1, bitorder="little")
    ]


def quote(A, j, B, old, ties):
    groups = partition(dict(enumerate(A[:, j].tolist())), None, True)
    R = [g for g in groups if len(g) > 1]
    mandatory = obligations(A, R)
    assert all(mandatory)
    test = antichain([1 << j, *mandatory])
    offer = weighted(test, ties)
    J = offer["addresses"]
    charges = []
    for bank in (*B, J):
        mask = sum(1 << p for p in bank)
        charges.append(j in bank and all(q & mask for q in mandatory))
    assert charges[-1]
    # Literal second decisions with zero-based address tie-breaking.
    totals = {}
    messages = 0
    exceptional = []
    for g, q in zip(R, mandatory, strict=True):
        addr = next(p for p in J if q >> p & 1)
        assert len(set(A[g, addr].tolist())) == len(g)
        totals[addr] = totals.get(addr, 0) + len(g)
        messages += len(g) * (len(g) - 1).bit_length()
        if set(g) & old:
            exceptional.append([len(g), len(old.intersection(g))])
    first = (len(groups) - 1).bit_length()
    return {
        "start": j,
        "price": [
            offer["minimum"],
            offer["exceptions"],
            offer["storage"],
            2092 + sum(totals.values()),
            2092 * first + messages,
        ],
        "install": J,
        "traffic": sorted(totals.items()),
        "groups": [len(groups), len(R), max(map(len, R)), first],
        "survive": charges[:-1],
        "exceptions": sorted(exceptional),
        "reduced": [len(test), offer["packing"]],
    }


def frontier(rows):
    by = {}
    for v in rows:
        k = tuple(v["price"][2:])
        by.setdefault(k, []).append(v["start"])
    return sorted(
        [p, v]
        for p, v in by.items()
        if not any(
            t != p and all(x <= y for x, y in zip(t, p, strict=True)) for t in by
        )
    )


def run(times, inputs):
    panel = json.loads((inputs / "nocolumn.json").read_text())
    A, index, ties = data(panel)
    lv = past(55, "lastcolumn")
    banks = [
        lv["fixed"]["addresses"],
        lv["both"]["addresses"],
        panel["solo"][1],
        panel["joint"][0]["addresses"],
    ]
    old = {index[tuple(x)] for x, g in lv["rows"][-1]["exceptional"][0]}
    assert len(old) == 8
    for J in banks:
        assert len({tuple(v) for v in A[:, J].tolist()}) == 2092
    table = []
    for j, k, h, v in panel["adaptive"]["tests"]:
        if v:
            row = quote(A, j, banks, old, ties)
            assert (
                row["price"][3] == v
                and row["groups"][1] == k == h
                and row["price"][2] >= panel["joint"][0]["storage"]
            )
            table.append(row)
    assert len(table) == 76
    retained = [
        [r["start"] for r in table if r["survive"][k]] for k in range(len(banks))
    ]
    assert retained[1] == panel["adaptive"]["old"]
    return {
        "banks": banks,
        "existing": retained,
        "frontier": frontier(table),
        "table": table,
    }
