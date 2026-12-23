"""Right derivative under a unit reallocation at fixed spend."""

from fractions import Fraction as Q

from ..forty.clocks import instances
from ..fortytwo.common import get as control


def run(times, inputs):
    from .common import past

    tests = iter(past(48, "clocks"))
    out = []
    for job, ref in zip(instances(), control("clocks"), strict=True):
        if not sum(map(Q, ref[-1][0][:2])):
            continue
        i, j, k, (forms, _) = job
        a, b, c, t, flag, (_, w) = next(tests)
        assert [a, b, c] == [i, j, k]
        T = Q(t)

        def local(speed, turn, *, forms=forms, flag=flag, T=T):
            rows = []
            for h, (x, y, z) in enumerate(forms):
                if not flag:
                    y, z = z, y
                base = x * T.denominator + z * T.numerator
                delta = speed * z + turn * (y - z)
                s = 1 if (base, delta) >= (0, 0) else -1
                rows.append((s * base, s * delta, h))
            rows.sort()
            return rows[-5], rows[-1]

        def score(speed, turn):
            A, B = local(speed, turn)
            C, D = local(speed, 0)
            return [
                A[1] * D[0] + A[0] * D[1] - B[1] * C[0] - B[0] * C[1],
                [u[2] for u in (A, B, C, D)],
            ]

        assert score(1, 0)[0] == 0
        # Compare with the approach from the certified witness.
        u, v, d = w[2:5]
        assert (
            score((u + v) * T.denominator - d * T.numerator, u * T.denominator)[0] < 0
        )
        from itertools import combinations, pairwise

        active = {}
        for x, y, z in forms:
            if not flag:
                y, z = z, y
            c = x * T.denominator + z * T.numerator
            if abs(c) not in [w[0] for w in local(1, 0)]:
                continue
            for sign in [1, -1] if c == 0 else [1 if c > 0 else -1]:
                active.setdefault(abs(c), []).append((sign * z, sign * (y - z)))
        cuts = {Q(0)}
        for L in active.values():
            for (p, r), (l, h) in combinations(L, 2):
                if r != h and (q := Q(l - p, r - h)) > 0:
                    cuts.add(q)

        def value(t):
            return score(1, t)[0]

        for x, y in pairwise(sorted(cuts) + [max(cuts) + 1]):
            u, v = value(x), value(y)
            if u != v:
                root = x - u * (y - x) / (v - u)
                if root > x and (root < y or y > max(cuts)):
                    cuts.add(root)
        cells = []
        for x, y in pairwise(sorted(cuts) + [None]):
            if value((x + y) / 2 if y is not None else x + 1) < 0:
                cells.append(
                    [str(x), str(y), value(x) < 0, y is not None and value(y) < 0]
                )
        out.append([i, j, k, len(cuts), value(1) < 0, cells])
    return out
