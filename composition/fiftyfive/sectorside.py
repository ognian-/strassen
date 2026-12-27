"""Frozen count versus second sign on fresh Catalan chart pairs."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from random import Random
from unittest.mock import patch

from ..fiftyfour import _angles, sectors
from ..fiftyfour.anglebound import dp, gap
from ..fiftyfour.common import past
from ..fiftyfour.cores import native


def cohort():
    known = _angles.choices()
    F = {tuple(w) for _, w in known}
    nonce = Random(55201)
    found = []
    i = 0
    while len(found) < 24:
        z = list(range(16))
        nonce.shuffle(z)
        if tuple(z) not in F and _angles.eligible(z):
            found.append((i, z))
            F.add(tuple(z))
        i += 1
    return known + found


def grouped(record):
    result = []
    for j, M in record:
        bins = defaultdict(list)
        for (_, H), (_, _, values) in zip(sectors.read(j), M, strict=True):
            for (_, (key, b)), v in zip(H, values, strict=True):
                if key == _angles.KEY:
                    bins[b].append((v > 0) - (v < 0))
        result.append((j, dict(bins)))
    return result


def live():
    old = dict(past(54, "sectors"))["ordered"]
    source = dict(old)
    which = [276, 277, *range(306, 354)]
    banks = {j: list(sectors.read(j)) for j in which}
    raw = "".join(" ".join(map(str, z)) + "\n" for zs in banks.values() for z, _ in zs)
    out = iter(native("sectors", [], raw))
    fresh = []
    for j in which:
        M = []
        for _, slots in banks[j]:
            a, b, *signs = map(int, next(out).split())
            assert 0 <= b <= a <= 2450 and a and len(signs) == len(slots)
            M.append([a, b, signs])
        if j < 306:
            assert source[j] == M
        else:
            fresh.append((j, M))
    assert next(out, None) is None
    return grouped(old), grouped(fresh), fresh


def faces(trials, overlap, shuffled):
    for j, T in trials:
        z = list(T.get(overlap, ()))
        if shuffled:
            Random(550000 + 100 * j + overlap).shuffle(z)
        yield ((z + [None])[0], (z + [None, None])[1], len(z)), z[2:]


def observe(x, k):
    a, b, n = x
    return [(), (a,), (a, b), (a, n), (a, b, n)][k + 1]


def fit(training):
    model = defaultdict(Counter)
    for x, z in training:
        for i in range(-1, 4):
            model[i, observe(x, i)].update(z)

    def predict(x, i):
        for j in ([0, -1], [1, 0, -1], [2, 0, -1], [3, 1, 0, -1])[i]:
            c = model[j, observe(x, j)]
            if c:
                return min(c, key=lambda b: (-c[b], b))
        return -1

    return predict


def tariff(count, pay):
    # Extra sensor prices equal, in fifths. The baseline uses only the first.
    slopes = [0, count, count, 2 * count]
    levels = {Q(0)}
    for i, c in enumerate(pay):
        for j, d in enumerate(pay):
            if slopes[i] != slopes[j]:
                x = Q(c - d, slopes[j] - slopes[i])
                if x > 0:
                    levels.add(x)

    def winner(x):
        return min(range(4), key=lambda j: (pay[j] + slopes[j] * x, j))

    cuts = sorted(levels)
    ends = cuts[1:] + [cuts[-1] + 1]
    result = []
    for x, y in zip(cuts, ends, strict=True):
        right = winner((x + y) / 2)
        if not result or right != result[-1][-1]:
            result.append([str(x), winner(x), right])
    return result


def fitted(train, test, q, shuffled):
    before = list(faces(train, q, shuffled))
    after = list(faces(test, q, shuffled))
    predict = fit(before)

    def bill(L):
        count = Counter()
        wrong = [0] * 4
        wrongcharts = [0] * 4
        changed = [0] * 4
        for x, z in L:
            count.update(z)
            for i in range(4):
                b = predict(x, i)
                misses = sum(a != b for a in z)
                wrong[i] += misses
                wrongcharts[i] += bool(misses)
                changed[i] += b != predict(x, 0)
        costs = [10 * y for y in wrong]
        return [sum(count.values()), wrong, wrongcharts, changed, tariff(len(L), costs)]

    A, B = bill(before), bill(after)
    k = min(
        range(4), key=lambda i: (10 * A[1][i] + 5 * len(before) * [0, 1, 1, 2][i], i)
    )
    d = 10 * (B[1][0] - B[1][k]) - 5 * len(after) * [0, 1, 1, 2][k]
    return [q, A, B, k, d]


def risk(train, test):
    rows = []
    for cohort in (train, test):
        for rent in (1, 2):
            costs = []
            for _, Z in cohort:
                a = len(Z.get(3, []))
                m = sum(map(len, Z.values()))
                b = m - a - len(Z.get(2, []))
                d = -2 * m + 5 * (1 - rent) * b
                assert m == 14
                for c in (0, 5):
                    best = min(c * r + gap(a, b, d, r) for r in range(a + b + 1))
                    assert best == dp(a, b, d, a + b, c)
                costs.append([gap(a, b, d, 0), best])
            rows.append([len(cohort), rent, *map(sum, zip(*costs))])
    return rows


def run(times, inputs):
    z = cohort()
    with patch.object(_angles, "choices", return_value=z):
        train, test, tapes = live()
    qs = sorted(set().union(*(set(x) for j, x in train + test)))
    menu = [[fitted(train, test, q, s) for q in qs] for s in (False, True)]
    old = dict(train)
    assert {q: len(a) for q, a in old[276].items()} == {
        q: len(a) for q, a in old[277].items()
    }
    assert old[276] != old[277]
    return {"draws": z[32:], "scores": tapes, "fees": menu, "risk": risk(train, test)}
