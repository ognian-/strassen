"""One physical exponent arrives after the irrevocable choice of the next setting."""

from itertools import combinations, pairwise

import numpy as np

from ..sixtytwo import movement_fifth as old
from ._write import emit

p = old.p


def erased(Y, late):
    # Withhold the last exposure of W. No change or lie on it is donated.
    # A doomed pair must have spent exactly 11,12 or 13 at depth thirteen.
    H = p.prefix_states(Y, p.Q, 5, p.W[:-1])
    fails = 0
    for j, (a, b) in enumerate(p.RIVALS):
        z = [p.C[d][j] for d in (p.W[-1], late, 11)]
        for t in (11, 12, 13):
            for i in range(6):
                for h in range(6):
                    used = t - i - h
                    if not 0 <= used <= 8:
                        continue
                    good = set()
                    for cost in range(min(8 - used, 13 - t) + 1):
                        for v in combinations(z, 3 - cost):
                            change = sum(u != w for u, w in pairwise(v)) if v else 0
                            if change > 10 - i - h or change + cost > 13 - t:
                                continue
                            if not v or (
                                change < 10 - i - h and change + cost < 13 - t
                            ):
                                good.update(range(1, 13))
                            elif v:
                                good.add(v[0])
                    if not good:
                        continue
                    for l in range(max(0, used - 4), min(used, 4) + 1):
                        A = H[a][i][l]
                        B = H[b][h][used - l]
                        for g, x in enumerate(A, 1):
                            if not x:
                                continue
                            for q in good:
                                fails |= x & B[(q * g) % 13 - 1]
    return fails


def run():
    E, _ = old.illegal()
    short = np.unique(E[:, :13], axis=0)
    allA = erased(short, 2)
    assert allA == (1 << len(short)) - 1
    bad = erased(short, 10)
    q = (bad & -bad).bit_length() - 1 if bad else 0
    Y = p.expand(short[[q]])
    H = old.risky(Y)
    masks = [old.fail(H, d, 11) for d in (2, 10)]
    assert masks[0] and (bool(masks[1]) == bool(bad)) and not masks[0] & masks[1]
    return {
        "size": len(short),
        "overlap": bad.bit_count(),
        "witness": Y[0, :13].tolist(),
        "answers": [[j + 1 for j in range(12) if m >> j & 1] for m in masks],
        "setting": p.DIRS[p.W[-1]],
        "raw": [p.Q[k] for k in (p.W[-1], 2, 10, 11)],
    }


if __name__ == "__main__":
    emit(run)
