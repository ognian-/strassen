"""Price the lost (old pair, spare) rights behind the best redesign."""

import argparse
import json
from collections import Counter
from pathlib import Path

from ..fiftyseven.calibrations_spares import extend
from ..fortyseven.common import past
from .calibrationskits import PAIRS, WANTS, names, signature, solve


def price(orig, hist):
    K = sum(1 << j for j in orig["palette"])
    labels = hist["start"]
    _, single, A = signature(labels)
    rights = {
        tuple(p): sum(1 << j for j in a[0])
        for (_, W, _), a in zip(orig["leaves"], hist["rows"], strict=True)
        for p in W
    }
    count = Counter(x for v in rights.values() for x in names(v))
    assert sorted(count.values()) == [10, 13, 14, 23, 30]
    assert len(rights) == 55
    lost = 4, 7
    choices = []
    offers = []
    for i, adj in enumerate(A):
        assert not rights[PAIRS[i]] & ~single[PAIRS[i]]
        assert (K & single[PAIRS[i]]).bit_count() <= 3
        for ell, (t, h, m) in enumerate(adj):
            R = K & m
            if not R or R.bit_count() > 2:
                continue
            if WANTS.index(lost) in names(h):
                choices.append([t, names(R)])
                assert (rights[lost] & ~R).bit_count() >= 2
            if rights[PAIRS[i]] & ~R:
                continue
            opt = sum(
                1 << a
                for a in names(h)
                if not rights[WANTS[a]] & ~R
                or WANTS[a] == lost
                and (rights[lost] & ~R).bit_count() == 2
            )
            if opt:
                offers.append((i, opt, ell))
    path = solve(0, offers)
    W = {j: (c, l) for j, c, l in path}
    receipt = []
    new = {}
    for i, p in enumerate(PAIRS):
        c, l = W.get(i, (0, 0))
        t, h, m = A[i][l]
        R = K & (m if c else single[p])
        pairs = [p, *[WANTS[j] for j in names(c)]]
        for pair in pairs:
            new[pair] = R
        receipt.append([t, pairs, names(R)])
    dropped = [[p, j] for p in rights for j in names(rights[p] & ~new[p])]
    gained = [[p, j] for p in rights for j in names(new[p] & ~rights[p])]
    assert len(dropped) == 2
    return {
        "start": labels,
        "use": sorted(count.items()),
        "choices": choices,
        "receipt": receipt,
        "lost": dropped,
        "new": gained,
    }


def run():
    data = [
        price(a, b)
        for a, b in zip(
            past(58, "calibrations_spares"), past(59, "cohort")["spares"], strict=True
        )
    ]
    extend.cache_clear()
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
