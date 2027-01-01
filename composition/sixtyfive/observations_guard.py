"""Directed ages, parity counts and exact windows for sparse translations."""

from collections import Counter
from math import isqrt, log2, sqrt

from ..sixtyfour.observations_guard import cuts, past
from ._write import emit


def affinity(points, v):
    # Intervals enclosing the unnormalized square-root affinity.
    S = 10**8
    C = []
    R = []
    for j in range(v + 1):
        m = 3**j
        H = Counter(x % m for x in points)
        C.append(
            [
                sum(isqrt(S * S * b * H[(x + d) % m]) for x, b in H.items())
                for d in range(m)
            ]
        )
        if j >= 2:
            q = m // 9
            assert all(sum(x + t * q in H for t in range(9)) < 9 for x in range(q))
            h = 0
            for d, c in enumerate(C[j - 2]):
                if not c:
                    continue
                best = sorted(max(C[j][d + b * q :: 3 * q]) for b in range(3))[-2]
                # Round the numerator up and the denominator down.
                r = ((best + m) * 10000 + c - 1) // c
                assert r < 9900
                h = max(h, r)
            R.append([j, h])
    return R


def run():
    old = past(64, "observations_guard")
    levels = []
    for f in range(6, 13):
        E, d = cuts(f)
        G = sorted(E)
        p = round(f * (1 - log2((1 + sqrt(5)) / 2)))
        q = f - p - 1
        Y, _ = cuts(q + 1)
        stride = 2 << p
        packed = []
        for i in G:
            if not packed or i - packed[-1] >= stride:
                packed.append(i)

        def pair(i, E=E, p=p):
            return sum((x & 1) << j for j, x in enumerate(E[i][:p]))

        count = Counter(pair(i) for i in packed)
        assert len(packed) == old["ages"][f - 6][4]
        windows = []
        for a, b in [(-1, 1), (-8, -7)]:
            W = [i for i in packed if a * d < 160 * i < b * d]
            Z = {}
            for i in W:
                x = i
                for h, v in enumerate(E[i]):
                    x, rem = divmod(x + 2 * v * (3 ** (f - h - 2)), 2)
                    assert rem == 0 and abs(x) < 3 ** (f - h - 2)
                    if h == p - 1:
                        assert x in Y and not (i - (x << p)) % 3**q
                assert not x
                Z.setdefault(pair(i), [i, E[i]])
            windows.append([len(W), Z])
        levels.append([f, p, q, len(packed), sorted(count.items()), windows])
    return {
        "levels": levels,
        "affinity": affinity(Y, 5),
        "directed": old["actual"],
        "fees": old["fees"],
        "boundary": old["types"],
    }


if __name__ == "__main__":
    emit(run)
