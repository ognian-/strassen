"""Control the discount left after paying for a change of level."""

from fractions import Fraction as Q
from itertools import groupby

from ..fiftyfour import levels, spacing, speed
from ..fiftyfour.common import past
from ..fiftythree import spaced

LIMIT = 36


def threshold(s, m, drop, value):
    # 5 times the slack equals 5*(s-drop) log2 3 -5m + 6*drop.
    exponent = 5 * value + 5 * m - 6 * drop
    if exponent < 0:
        return 1
    p = 3 ** (5 * (s - drop))
    q = 1 << exponent
    return (p > q) - (p < q)


def tail(K, near10):
    k, r = K, 5 * 3**K - 1
    pre = "101" if near10 else "01"
    for b in map(int, pre):
        (k, r), _ = spaced.move(k, r, b)
    equivalent = k
    assert k in (K, K - 1)
    s = m = 0
    fast = True
    actual = []
    ends = []
    while k > 24:
        V = 3**k
        i = 100 * (r + 1 - V) // V
        if fast and i >= 3 and threshold(s, m, equivalent - k, LIMIT) >= 0:
            ends.append(["H", m, s, k])
            fast = False
        if not fast and threshold(s, m, equivalent - k, 0) <= 0:
            ends.append(["L", m, s, k])
            fast = True
        if fast:
            one = i < 101
        else:
            assert 3 <= i <= 544
            one = (
                i < 363
                if r & 1
                else i < 105 or i < 158 and (r & -r) > ((V - 1) & -(V - 1))
            )
        letter = "1" if one else "01"
        actual.append(("H" if fast else "L", letter))
        m += len(letter)
        s += 1
        for b in map(int, letter):
            (k, r), _ = spaced.move(k, r, b)
        assert threshold(s, m, equivalent - k, -6) >= 0
    assert k == 24
    ends.append(["H" if fast else "L", m, s, k])
    term = ""
    while 10 * (r + 1) < 13 * 3**k:
        term += "1"
        (k, r), _ = spaced.move(k, r, 1)
    assert 13 <= k <= 24
    term += spacing.continue_tail(k, r)
    pieces = []
    lengths = []
    for arm, run in groupby(actual, lambda item: item[0]):
        bits = "".join(t for j, t in run)
        pieces.append(bits)
        if arm == "H":
            interior = list(map(len, bits.split("0")[1:-1]))[3:]
            if interior:
                assert min(interior) >= 4 and max(interior) <= 14
                assert sum(interior) >= 5 * len(interior) - 1
                lengths.extend(interior)
    w = pre + "".join(pieces) + term
    q, M = spaced.heights(w)
    assert "00" not in w and M < 10 and 5 < q < 6
    c = spaced.follow(K, 5 * 3**K - 1, w)
    assert q - 5 == (spaced.heights(c)[0] - 1) / 3**K
    assert 100 * (s + m) <= 2675 * equivalent + 80000
    return w, {
        "phases": ends,
        "ordinary": m + s,
        "lengths": sorted(set(lengths)),
        "terminal": len(term),
    }


def bits(q):
    b = q.denominator.bit_length() - q.numerator.bit_length()
    if q * 2**b > 1:
        b -= 1
    assert q * (Q(2) ** b) <= 1 < q * (Q(2) ** (b + 1))
    return b


def near10(K, a=7):
    w, cost = tail(K, True)
    suf = "110" * K + w
    M = 1 << len(suf)
    n = (spaced.from_bits(suf) + 5) * pow(3, -2 * a, M) % M or M
    x = (n << (3 * a)) - 5
    y = x + 5 - (1 << a)
    W = "110" * a + suf
    L = len(W)
    X, Y = [spaced.walk(t, L) for t in (x, y)]
    assert X[-1] == Y[-1] and x > y > 0
    assert spaced.word(X) == tuple(map(int, W))
    assert spaced.word(Y)[: 3 * a] == (0,) * a + (1,) * (2 * a)
    gap = spaced.heights(W)[1] - 10
    assert gap == 2 * (spaced.heights(w)[0] - 5) > 0
    return {
        "seed": K,
        "prefix": a,
        "bits": bits(gap),
        "starts": [str(x), str(y)],
        "steps": [L, L + W.count("1")],
        "gap": str(gap),
        "cost": cost,
    }


def near70(K):
    w, cost = tail(K, False)
    row = speed.certificate(w, K)
    j = row["levels"][0]
    if j < K:
        row["changed_level"] = spaced.lift(w, K, j)
    row["cost"] = cost
    return row


def rotation():
    base = past(55, "deadline")["scales"][1]["word"]
    assert levels.direct(base) == [24, 25]
    unit, b, schedules = past(54, "rationalwrap")["order"]
    assert [unit, b] == [4, 2]
    reports = []
    for H, cal, trace in schedules:
        high = 0
        checks = []
        for i, t, best, pay in trace:
            w = "110" * t + base
            J = levels.direct(w)
            assert J == [24 - t, 25 - t]
            half = any(p in J and p + 1 in J for p in (18, 22))
            assert half == (t in (2, 6))
            if t <= 8 and t % 2:
                high = max(1, high)
            if half:
                high = 2
            assert high == best
            checks.append([i, t, J, half, pay])
        reports.append([H, cal, checks])
    return reports


def old_controls():
    archive = past(53, "minimum")
    assert past(55, "deadline")["guard94"] == list(archive)
    out = []
    for K, _, _, _, m, x, g, *_ in archive["small"]:
        x = int(x)
        t = spaced.walk(x, m)
        assert spaced.heights("".join(map(str, spaced.word(t))))[1] == 94 + Q(g)
        for d in (1, 2, 3):
            assert spaced.walk(x - d, m)[-1] == t[-1]
        out.append([K, m, g])
    return out


def run(times, inputs):
    seeds = (32, 64, 128, 256, 512)
    return {
        "ten": [near10(k) for k in seeds],
        "seventy": [near70(k) for k in seeds],
        "old_ninetyfour": old_controls(),
        "rotation": rotation(),
    }
