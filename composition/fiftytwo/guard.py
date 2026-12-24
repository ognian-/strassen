"""Sharp backwards guard for high-lag last crossings. Positive shortcut only."""

from fractions import Fraction as Q
from functools import cache

from ..campaign51_pilot import path


def backwards(lag, e):
    """Minimum peak on the predecessor segment through the last lag odd steps."""

    def visit(x, left, height, peak, bits):
        if peak >= 71:
            return []
        if not left:
            return [(peak, bits)]
        out = visit(2 * x, left, 2 * height, max(peak, 2 * height), bits + "0")
        if x % 3 == 2:
            q = (2 * height + 1) / 3
            out += visit((2 * x - 1) // 3, left - 1, q, max(q, peak), bits + "1")
        return out

    q = Q(3**lag - e)
    return visit(e, lag, q, q, "")


def move(k, r, b):
    # During a negative lag -k, y = 3^k x+r. Choose the reference bit b.
    c = (r ^ b) & 1
    h = k + c - b
    if h < 0:
        return None
    d = 3**c * r + c - 3**h * b
    assert not d % 2
    return (h, d // 2), c


def value(k, r):
    return Q(r + 1, 3**k)


def envelope(v):
    return (8 * v - 2) / 3


def verify(k, r, word):
    v = [(k, r)]
    other = []
    for b in map(int, word):
        assert (k, r) != (0, 0)
        (k, r), c = move(k, r, b)
        assert r >= 0
        v.append((k, r))
        other.append(c)
    assert (k, r) == (0, 0)
    q = peak = Q(1)
    for (j, a), b in zip(v[-2::-1], map(int, word[::-1]), strict=True):
        q = (2 * q + b) / 3**b
        assert value(j, a) <= q
        peak = max(q, peak)
    assert peak <= 70 and q <= envelope(value(*v[0]))
    return "".join(map(str, other)), q, peak


@cache
def completions():
    """For the 67 base states use only lags 0, -1, -2 in a finite search."""
    states = [(k, r) for k in range(3) for r in range(35 * 3**k)]
    allowed = set(states)
    transitions = []
    for s in states:
        for b in (0, 1):
            t = move(*s, b)
            if t and t[0] in allowed:
                transitions.append((s, t[0], b))
    best = {(0, 0): (Q(1), "")}
    for depth in range(1, 33):
        new = best.copy()
        for src, dst, b in transitions:
            if dst not in best or src == (0, 0):
                continue
            h, w = best[dst]
            q = (2 * h + b) / 3**b
            if q <= 70 and (src not in new or q < new[src][0]):
                new[src] = q, str(b) + w
        best = new
        if all(
            (1, r) in best and best[1, r][0] <= envelope(value(1, r))
            for r in range(5, 72)
        ):
            break
    records = {}
    for r in range(5, 72):
        q, w = best[1, r]
        C, H, M = verify(1, r, w)
        assert H == q
        records[r] = [w, C, str(q), str(M)]
    return depth, records


def bit(k, r):
    z = r + 1
    a = 3**k
    if not z % 2:
        return int(z < 16 * a)
    if z < 4 * a:
        return 1
    if 2 * z > 11 * a:
        return 0
    return int((r & -r) > ((a - 1) & -(a - 1)))


def close(k):
    s = (k, 5 * 3**k - 1)
    _, table = completions()
    w = []
    even = 0
    record = k
    while s[0] > 1:
        j, r = s
        b = bit(j, r)
        t, _ = move(j, r, b)
        v = value(*s)
        u = value(*t)
        assert 2 <= v <= 24 and 2 <= u <= 24
        assert (2 * envelope(u) + b) / 3**b <= envelope(v)
        # Compare (5/3)^k max(8,V) by cancelling the common factors.
        factor = Q(5, 3) ** (t[0] - j) * max(8, u) / max(8, v)
        assert factor <= 1
        if not (r + 1) % 2:
            assert factor <= Q(9, 10)
            even += 1
        s = t
        w.append(str(b))
        record = max(record, s[0])
    w = "".join(w) + table[s[1]][0]
    other, q, peak = verify(k, 5 * 3**k - 1, w)
    return w, other, q, peak, even, record


def from_bits(bits):
    # A positive starting value with the requested successive parities.
    x = 0
    for i, c in enumerate(map(int, bits[::-1]), 1):
        m = 1 << i
        x = (2 * x - c) * pow(3, -c, m) % m
    return x or m


def witness(k):
    w, c, q, m, h, K = close(k)
    before = "101001"
    out = "10010" + "110" * k
    bits = before + out + w
    other = "0" * 6 + "1" * len(out) + c
    y = from_bits(other[6:])
    u, v = 64 * y + 17, 64 * y
    X = list(path(u, len(bits)))
    Y = list(path(v, len(bits)))
    assert X[-1] == Y[-1]
    assert X[6] == (27 * y + 8, 3) and Y[6] == (y, 0)
    assert all(x % 2 == int(b) for (x, _), b in zip(X[:-1], bits, strict=True))
    assert all(x % 2 == int(b) for (x, _), b in zip(Y[:-1], other, strict=True))
    for (x, i), (a, j) in zip(X[7:], Y[7:], strict=True):
        assert 3 ** max(0, i - j) * a >= 3 ** max(0, j - i) * x
    peak = z = Q(1)
    for b in map(int, bits[::-1]):
        z = (2 * z + b) / 3**b
        peak = max(peak, z)
    gap = peak - 70
    assert 0 < gap <= Q(23552, 243) * Q(8, 9) ** k
    assert gap == Q(1024, 81) * Q(8, 9) ** k * (q - 5)
    return [k, str(u), str(v), len(bits), h, K, str(q), str(m), str(peak), str(gap)]


def run(times, inputs):
    logs = [
        [l, e, int(h), w]
        for l in (3, 4)
        for e in range(1, 3 ** (l - 1) + 1)
        for h, w in backwards(l, e)
    ]
    assert logs == [[3, 2, 46, "10101"], [3, 8, 70, "100101"], [4, 26, 55, "11101"]]
    depth, small = completions()
    return {
        "predecessors": logs,
        "depth": depth,
        "tails": small,
        "meetings": [witness(k) for k in (1, 2, 3, 7, 10, 20, 50, 100, 250, 512)],
    }
