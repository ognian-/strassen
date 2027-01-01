"""Price the last Jones role when the 70 dimension settings remain mandatory."""

from collections import Counter

import numpy as np

from composition.sixty.broken_return import (
    FIXED,
    ROLES,
    base,
    labels,
    losses,
    null,
    roles,
)

from ._write import emit

STOCK = labels(
    "7524 6714 0236 5146 2504 7412 4201 6015 4067 6107 4137 3614 0745 5614 0746 2634 0723 1704 2167 0713 6417"
)
MENU = labels("4706 2307 0634 2013 7126 7603")


def values(rows):
    K = null(base()[0], 7)
    a = roles(rows) @ K.T % 7
    lam = null(a.T, 7)
    assert lam.shape == (1, 21) and lam.all()
    m = np.column_stack([a[:20].T, np.eye(20, dtype=np.int64)])
    inv = -null(m, 7)[:, :20].T % 7
    assert np.array_equal(a[:20].T @ inv % 7, np.eye(20, dtype=int))
    h = roles(ROLES) @ K.T % 7
    v = np.column_stack([h @ inv.T, np.zeros(len(h), dtype=np.int64)])
    assert np.array_equal(v @ a % 7, h)
    return v * np.array([pow(int(t), -1, 7) for t in lam[0]]) % 7


def masks(v):
    hist = (v[:, None, :] == np.arange(7)[None, :, None]).sum(axis=2)
    return np.sum(
        (np.take_along_axis(hist, v, axis=1) == 1) * (1 << np.arange(v.shape[1])),
        axis=1,
    )


def feasible(bits, budget):
    masks = sorted(set(map(int, bits)), key=int.bit_count, reverse=True)
    sizes = [t.bit_count() for t in masks]

    def visit(holes, i, k):
        if not holes:
            return True
        if not k:
            return False
        for j in range(i, len(masks)):
            if sum(sizes[j : j + k]) < holes.bit_count():
                break
            if (masks[j] & holes) and visit(holes & ~masks[j], j + 1, k - 1):
                return True
        return False

    return visit((1 << 21) - 1, 0, budget)


def one_move():
    v = values(FIXED)
    by_max = Counter()
    for k, bits in enumerate(masks(v)):
        if ROLES[k] in FIXED:
            continue
        for i in range(21):
            if not (bits >> i) & 1:
                continue
            h = v - v[:, i : i + 1]
            den = h[k].copy()
            den[i] = 1
            q = h * np.array([pow(int(z), -1, 7) for z in den]) % 7
            if not by_max:
                changed = FIXED.copy()
                changed[i] = ROLES[k]
                assert np.array_equal(masks(q), masks(values(changed)))
            bank = masks(q)
            by_max[max(int(x).bit_count() for x in bank)] += 1
            assert not feasible(bank, 6)
    assert sum(by_max.values()) == 753
    return dict(by_max)


def run():
    assert sum(u != v for u, v in zip(STOCK, FIXED, strict=True)) == 6
    m = masks(values(STOCK))
    assert not feasible(m, 5) and feasible(m, 6)
    checks = losses(STOCK, one=True)
    seen = set()
    bank = []
    for z in MENU:
        panel = losses(STOCK + [z])
        observed = sorted(set(range(91)) - {i for pair in panel["bad"] for i in pair})
        assert all(m[ROLES.index(z)] >> (j - 70) & 1 for j in observed if j >= 70)
        seen.update(observed)
        bank.append({"role": z, "positions": observed, "certificate": panel})
    assert len(seen) == 91
    return {
        "changes": one_move(),
        "stock": STOCK,
        "one": checks,
        "bank": bank,
        "histogram": dict(Counter(int(x).bit_count() for x in m)),
    }


if __name__ == "__main__":
    emit(run)
