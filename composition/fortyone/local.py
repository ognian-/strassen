"""Necessary support for a monotone repair of the old four-letter certificate."""

from .common import get


def run(times, inputs):
    S = 10**15
    a = 100000
    best = min(get("delay", inputs)["rows"], key=lambda w: w["rate"])
    old = min(get("delay")["rows"], key=lambda w: w["rate"])
    b = best["rate"]
    m = best["m"]
    assert m == old["m"] and best["n"] == old["n"] == 4

    def up(x, y):
        return (x + y - 1) // y

    coeff = [up(S * a**152, (b - a) * b**151)] + [
        up(S * a ** (j + 1), b ** (j + 1)) for j in range(1, 151)
    ]

    def test(row):
        w = [0] * m
        for i, z in row["weights"]:
            w[i] = z
        h = w
        peaks = []
        for _ in range(4):
            q = 3 * len(h)
            peaks.append(max(h))
            f = [0] * q
            for y in range(1, q):
                if not y % 3:
                    continue
                x = y
                s = peaks[-1] * coeff[0]
                for c in coeff[1:]:
                    x = 2 * x % q
                    if x % 9 in (4, 7):
                        s += c * h[x // 3]
                f[y] = up(s, S)
            h = f
        violations = []
        for j, t in row["weights"]:
            value = max(h[j::m])
            if value > t:
                violations.append([j, value - t, t == max(w)])
        return peaks, violations

    peaks, bad = test(best)
    assert not bad and peaks == best["peaks"]
    return dict(rate=b, base=old["rate"], replayed=peaks, old=test(old))
