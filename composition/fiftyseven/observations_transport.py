"""Positionwise transfer bounds and the two linear-quota controls."""

from ..fiftyfive.changebill import D, L, rates
from ..fortyseven.common import past


def controls():
    W = [rates(d) for d in (False, True)]
    assert all(w[2] >= w[4] and w[5] >= w[4] for w in W)
    assert D[2, 5] == L[1, 2, 5] == 12
    assert min(v for v in D.flat if v) > 0
    assert all(
        D[i, j] <= D[i, k] + D[k, j]
        for i in range(15)
        for j in range(15)
        for k in range(15)
    )
    for k, target in ((0, 4), (1, 5), (1, 2)):
        for y in range(15):
            for z in range(15):
                assert (
                    L[k, y, target] * D[y, z] + L[k, z, target] * D[y, target]
                    >= L[k, y, target] * D[y, target]
                )
    out = []
    # Units of one half, potential differences in those units as well.
    for lock, other, gap in [(5, 2, 1), (2, 5, 5)]:
        for start in (4, other):

            def potential(y, gap=gap):
                return gap if y == 4 else 0

            bounds = []
            for j in (0, 1):
                bounds.append(
                    int(
                        min(
                            int(D[start, y])
                            + max(
                                2 * int(L[k, y, q])
                                + j * (potential(q) - potential(start))
                                for k, q in ((0, 4), (1, other))
                            )
                            for y in range(15)
                            if y != lock
                        )
                    )
                )
            q = other if start == 4 else 4
            direct = min(int(D[start, q]), 2 * int(L[int(start == 4), start, q]))
            assert bounds[0] >= 10 and bounds[1] >= 17 and direct >= 9
            out.append([lock, start, bounds, direct])
    legacy = past(56, "rarebit")
    rows = []
    for r in legacy:
        if r["rule"] != "locked":
            continue
        s = next(
            z
            for z in legacy
            if z["rule"] == "survive"
            and z["prices"] == r["prices"]
            and z["weight"] == r["weight"]
        )
        for a, b in zip(r["curves"], s["curves"], strict=True):
            for x, y in zip(a, b, strict=True):
                assert x + [x[-1]] * len(y) == y + [y[-1]] * len(x)
        rows.append([r["prices"], r["weight"], r["curves"][2][2]])
    return {"potential": out, "curves": rows}
