"""Worst-case repair of one bad singleton and one bad four-set reading."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations

from ._multiaxis import S, obstruction, reps
from ._section import E, P, groups


def check(r):
    exceptional = []
    counts = Counter()
    for i, j, t, d in reps(r):
        status = obstruction(i, j, t, d)
        counts[status] += 1
        if status != "residual":
            continue
        L, R = P[i], P[j]
        erasures = tuple(63 - S[y] for y in t)
        if r == 1:
            assert L == R == (7,) and 6 in erasures
        else:
            assert set(erasures) == {5, 6}
            for p in (L, R):
                assert p == (7,) or (
                    len(p) <= 2
                    and any(c in (5, 6) for c in p)
                    and all(c in (5, 6) or not c & 7 for c in p)
                )
            assert any(c in (5, 7) for c in L) and any(c in (6, 7) for c in R)
        exceptional.append([L, R, erasures, d])
    assert len(exceptional) == 4
    return {"changes": r, "cases": sorted(counts.items()), "exceptions": exceptional}


def obstruction_family():
    # L=1 and lambda=7/8 throughout. One edge ik, C_ik=-1/2.
    # Every singleton baseline reads 2, four-sets missing k read 17 instead of 16.
    reports = []
    for k in range(6):

        def read(i, v, k=k):
            return 2 ** v.bit_count() * (
                F(17, 16) if v >> i & 1 and not v >> k & 1 else 1
            )

        singles = [1 << i for i in range(6)]
        rows = []
        for i in range(6):
            if k == i:
                continue
            bad = [v for v in S if read(i, v) != (16 if v >> k & 1 else 17)]
            assert bad == [63 ^ (1 << k) ^ (1 << i)]
            assert [v for v in singles if read(i, v) != 2] == [1 << i]
            rows.append([i, bad[0], [str(read(i, v)) for v in E]])
        assert all(len(set(col)) <= 2 for col in zip(*(x[2] for x in rows)))
        reports.append(rows)
    return reports


def adequate(A):
    for x in E:
        outside = 0
        for y in A:
            if (y & x).bit_count() == 1:
                outside |= y & ~x
        if outside.bit_count() < 2:
            return False
    return True


def repairs():
    fixed = [sum(adequate(s) for s in combinations(E, k)) for k in range(7)]
    assert fixed[:6] == [0, 0, 0, 0, 0, 72]
    five = next(s for s in combinations(E, 5) if adequate(s))
    assert len({tuple(sorted(g[x] for x in five)) for g in groups}) == 72
    # All possible locations of discrepancies are incident pairs in K_6.
    # The two locations for an ambiguity share k and have leaves i,j.
    # Check every compatible assignment to four marked candidates.
    counts = Counter()
    for n in (3, 4, 5, 6):
        stack = [(v,) for v in E]
        while stack:
            t = stack.pop()
            if len(t) == n:
                common = 63
                for a in t:
                    common &= a
                if n >= 4:
                    assert common and n <= 5
                    assert tuple(sorted(a ^ common for a in t)) == tuple(
                        1 << i for i in range(n)
                    )
                counts[n, bool(common)] += 1
                continue
            j = len(t)
            for x in E:
                if all(
                    (t[i] ^ x) == ((1 << i) | (1 << j)) and (t[i] & x).bit_count() == 1
                    for i in range(j)
                ):
                    stack.append(t + (x,))
    return {"fixed": fixed, "example": five, "assignments": sorted(counts.items())}


def run(times, inputs):
    return {
        "one": check(1),
        "two": check(2),
        "five": obstruction_family(),
        "repair": repairs(),
    }
