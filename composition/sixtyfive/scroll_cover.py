"""Check the transfer against every degree-395 label at difference eleven."""

import json
from pathlib import Path

import numpy as np

from ..sixtyfour.scroll_boxes import CAP, classes
from ..sixtythree.scroll_modes import A
from ._write import emit

HERE = Path(__file__).parents[2] / "artifacts"


def rot(b, i):
    v = np.roll(b[:, :5], i, axis=1)
    return (v[:, 1:5] - 7 * v[:, :1] * np.array(A[1:5])) % 33


def close(masks):
    z, plus, minus = masks
    return (z.sum(1) >= 2) | (
        z & (np.roll(plus, -1, axis=1) | np.roll(minus, 1, axis=1))
    ).any(1)


def retain(b, x, cap, degree):
    # x is [block, phase, component]. Search the five rotations.
    good = np.zeros(x.shape[:2], bool)
    for i in range(5):
        c = np.r_[np.roll(cap[:5], i), cap[5]].astype(np.int16)
        possible = b.copy()
        for j, q in enumerate(c):
            if q < 32:
                possible += 33 * ((q - x[:, :, j]) // 33)
        good |= possible >= degree
    return good.reshape(len(x), 11, 3).any(1)


def size(b):
    labels = {tuple(j) for i in range(5) for j in rot(b, i)}
    out = []
    while labels:
        out.append([395 - len(out), len(labels), list(map(int, min(labels)))])
        labels = {
            u
            for u in labels
            if all(
                tuple((s + t) % 33 for s, t in zip(u, v)) in labels
                for v in [*np.eye(4, dtype=int), -7 * np.array(A[1:5])]
            )
        }
    out.append([395 - len(out), 0, []])
    return out


def run():
    old = json.loads((HERE / "campaign64/scroll_triangle.json").read_text())
    new = json.loads((HERE / "campaign65/scroll_rows.json").read_text())
    _, solved = classes()
    tags = np.array(np.unravel_index(np.flatnonzero(~solved), (33,) * 4, order="F")).T
    b = np.column_stack((tags[:, 0] * 0, tags, (395 - tags.sum(1)) % 33))
    v = np.array([33**i for i in range(4)])
    b = b[np.all([tags @ v <= rot(b, i) @ v for i in range(1, 5)], axis=0)]
    x = ((b[:, None, :] + np.arange(33)[:, None] * np.array(A)) % 33).astype(np.int16)
    sums = x.sum(2, dtype=np.int16)
    masks = np.zeros((3, len(b), 3), bool)
    blocked = retain(sums, x, CAP, 131).any(1)
    for _, _, step, cap, r in old["ranks"]:
        if r == 495:
            masks[step] |= retain(sums, x, cap, 131)
    left = ~(blocked | close(masks))
    b, x, sums, masks = b[left], x[left], sums[left], masks[:, left]
    previous = size(b)
    assert [r[:2] for r in previous] == [r[:2] for r in old["extension"]]
    rates = [int((masks[0].sum(1) == i).sum()) for i in (0, 1)]
    B = np.zeros((6, 6), int)
    B[:5, :5] = [np.roll([16, -8, 4, -2, 1], i) for i in range(5)]
    B[5, 5] = 11
    rows = []
    for family, _, checks in new:
        for trip, defect in checks:
            if defect:
                continue
            rhs = np.array(family)[trip] @ B
            r = rhs[0] - rhs
            phases = (7 * r[:, 0]) % 33
            assert np.all((r - phases[:, None] * np.array(A)) % 33 == 0)
            step = int(max(phases % 3))
            assert set(phases % 3) <= {0, step}
            cap = 32 - r.max(0)
            masks[step] |= retain(sums, x, cap, 98)
            rows.append(
                [
                    sum(family[0]),
                    trip,
                    phases.tolist(),
                    cap.tolist(),
                    size(b[~close(masks)]),
                ]
            )
            if close(masks).all():
                break
        if close(masks).all():
            break
    reuse = []
    if not close(masks).all():
        # Preserve the second-stage constraints from degree 391 at every consistent offset.
        def cov(u):
            return 2 * u + u[..., [4, 0, 1, 2, 3, 5]]

        P = (cov(x) // 33).reshape(len(x), 11, 3, 6).max(1)
        for tag, _, _, (k, L, ix) in json.loads(
            (HERE / "campaign65/scroll_phases.json").read_text()
        ):
            b0 = np.array([0, *tag, (391 - sum(tag)) % 33])
            anchor = (b0 + np.array(A) * np.array([j for j, z in ix])[:, None]) % 33
            for i in range(5):
                axis = np.r_[np.roll(np.arange(5), i), 5]
                cap = 32 - anchor.max(0)[axis]
                c = cap - (cap - x + b0[axis]) % 33
                u, v = np.where(c.sum(2) >= 4)
                t = (v + 2) % 3
                r = c[u, v]
                forced = np.maximum(P[u, (t + 1) % 3], P[u, (t + 2) % 3])
                need = np.array(L)[axis] + (cov(b0[axis]) % 33 + cov(r)) // 33
                ok = (need <= forced).all(1)
                for off in np.eye(6, dtype=int):
                    ok |= (r.sum(1) >= 37) & (need - cov(off) <= forced).all(1)
                masks[1, u[ok], (t[ok] + 1) % 3] = True
            reuse.append([tag, size(b[~close(masks)])])
    return {"prior": previous, "initial": rates, "new": rows, "reuse": reuse}


if __name__ == "__main__":
    emit(run)
