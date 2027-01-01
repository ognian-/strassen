"""Independent reserve guard for every single-step choice on the late knot challenge."""

from collections import Counter

import numpy as np

from ..fiftyseven.movement import read
from ..sixtythree import movement_twentyone as old
from ._write import emit

p = old.p


def incoming(Y, word):
    T = old.profile(Y, word)
    d = 21 - len(word)
    assert d <= 5

    def pre(i):
        hit = 0
        for j in range(6):
            for e in range(d):
                hit |= T[j, d - 1 - e, e, p.C[i][j]]
        return hit

    return [int(pre(i)) for i in range(14)]


def certify(Y, word, menu):
    T = old.profile(Y, word)
    mask = (1 << len(Y)) - 1
    chosen = np.full(len(Y), -1, dtype=np.int32)
    for k, t in enumerate(menu):
        block = p.residual(T, t)
        take = mask & ~block
        if take:
            select = np.unpackbits(
                np.frombuffer(
                    take.to_bytes((len(Y) + 7) // 8, "little"), dtype=np.uint8
                ),
                bitorder="little",
                count=len(Y),
            )
            chosen[select.astype(bool)] = k
        mask &= block
        if not mask:
            break
    return chosen


def run():
    prefix = read("movement_rounds", 64)["prefix"]
    Y = old.unpack(np.array([int(h, 16) for h in prefix], dtype=np.uint64))
    assert len(Y) == 2910 and Y.shape[1] == 16
    H = incoming(Y, old.A)
    print("danger", [v.bit_count() for v in H], flush=True)
    menu = old.menus(4)[0]
    allids = list(range(len(Y)))
    selected = [-1] * len(Y)
    history = []
    for i in [0, 9, 3, 5, 7, 10, 1, 2, 4, 6, 8, 11, 12, 13]:
        good = [j for j in allids if not H[i] >> j & 1]
        if not good:
            continue
        X = p.expand(Y[good])
        plans = certify(X, old.A + (i,), menu).reshape((len(good), 12))
        hits = Counter()
        for j, row in zip(good, plans, strict=True):
            if (row >= 0).all():
                selected[j] = i
                hits.update(map(int, row))
        history.append(
            [
                i,
                len(allids),
                len(good),
                int((plans >= 0).all(1).sum()),
                sorted(hits.items()),
            ]
        )
        allids = [j for j in allids if selected[j] < 0]
        print(i, history[-1][:4], len(allids), flush=True)
        if not allids:
            break
    return {
        "menu": len(menu),
        "steps": history,
        "choices": selected,
        "left": allids,
        "forbidden": [v.bit_count() for v in H],
    }


if __name__ == "__main__":
    emit(run)
