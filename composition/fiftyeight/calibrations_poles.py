"""All shortest clean policies with lost-digit recovery and shared programs."""

from collections import Counter
from functools import cache
from types import FunctionType

import numpy as np

from ..fiftyfive.polechoice import BITS, I, J, code, tables
from ..fiftyfour import _principal as original
from ..fiftyseven.calibrations_poles import labels, record
from ..fortyseven.common import past


def registers():
    X = original.lists(6)
    # Cache identical logarithm enclosures without touching global state.
    moment = FunctionType(
        original.moment.__code__, dict(vars(original), bounds=cache(original.bounds))
    )
    lab = FunctionType(
        labels.__code__,
        dict(labels.__globals__, moment=moment),
        "labels",
        labels.__defaults__,
    )
    R = np.array([lab(X, j, k)[0] for j, k in original.SENSORS], np.int64)
    return R, tables(R, 5)


def census(T, X, Y, old):
    # At mixed states retain *all* continuations at this remaining
    # height. Only early stops on pure subtrees are mandatory.
    # For an unused register, separation on the first and last
    # surviving rows of the two decisions is necessary. A repeated
    # register may change digit, so restore all names in the path.
    width = ((X | Y).bit_length() + 7) // 8
    rows = np.array(
        [
            np.unpackbits(
                np.frombuffer(t[0].to_bytes(width, "little"), dtype=np.uint8),
                bitorder="little",
            )
            for t in T
        ]
    )
    masks = [
        int.from_bytes(w, "little")
        for w in np.packbits(rows.T, axis=1, bitorder="little")
    ]

    def splits(x, y, path):
        a, b = masks[x.bit_length() - 1], masks[y.bit_length() - 1]
        cand = a ^ b
        cand &= b ^ masks[(x & -x).bit_length() - 1]
        cand &= a ^ masks[(y & -y).bit_length() - 1]
        for j in path:
            cand |= 1 << j
        while cand:
            j = (cand & -cand).bit_length() - 1
            cand &= cand - 1
            z = T[j][path.count(j)]
            a = x & z
            if a and a != x:
                continue
            b = y & z
            if (not a and b == y) or (a == x and not b):
                yield f"1{j:06b}" + ("0001" if b else "0100")

    def options(x, y, path):
        for j, F in enumerate(T):
            z = F[path.count(j)]
            a, b = x & z, y & z
            q = tuple(sorted((*path, j)))
            yield j, (x ^ a, y ^ b, q), (a, b, q)

    def shorter(x, y, path, d):
        if not x or not y:
            return "01" if y else "00"
        if d == 0:
            return None
        if d == 1:
            return next(splits(x, y, path), None)
        return least(x, y, path, d)

    @cache
    def least(x, y, path, d):
        best = next(splits(x, y, path), None)
        if best:
            return best
        for j, L, R in options(x, y, path):
            r = shorter(*R, d - 1)
            if r:
                l = shorter(*L, d - 1)
                if l:
                    s = f"1{j:06b}" + l + r
                    if best is None or (len(s), s) < (len(best), best):
                        best = s
        return best

    assert not shorter(X, Y, (), 3)

    def summary(x, y, path, d):
        if not x or not y:
            return [((0, 0, 0, 0, 0, frozenset()), 1, "01" if y else "00")]
        if d == 1:
            tails = tuple(splits(x, y, path))
            if not tails:
                return ()
            return [
                (
                    (1, x.bit_count() + y.bit_count(), 0, 0, 0, frozenset()),
                    len(tails),
                    tails[0],
                )
            ]
        return inner(x, y, path, d)

    @cache
    def inner(x, y, path, d):
        stats = Counter()
        sample = {}
        n = x.bit_count() + y.bit_count()
        for j, L, R in options(x, y, path):
            v = summary(*R, d - 1)
            if not v:
                continue
            u = summary(*L, d - 1)
            if not u:
                continue
            t = shorter(x, y, L[2], d - 1)
            w = frozenset([t]) if t else frozenset()
            for (p, a, b, c, h, f), m, l in u:
                for (P, A, B, C, H, F), M, r in v:
                    k = (
                        p + P + 1,
                        a + A + n,
                        b + B + n * bool(t),
                        c + C + bool(t),
                        h + H + len(t or ""),
                        f | F | w,
                    )
                    s = f"1{j:06b}" + l + r
                    stats[k] += m * M
                    sample[k] = min(sample.get(k, s), s)
        return tuple((k, c, sample[k]) for k, c in stats.items())

    stats = Counter()
    sample = {}
    for (p, a, b, c, h, f), t, s in summary(X, Y, (), 4):
        assert len(s) == 9 * p + 2
        k = (
            len(s),
            a,
            b,
            c,
            h,
            sum(map(len, f)),
            p * len(f).bit_length() + p.bit_length(),
        )
        stats[k] += t
        sample[k] = min(sample.get(k, s), s)
    inner.cache_clear()
    least.cache_clear()
    report, clear = record(T, X, Y)
    for k, s in [(k, s) for k, s in sample.items()] + [(None, q[3]) for q in old]:
        checks = report(s)
        suffix = [q[-1][1] for q in checks if q[-1]]
        P = len(checks)
        assert len(s) == 2 + 9 * P
        allvisits = sum(q[2] for q in checks)
        successes = sum(q[2] for q in checks if q[-1])
        direct = sum(map(len, suffix))
        book = sum(map(len, set(suffix)))
        pointers = P * len(set(suffix)).bit_length() + P.bit_length()
        control = (len(s), allvisits, successes, len(suffix), direct, book, pointers)
        assert control in stats and (k is None or k == control)
    clear()
    plans = [[k, c, sample[k]] for k, c in sorted(stats.items())]
    return {"total": sum(stats.values()), "old": len(old), "plans": plans}


def run(times, inputs):
    R, T = registers()
    u, v, z = (R[i] >> (BITS - 2) for i in [J, I, 0])
    old = past(57, "calibrations_poles")
    return {
        key: census(T, code(~M), code(M), old[key])
        for key, M in [("A", u > v), ("C", z > u)]
    }
