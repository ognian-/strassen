"""Offset-only reverse tests for synchronized shortcuts with three lags."""

from collections import Counter
from fractions import Fraction
from itertools import combinations

from ..campaign51_pilot import path
from ..fiftyone.histories import preimage
from .common import old


def reverse(i, j):
    # sparse (odd count fixed), indexed by the affine offset modulo 3^j
    if not 0 <= j <= i:
        return
    for pos in combinations(range(i), j):
        z = 0
        for k in pos:
            z = 3 * z + (1 << k)
        yield z, pos


def offset(bits):
    z = 0
    for i, b in enumerate(bits):
        if b:
            z = 3 * z + (1 << i)
    return z


def difference(i, J, lag, e, z, table):
    j = J - lag
    if not 0 <= j <= i:
        return
    c = 3**lag
    m = 3**j
    x = z - (e << i)
    if x % c:
        return
    T = table(i, j)
    p = T.get((x // c) % m)
    if p is None:
        return
    v = p[0] - (x // c)
    assert v % m == 0
    return v // m, p[1]


def crossings(trace):
    q = Fraction(1)
    peak = q
    for x, _ in reversed(trace[:-1]):
        q = (2 * q + x % 2) / 3 ** (x % 2)
        peak = max(q, peak)
    if peak > 70:
        return peak, []
    hits = []
    z = 0
    n = len(trace) - 1
    for i, (x, J) in enumerate(trace[:-1]):
        for lag in (1, 2, 3):
            if J < lag:
                continue
            c = 3**lag
            for e in range(1, c // 3 + 1 - x % 2):
                y, r = divmod(x - e, c)
                if r or y <= 0 or not y % 2:
                    continue
                for h, (w, k) in enumerate(path(y, n - i)):
                    if trace[i + h] == (w, J - lag + k):
                        hits.append((i, J, lag, e, y, z, h))
                        break
        if x % 2:
            z = 3 * z + (1 << i)
    return peak, hits


def run(times, inputs):
    from functools import cache

    @cache
    def table(i, j):
        T = {}
        m = 3**j
        for z, P in reverse(i, j):
            T[z % m] = max(T.get(z % m, (-1, ())), (z, P))
        return T

    pairs = {}
    witness = None
    log = Counter()
    sharp = Counter()
    first3 = None
    original = Counter()
    for n in range(1, 15):
        seen = {}
        for x in range(1, 4097):
            trace = list(path(x, n))
            found = seen.setdefault(trace[-1], x) < x
            peak, hits = crossings(trace)
            prior = n <= 9 and x <= 1024
            if prior and peak > 14:
                original["outside"] += 1
            if peak >= 54:
                log["outside"] += 1
            if peak > 70:
                sharp["outside"] += 1
                continue
            yes = set()
            for i, J, lag, e, y, z, h in hits:
                p = difference(i, J, lag, e, z, table)
                V = preimage(y, i, J - lag)[0]
                assert (V is None) == (p is None)
                if p is not None:
                    assert V == x - p[0] > 0
                    Y = list(path(V, n))
                    assert Y[i] == (y, J - lag) and Y[-1] == trace[-1]
                    assert tuple(k for k in range(i) if Y[k][0] % 2) == p[1]
                works = p is not None and p[0] > 0
                if works:
                    yes.add(lag)
                sharp["hit" + str(lag)] += 1
                if peak >= 54:
                    continue
                key = i, J, lag, e, h
                entry = [x, y, z, V, tuple(q % 2 for q, _ in trace[i : i + h])]
                K = (*key, entry[-1])
                pairs.setdefault((K, works), entry)
                if (K, not works) in pairs:
                    candidate = [key, entry[-1], pairs[K, False], pairs[K, True]]
                    if witness is None or candidate < witness:
                        witness = candidate
                log["hit" + str(lag)] += 1
            assert bool(yes.intersection({1, 2})) == found
            sharp["true" if yes else "local" if hits else "negative"] += 1
            if peak >= 54:
                continue
            if prior and peak <= 14:
                original["true" if yes else "local" if hits else "negative"] += 1
            log["true" if yes else "local" if hits else "negative"] += 1
            if yes == {3}:
                log["only3"] += 1
                if first3 is None:
                    first3 = [x, n, str(peak), hits]
    assert all(v == old("histories")["controls"][k] for k, v in original.items())
    profiles = []
    for i in range(19):
        profiles.append([i, 2**i, [len(table(i, j)) for j in range(i + 1)]])

    # For q<54 the prefix must permit three prior odd departures.
    # Until those have been removed only the last three trits matter.
    def back(x, m, q, h):
        if q >= 54:
            return []
        if m == 0:
            return [h]
        keep = back(2 * x, m, 2 * q, h + "0")
        if x % 3 == 2:
            keep += back((2 * x - 1) // 3, m - 1, (2 * q + 1) / 3, h + "1")
        return keep

    necessary = [[e, back(27 + e, 3, Fraction(27 - e), "")] for e in range(1, 10)]
    assert [z for z in necessary if z[1]] == [[2, ["10101"]]]
    assert not log["hit3"]
    # Beyond the guard a genuine lag-three crossing.
    x, v = 72513, 72448
    X, Y = [list(path(w, 19)) for w in (x, v)]
    assert X[8] == (7648, 3) and Y[8] == (283, 0) and X[-1] == Y[-1]
    assert all(
        3 ** max(0, j - k) * b >= a * 3 ** max(0, k - j)
        for (a, j), (b, k) in zip(X[9:], Y[9:])
    )
    assert difference(8, 3, 3, 7, offset([a % 2 for a, _ in X[:8]]), table)[0] == x - v
    return {
        "prefixes": necessary,
        "outside": [x, v, str(crossings(X)[0]), X, Y],
        "control": original,
        "tests": log,
        "sharp": sharp,
        "witness": witness,
        "third": first3,
        "profiles": profiles,
    }
