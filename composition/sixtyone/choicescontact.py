"""Fixed-sum rational histories straddling a change of pinned rotation offset."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations, pairwise
from math import comb, lcm

from ..fiftyeight.choicesoffset import move
from ..sixty.choicesbase import emit

K = [3 * j // 2 for j in range(9)]
Q = 67
WARM = 1759
B = F(1, 500)
d = F(1, 1000)


@cache
def initial():
    x = [0] * 8
    for _ in range(WARM):
        x = move(x, 1, K, Q)
    assert x == [2438, 2492, 2548, 2613, 2680, 2713, 2789, 2835]
    return tuple(F(a, Q) for a in x)


def sums(x):
    return [a + b for a, b in zip(x[::2], x[1::2], strict=True)]


def centre(i):
    y = sums(initial())
    y[0] -= d
    y[-1] += d
    y = [t - y[i] - B - 1 for t in y]
    eta = (B + 2 * (F(7, 2) - (y[i + 1] - y[i])) / 3) / 3
    x = []
    for j, t in enumerate(y):
        if j == i:
            x.extend((-1 + 2 * eta, eta - B))
            continue
        k = (t - 1) // 2
        a = (t - 1) % 2
        x.extend((k + 2 * (a + B) / 3 + 2 * eta, k + 1 + (a - 2 * B) / 3 + eta))
    assert x[2 * i + 1] + x[2 * i + 2] == 1
    x[2 * i + 1 : 2 * i + 3] = [F(0), F(1)]
    return x


def lift(i, x):
    """Unpack the final contact. Undo all pair rotations with explicit pulses."""
    a = 2 * i
    v = list(x)
    eta = (x[a] + 1) / 2
    v[a + 1] = eta - B
    v[a + 2] = x[a + 1] + x[a + 2] - v[a + 1]
    assert 0 < v[a + 1] < v[a + 2] < 1
    z = [u - eta * (2 - j % 2) for j, u in enumerate(v)]
    y = sums(z)
    assert y[i] == -1 - B
    before = sums(initial())
    rise = (sum(y) - sum(before)) / 4
    pulse = [sum(before[:j]) + rise * j - sum(y[:j]) for j in (1, 2, 3)]
    assert all(d / 2 < e < 2 * d for e in pulse)
    table = []
    for j in range(4):
        if j == i:
            continue
        alpha = (y[j] - 1) % 2
        offset = 3 * (z[2 * j] % 1) / 2 - alpha
        assert B / 2 < offset < 2 * B and 0 < alpha + offset < F(3, 2)
        table.append(alpha + offset)
    table.sort(reverse=True)
    table.append(0)

    word = []

    def common(residue):
        # Rotate by the nearest congruent increment to 15/4.
        step = F(11, 4) + (residue - F(11, 4)) % 2
        word.extend([step / 15] * 5)
        return step

    for j, e in enumerate(pulse):
        add = common(1 - before[j + 1])
        delta = F(7, 2) - (before[j + 1] - before[j])
        alpha = F(3, 2) - delta - d
        word.extend([alpha / 3, e + d])
        before = [t + add + alpha + 3 * (e + d) for t in before]
        before[j] -= e
        before[j + 1] += e

    common(y[0] - before[0] - table[0])
    word.extend((s - t) / 3 for s, t in pairwise(table))
    word.append(eta)
    assert all(0 < a < F(1, 2) for a in word)
    return word


def replay(word):
    scale = lcm(Q, *(a.denominator for a in word), 1000)
    x = [int(a * scale) for a in initial()]
    fees = [int(a * scale) for a in word]
    for fee in fees:
        x = move(x, fee, K, scale)
    after = move(x, scale // 1000, K, scale)
    return scale, fees, x, after


def null(erased):
    # Coefficient of t^erased in the cardinal polynomial of node i, up to 7!.
    w = []
    for i in range(8):
        poly = [1]
        for j in range(8):
            if i == j:
                continue
            poly = [
                a - (j + 1) * b for a, b in zip([0, *poly], [*poly, 0], strict=True)
            ]
        w.append((-1) ** (7 - i) * comb(7, i) * poly[erased])
    assert all(w) and all(
        sum(v * (i + 1) ** r for i, v in enumerate(w)) == (5040 if r == erased else 0)
        for r in range(8)
    )
    return w


def flips(w):
    return [j for j in range(3) if w[2 * j + 1] * w[2 * j + 2] > 0]


def pair(jk, erased, which):
    j, k = jk
    w = null(erased)
    w[j], w[k] = w[k], w[j]
    a = 2 * which + 1
    if w[a] < 0:
        w = [-t for t in w]
    assert w[a] > 0 and w[a + 1] > 0
    eps = F(1, 10**11)
    x = centre(which)
    x[a + 1] -= eps * w[a + 1]
    y = [v + eps * u for v, u in zip(x, w, strict=True)]
    words = [lift(which, t) for t in [x, y]]
    assert len(words[0]) == len(words[1]) and sum(words[0]) == sum(words[1])
    records = []
    translates = []
    observations = []
    labels = list(range(1, 9))
    labels[j], labels[k] = labels[k], labels[j]
    for t, word in zip([x, y], words, strict=True):
        scale, fees, v, after = replay(word)
        shifts = {F(s, scale) - r for s, r in zip(v, t, strict=True)}
        assert len(shifts) == 1
        translates.extend(shifts)
        observations.append(
            [
                F(sum(p * b**r for p, b in zip(v, labels, strict=True)), scale)
                for r in range(8)
            ]
        )
        records.append([scale, fees, v, after])
    assert translates[0] == translates[1] and translates[0].denominator == 1
    assert [r for r in range(8) if observations[0][r] != observations[1][r]] == [erased]
    assert any(
        p * records[1][0] != q * records[0][0]
        for p, q in zip(records[0][3], records[1][3], strict=True)
    )
    return [jk, erased, which, records]


def run():
    hits = []
    rest = []
    for jk in combinations(range(8), 2):
        j, k = jk
        w = null(1)
        w[j], w[k] = w[k], w[j]
        available = flips(w)
        if available:
            hits.extend(pair(jk, e, available[0]) for e in range(1, 8))
        else:
            rest.append([jk, (j - k) % 2])
    return {
        "preparation": [Q, WARM],
        "after": [1, 1000],
        "contacts": hits,
        "other": rest,
    }


if __name__ == "__main__":
    emit(run)
