"""Moving one integral offset through the interior of a staggered pair."""

from itertools import pairwise

from ..sixtyone.choicescontact import B, F, d, initial, null, replay, sums
from ._write import emit


def centre(i):
    y = sums(initial())
    y[0] -= d
    y[-1] += d
    h = B / 3
    x = []
    for j, value in enumerate(y):
        if j == i:
            x.extend([F(-1), F(0)])
            continue
        t = value - y[i] - B - 1
        k = (t - 1) // 2
        a = (t - 1) % 2
        x.extend((k + 2 * (a + B) / 3 + 2 * h, k + 1 + (a - 2 * B) / 3 + h))
    return x


def pulse(i, x):
    eta = (sum(x[2 * i : 2 * i + 2]) + 1 + B) / 3
    assert 0 < eta < B
    z = [u - eta * (2 - j % 2) for j, u in enumerate(x)]
    z[2 * i : 2 * i + 2] = [F(-1), -B]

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


def run():
    hits = []
    for j, k in [(1, 2), (3, 4), (5, 6), (0, 7)]:
        for e in range(1, 8):
            w = null(e)
            w[j], w[k] = w[k], w[j]
            i = next(i for i in range(3) if w[2 * i] * w[2 * i + 1] > 0)
            if w[2 * i] < 0:
                w = [-x for x in w]
            dx = [F(n, 10**11) for n in w]
            x = centre(i)
            x[2 * i + 1] -= dx[2 * i + 1]
            y = [a + b for a, b in zip(x, dx, strict=True)]
            X, Y = [pulse(i, a) for a in (x, y)]
            assert sum(X) == sum(Y)
            records = [replay(v) for v in (X, Y)]
            (t, _, h, H), (s, _, g, G) = records
            assert [F(b, s) - F(a, t) for a, b in zip(h, g, strict=True)] == dx
            assert any(a * s != b * t for a, b in zip(H, G, strict=True))
            hits.append([j, k, e, i, records])
    return hits


if __name__ == "__main__":
    emit(run)
