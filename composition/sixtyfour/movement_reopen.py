"""Reopen the paid bit before consuming a free switch on knot descendants."""

from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyseven.movement import read
from . import movement_gate as gate
from . import movement_rounds as fast
from ._write import emit

old = fast.old
p = old.p


def check(exe, Y, word):
    initial = p.expand(p.expand(Y))
    scores, m = fast.analyze(exe, initial, word)
    live = np.flatnonzero(scores >= m)
    bad = initial[live]
    logs = [len(Y), len(bad)]
    if not len(bad):
        return [], logs
    # Guard the entire max-reserve slice before issuing a test.
    forbidden = gate.incoming(bad, word)
    for t in (0, 3, 7, 5, 8, 1, 6, 13, 9, 10, 2, 4, 11, 12):
        ids = [
            int(j) for j in np.flatnonzero(bad[:, 0]) if not forbidden[t] >> int(j) & 1
        ]
        if not ids:
            continue
        X = p.expand(bad[ids])
        v, n = fast.analyze(exe, X, word + (t,))
        done = np.array(ids)[(v.reshape(-1, 12) < n).all(1)]
        if len(done):
            logs.append([t, len(done)])
            bad[done, 0] = 0
    return sorted({int(k // 144) for k in live[bad[:, 0] != 0]}), logs


def run():
    prefix = read("movement_rounds", 64)["prefix"]
    stale = read("movement_gate", 64)["left"]
    numbers = sorted({int(prefix[i], 16) % 2**56 for i in stale})
    H = old.unpack(np.array(numbers, dtype=np.uint64), 14)
    prices = old.old.risky(H)
    assert old.old.fail(prices, 2, 11) == 0
    candidates = [
        (a, b)
        for a, b in product(range(14), repeat=2)
        if all(x != y for x, y in zip(p.C[a], p.C[b], strict=True))
        and (a, b) != (2, 11)
    ]
    masks = {(a, b): old.old.fail(prices, a, b) for a, b in candidates}
    n = len(numbers)
    pilot = sorted((x.bit_count(), a, b) for (a, b), x in masks.items())
    print(n, masks[10, 11].bit_count(), pilot[:5], flush=True)
    lost = list(range(n))
    offers = []
    with TemporaryDirectory() as d:
        path = Path(d) / "round"
        check_output(
            ["g++", "-march=native", "-O2", "-std=c++17", "-x", "c++", "-", "-o", path],
            input=old.PACKER + old.FAST,
            text=True,
        )
        for t in range(10):
            if not lost:
                break
            if t == 0:
                a, b = 10, 11
            else:
                active = sum(1 << j for j in lost)
                z, a, b = min(
                    ((v & active).bit_count(), a, b) for (a, b), v in masks.items()
                )
                if z == len(lost):
                    break
            switches = masks.pop((a, b))
            ready = [j for j in lost if not (switches >> j) & 1]
            if not ready:
                continue
            failed, data = check(path, H[ready], p.W + (a, b))
            hits = set(ready) - {ready[j] for j in failed}
            lost = [j for j in lost if j not in hits]
            offers.append(
                [[a, b], data, len(lost), sorted(hex(numbers[j]) for j in hits)]
            )
            print(a, b, data, len(lost), flush=True)
    return {
        "bases": n,
        "pilot": pilot[:8],
        "offers": offers,
        "lost": [hex(numbers[j]) for j in lost],
    }


if __name__ == "__main__":
    emit(run)
