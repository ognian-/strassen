"""Change the orientation of a two-slot comparison at address difference eleven."""

from itertools import combinations

import numpy as np

from ..sixtythree.scroll_modes import A, eliminate, evaluation, grid, mod, modes
from ._write import emit
from .scroll_boxes import CAP, classes, previous


def ranked():
    b = np.zeros((6, 6), int)
    b[:5, :5] = [np.roll([16, -8, 4, -2, 1], i) for i in range(5)]
    b[5, 5] = 11
    y, w = grid(0, 1055)
    rank, T = eliminate(np.column_stack((evaluation(w, 9), np.eye(len(y)))), 715)
    assert rank == 715
    e = evaluation(w, 8)
    base = np.array(modes()[22][1])
    q = {}
    for t, (m, v) in enumerate(modes()):
        l = base - v
        if m != 9 or min(l) < 0:
            continue
        r = l @ b
        assert np.all((r - (22 - t) * np.array(A)) % 33 == 0)
        if min(r) < -8:
            continue
        x = np.prod([y[:, i] for i, d in enumerate(l) for _ in range(d)], axis=0) % 331
        q[t] = r, mod(T @ mod(x[:, None] * e))
    out = []
    seen = set()
    for i, j in combinations(q, 2):
        direction = {(i - 22) % 3, (j - 22) % 3} - {0}
        if len(direction) > 1:
            continue
        step = next(iter(direction), 0)
        cap = 32 + np.minimum(0, np.minimum(q[i][0], q[j][0]))
        key = min(tuple(np.roll(cap[:5], k)) for k in range(5)), step
        if key in seen:
            continue
        rank = eliminate(np.vstack([q[i][1], q[j][1]]), 495)[0]
        if rank == 495:
            seen.add(key)
        out.append([i, j, step, cap.tolist(), rank])
    return out


def run():
    pairs = ranked()
    _, solved = classes()
    remain = np.flatnonzero(~solved)
    labels = np.array(np.unravel_index(remain, (33,) * 4, order="F"), dtype=np.int16)
    x = np.vstack(
        (np.zeros(len(remain), dtype=np.int16), labels, (395 - labels.sum(axis=0)) % 33)
    )
    rows = [(None, CAP)] + [(s, v) for i, j, s, v, r in pairs if r == 495]
    flags = np.zeros((len(rows), len(remain)), np.uint8)
    for t in range(33):
        z = (x + t * np.asarray(A)[:, None]) % 33
        total = z.sum(axis=0)
        possible = np.flatnonzero(total >= 131)
        coords = z[:, possible]
        loss = (total[possible] - 131) // 33
        assert max(loss) <= 1
        for h, (s, v) in enumerate(rows):
            use = [(u, k) for k, u in enumerate(v) if u < 32]
            active = np.zeros(len(possible), bool)
            for shift in range(5):
                count = sum(
                    (coords[(k + shift) % 5] > u).astype(np.int8) for u, k in use
                )
                active |= count <= loss
            flags[h, possible[active]] |= 1 << (t % 3)
    hit = flags[0] != 0
    assert int((~hit).sum()) == 7699
    masks = np.zeros((3, len(remain)), np.uint8)
    hist = []
    for f, (s, v) in zip(flags[1:], rows[1:], strict=True):
        masks[s] |= f
        zero, plus, minus = masks
        for j in range(3):
            # j killed. Test j+1 then j+2 with inward direction.
            hit |= (
                (zero >> j)
                & (
                    (zero >> ((j + 1) % 3))
                    | (plus >> ((j + 1) % 3))
                    | (minus >> ((j + 2) % 3))
                )
                & 1
            ) != 0
        hist.append(int((~hit).sum()))
    solved[remain] = hit
    return {"ranks": pairs, "remaining": hist, "extension": previous(solved)}


if __name__ == "__main__":
    emit(run)
