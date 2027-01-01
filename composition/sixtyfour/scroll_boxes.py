"""Choose a Laurent reference vector, allowing a different correction at every mode."""

import numpy as np

from ..sixtythree.scroll import compositions
from ..sixtythree.scroll_modes import A
from ._write import emit

CAP = (30, 24, 26, 24, 28, 32)


def previous(forbidden):
    """Propagate the legal continuations in the four normalized slots."""
    f = forbidden.reshape((33,) * 4, order="F")
    seq = []
    axes = tuple(range(4))
    while missing := int((~f).sum()):
        n = int(np.argmin(f))
        sample = list(map(int, np.unravel_index(n, f.shape)))
        seq.append([395 - len(seq), missing, sample])
        # Adding x_0 renormalizes by -7a. x_5 leaves the tag unchanged.
        g = f | np.roll(f, tuple(7 * u for u in A[1:5]), axes)
        for j in axes:
            g |= np.roll(f, -1, j)
        assert np.any(f != g)
        f = g
    seq.append([395 - len(seq), 0, []])
    return seq


def classes():
    # A mode is easiest to test at its largest componentwise anchor below each cap.
    # Normalize by slot zero and retain the three possible congruence classes of t.
    a, b, c, d = np.ogrid[0:33, 0:33, 0:33, 0:33]
    starts = [0, a, b, c, d, (395 - a - b - c - d) % 33]
    # The pairs of caps with nontrivial restrictions are adjacent at 26,26,
    # and at distance two at 28,26, respectively.
    i = np.arange(1024)
    table = []
    for lo, hi in ((i & 31, i & 31), (i & 31, i >> 5)):
        k = 1 if len(table) == 0 else 2
        table.append(
            np.minimum.reduce(
                [((lo >> j) & 1) + ((hi >> ((j - k) % 5)) & 1) for j in range(5)]
            ).astype(np.int16)
        )
    masks = [np.zeros((33,) * 4, np.uint8) for _ in range(2)]
    for t in range(33):
        x = [np.asarray((f + t * s) % 33) for f, s in zip(starts, A, strict=True)]
        total = sum(x).astype(np.int16)
        tag = sum(
            ((x[j] > 26) + 2**5 * (x[j] > 28)).astype(np.int16) << j for j in range(5)
        )
        for m, g in zip(masks, table, strict=True):
            m |= ((total >= 131 + 33 * g[tag]) << (t % 3)).astype(np.uint8)
    ua, ub = masks
    solved = (ua & (ua - 1)) != 0
    direct = int(solved.sum())
    for j in range(3):
        solved |= ((ua >> j) & (ub >> ((j + 1) % 3)) & 1) != 0
    return [direct, int(solved.sum())], solved.reshape(-1, order="F")


def coverage():
    u = np.array(CAP, dtype=np.int16) - compositions(33)
    assert np.all(u.sum(1) == 131)
    keep = np.zeros(33**4, dtype=np.uint8)
    hist = []
    for j in range(5):
        h = np.roll(u[:, :5], j, axis=1)
        shift = 7 * h[:, 0] % 33
        tags = (h[:, 1:5] - shift[:, None] * np.array(A[1:5], np.int16)) % 33
        keep[tags @ np.array([33**i for i in range(4)], np.int32)] = 1
        hist.append(int(keep.sum()))
    hist3, solved = classes()
    hist3.append(int(((keep != 0) | solved).sum()))
    miss = np.flatnonzero(keep == 0)
    example = []
    for k in miss[:4]:
        b = [0] + [int(k // 33**i % 33) for i in range(4)]
        b.append((395 - sum(b)) % 33)
        example.append(b)
    return {
        "order_three": hist3,
        "extension": previous(keep != 0),
        "extension_three": previous((keep != 0) | solved),
        "cap": CAP,
        "starts": len(u),
        "coverage": hist,
        "remaining": len(miss),
        "examples": example,
    }


if __name__ == "__main__":
    emit(coverage)
