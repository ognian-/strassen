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


def lookthreshold(s, m, drop, value):
    p = 4 * s - 5 * drop
    q = 4 * m - 6 * drop + 4 * value
    left = 3 ** max(p, 0) << max(-q, 0)
    right = 3 ** max(-p, 0) << max(q, 0)
    return (left > right) - (left < right)


def tail(K, near10, look=False):
    k, r = K, 5 * 3**K - 1
    pre = "101" if near10 else "01"
    for b in map(int, pre):
        (k, r), _ = spaced.move(k, r, b)
    equivalent = k
    assert k in (K, K - 1)
    s = m = 0
    fast = True
    check = lookthreshold if look else threshold
    limit = 64 if look else LIMIT
    delayed = 0
    actual = []
    ends = []
    while k > 24:
        V = 3**k
        i = 100 * (r + 1 - V) // V
        if fast and i >= 3 and check(s, m, equivalent - k, limit) >= 0:
            ends.append(["H", m, s, k])
            fast = False
        if not fast and check(s, m, equivalent - k, 0) <= 0:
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
        if (
            fast
            and look
            and not one
            and 1000 * (r + 1 - V) < 1516 * V
            and (r - 2 * V) % 8 == 0
        ):
            letter = "101"
            delayed += 1
        actual.append(("H" if fast else "L", letter))
        m += len(letter)
        s += letter.count("1")
        for b in map(int, letter):
            (k, r), _ = spaced.move(k, r, b)
        assert check(s, m, equivalent - k, -6) >= 0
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
                if look:
                    assert min(interior) >= 2 and max(interior) <= 15
                else:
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
        "delays": delayed,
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


def near10(K, a=7, look=False):
    w, cost = tail(K, True, look)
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


def near70(K, look=False):
    w, cost = tail(K, False, look)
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


def neutral(count):
    """Finite trajectories near the fixed point of a five-one gap."""
    K = 8 * count + 32
    V = 3**K
    W = "011111" * count
    C = "100000" * count
    modulus = 1 << len(W)
    aim = 422 * V // 179 - 1
    R = aim + (spaced.from_bits(C) - V * spaced.from_bits(W) - aim) % modulus
    k, v = K, R
    for i, b in enumerate(map(int, W)):
        A = 3**k
        h = Q(v + 1, A) - 1
        if i % 6 == 0:
            assert Q(135, 100) < h < Q(136, 100)
            assert (v - 2 * A) % 8
        else:
            assert h < Q(101, 100)
        (k, v), c = spaced.move(k, v, b)
        assert c == int(C[i])
    assert k == K - 4 * count
    w = W + spacing.continue_tail(k, v)
    x = spaced.from_bits(w)
    y = V * x + R
    X, Y = [spaced.walk(t, len(w)) for t in (x, y)]
    assert X[-1][0] == Y[-1][0] and X[-1][1] - Y[-1][1] == K
    assert spaced.word(Y)[: len(C)] == tuple(map(int, C))
    assert spaced.heights(w)[1] < 10
    return [count, K, str(R), len(w), str(x), str(y)]


def run(times, inputs):
    seeds = (32, 64, 128, 256, 512)
    return {
        "ten": [near10(k) for k in seeds],
        "seventy": [near70(k) for k in seeds],
        "delay_ten": [near10(k, look=True) for k in seeds],
        "delay_seventy": [near70(k, look=True) for k in seeds],
        "neutral": [neutral(c) for c in (1, 4, 16)],
        "old_ninetyfour": old_controls(),
        "rotation": rotation(),
    }
