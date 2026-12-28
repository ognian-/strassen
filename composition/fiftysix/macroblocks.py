"""Simultaneous real-height and parity coverage for the synchronized calendar."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache

from ..fiftyfour import spacing, speed
from ..fiftythree import spaced
from .hysteresis import bits

B = 17
D = 100000 * 3**B
TOP = 9 * D // 5
BIT = 1 << 15


def raw_digit(v):
    return bool(((v >> 7) ^ (v >> 11)) & 1)


@cache
def offers():
    """Each interval supports its word uniformly, given the low bits and count."""
    forms = [[] for _ in range(B + 1)]

    def visit(w, s, p, q, beta, lo, hi):
        m = len(w)
        a = 1 << m
        # The unperturbed current height equals (p*h-q)/a.
        # Allow 1/100000 of positive drift at every prefix.
        lo = max(lo, (D * q + a * (D // 250)) // p)
        hi = min(hi, (D * q + a * (544999 * D // 100000)) // p)
        if lo >= hi:
            return
        if w.endswith("1") and 3 ** (40 * s) >= 1 << (40 * m + 3 * (s + m)):
            left = max(lo, (D * q + a * D) // p)
            h = min(hi, (D * q + a * (TOP - D // 100000)) // p)
            if left < h:
                # The least companion count with 3G >= 2(s-t).
                t = s - ((3 ** (3 * s)).bit_length() - 1 - 3 * m) // 2
                x = (-beta * pow(p, -1, a)) % a
                forms[m].append((w, x, t, left, h))
        if m < B:
            visit(w + "1", s + 1, 3 * p, 3 * q, 3 * beta + a, lo, hi)
            if not w.endswith("0"):
                visit(w + "0", s, p, q + a, beta, lo, hi)

    visit("", 0, 1, 0, 0, D, TOP)
    return forms


def subtract(active, m, weights):
    a = 1 << m
    b = a >> 1
    rows = offers()[m]
    found = set()
    nxt = []

    def remove(v, r, low, high, start=0):
        for i in range(start, len(rows)):
            w, x, t, left, h = rows[i]
            if left >= high or h <= low or weights[(v * x + r) % a] < t:
                continue
            found.add(w)
            if low < left:
                remove(v, r, low, left, i + 1)
            if h >= high:
                return
            low = h
        nxt.append((v, r, low, high))

    for v, r, left, h in active:
        for z in (v,) if m in (1, 3) else (v, v + b):
            remove(z, r, left, h)
            remove(z, r + b, left, h)
    return nxt, [m, len(rows), len(found), len(nxt)]


def cover():
    assert 300000 * (3**B - (1 << B)) < (1 << B) * 3**24
    active = [(1, 0, D, TOP)]
    weights = [0]
    data = []
    for m in range(1, B + 1):
        a = 1 << m
        b = a >> 1
        weights = [
            (i & 1) + weights[((3 * i + 1 if i & 1 else i) // 2) % b] for i in range(a)
        ]
        active, row = subtract(active, m, weights)
        data.append(row)
        if m == 15:
            unpriced = active
        if m == 16:
            assert len(active) == 1
            last = active[0]
    assert not active
    return data, last, unpriced


def admitted(m, x, t, v, r):
    """Each bit indicates guaranteed service at one pair of hidden digits."""
    n = min(m, 16)
    return sum(
        1 << i
        for i in range(4)
        if spaced.walk(((v + BIT * (i // 2)) * x + r + BIT * (i % 2)) % (1 << n), n)[
            -1
        ][1]
        >= t
    )


def rights(active):
    remaining = []
    for v, r, low, high in active:
        masks = []
        for m in (16, 17):
            for _, x, t, left, h in offers()[m]:
                if low < h and left < high:
                    masks.append((left, h, admitted(m, x, t, v, r)))
        masks.sort()
        failures = []
        for need in (15, 5, 10, 9, 6, 2, 4):
            p = low
            for left, h, mask in masks:
                if mask & need == need:
                    if left > p:
                        break
                    p = max(p, h)
            if p < high:
                failures.append(need)
        policy = (5, 10) if raw_digit(v) else (9, 6)
        assert not set(failures).intersection((*policy, 9, 2, 4))
        if failures:
            remaining.append([v, r, str(Q(low, D)), str(Q(high, D)), failures])
    return remaining


def impossible(v, r, lower, upper):
    """Outer interval test, allowing a different height anywhere in the band."""
    hits = Counter()

    def visit(w, s, p, beta, lo, hi):
        m = len(w)
        if hi * 100000 < 399 or lo * 100 > 545:
            return
        if (
            w.endswith("1")
            and hi * 100000 >= 99999
            and lo * 5 <= 9
            and 3 ** (40 * s) >= 1 << (40 * m + 3 * (s + m))
        ):
            x = (-beta * pow(p, -1, 1 << m)) % (1 << m)
            t = s - ((3 ** (3 * s)).bit_length() - 1 - 3 * m) // 2
            hits[admitted(m, x, t, v, r)] += 1
        if m < B:
            visit(w + "1", s + 1, p * 3, 3 * beta + (1 << m), 3 * lo / 2, 3 * hi / 2)
            if not w.endswith("0"):
                visit(w + "0", s, p, beta, (lo - 1) / 2, (hi - 1) / 2)

    visit("", 0, 1, 0, Q(lower, 1000), Q(upper, 1000))
    return [v, r, lower, upper, sorted(hits.items())]


def choose(V, r):
    # Compare against rational endpoints directly without rounding h.
    H = D * (r + 1 - V)
    v, z = V % BIT, r % BIT
    raw = raw_digit(v)
    reply = ((r if raw else V ^ r) // BIT) % 2
    for m, words in enumerate(offers()):
        for w, x, t, left, h in words:
            if left * V <= H <= h * V:
                n = min(m, 16 if (x % 2 == 0) == raw else 15)
                y = (v * x + z + BIT * reply) % (1 << n)
                if spaced.walk(y, n)[-1][1] >= t:
                    return w
    raise AssertionError


def obstruction(last):
    k = 9298
    V = 3**k
    v, r, left, h = last
    assert v == V % 65536
    aim = 25 * V // 9 - 1
    R = aim + (r - aim) % 65536
    assert left * V < D * (R + 1 - V) < h * V
    answers = []
    seen = [0] * (B + 1)

    def visit(level, p, w, s, A):
        m = len(w)
        z = p + 1 - A
        if 250 * z < A or 100 * z > 545 * A:
            return
        seen[m] += 1
        if (
            w.endswith("1")
            and A <= z
            and 5 * z <= 9 * A
            and 3 ** (40 * s) >= 1 << (40 * m + 3 * (s + m))
            and 3 ** (3 * s) >= 1 << (3 * m + 2 * (k - level))
        ):
            answers.append(w)
        if m < B:
            for b in (1,) if w.endswith("0") else (1, 0):
                (a, q), _ = spaced.move(level, p, b)
                C = 3 * A if a > level else A // 3 if a < level else A
                visit(a, q, w + str(b), s + b, C)

    visit(k, R, "", 0, V)
    assert answers and min(map(len, answers)) == B and choose(V, R) in answers
    return [k, R - aim, seen, answers]


def above(s, m, d, bound):
    # G - 2d/3 >= bound.
    p = 3 * m + 2 * d + 3 * bound
    return p <= 0 or 3 ** (3 * s) >= 1 << p


def tail(K, ten):
    pre = "101" if ten else "01"
    k, r = K, 5 * 3**K - 1
    for b in map(int, pre):
        (k, r), _ = spaced.move(k, r, b)
    origin = k
    m = s = 0
    fast = True
    blocks = []
    switches = []
    while k >= 24 + B:
        V = 3**k
        z = r + 1 - V
        i = 100 * z // V
        assert 3 <= i <= 544
        if fast and above(s, m, origin - k, 128):
            fast = False
            switches.append(["L", m, s, k])
        elif not fast and not above(s, m, origin - k, 0):
            fast = True
            switches.append(["H", m, s, k])
        if fast:
            if z < V:
                w = "1"
            elif 5 * z > 9 * V:
                w = "01"
            else:
                w = choose(V, r)
                blocks.append([m, k, w])
        else:
            one = (
                i < 363
                if r & 1
                else i < 105 or (i < 158 and (r & -r) > ((V - 1) & -(V - 1)))
            )
            w = "1" if one else "01"
        pre += w
        m += len(w)
        s += w.count("1")
        for b in map(int, w):
            (k, r), _ = spaced.move(k, r, b)
        assert above(s, m, origin - k, -6)
    assert 24 <= k <= 40
    stop = k
    while 10 * (r + 1) < 13 * 3**k:
        pre += "1"
        (k, r), _ = spaced.move(k, r, 1)
    w = pre + spacing.continue_tail(k, r)
    c = spaced.follow(K, 5 * 3**K - 1, w)
    q, peak = spaced.heights(w)
    assert "00" not in w and peak < 10 and 5 < q < 6
    assert q - 5 == (spaced.heights(c)[0] - 1) / 3**K
    return w, {"blocks": blocks, "switches": switches, "last": stop}


def enter(K):
    w, cost = tail(K, True)
    a = 7
    suf = "110" * K + w
    n = 1 << len(suf)
    p = (spaced.from_bits(suf) + 5) * pow(3, -2 * a, n) % n or n
    x = (p << (3 * a)) - 5
    y = x + 5 - (1 << a)
    W = "110" * a + suf
    X, Y = (spaced.walk(t, len(W)) for t in (x, y))
    assert x - y == 123 and y > 0 and X[-1] == Y[-1]
    assert spaced.word(X) == tuple(map(int, W))
    gap = spaced.heights(W)[1] - 10
    assert gap == 2 * (spaced.heights(w)[0] - 5) > 0
    return [K, bits(gap), len(W) + W.count("1"), str(x), str(y), cost]


def least(K):
    w, cost = tail(K, False)
    row = speed.certificate(w, K)
    j = row["levels"][0]
    if j < K:
        row["changed_level"] = spaced.lift(w, K, j)
    row["cost"] = cost
    return row


def run(times, inputs):
    data, last, active = cover()
    v, r, left, h = last
    seeds = (64, 128, 256)
    return {
        "partition": data,
        "failure": [v, r, str(Q(left, D)), str(Q(h, D))],
        "direct": obstruction(last),
        "rights": rights(active),
        "impossible": [
            impossible(17993, 8471, 1769, 1771),
            impossible(25801, 3095, 1745, 1746),
            impossible(26185, 24855, 1769, 1771),
            impossible(27849, 7191, 1745, 1746),
            impossible(23753, 31767, 1745, 1746),
        ],
        "ten": [enter(K) for K in seeds],
        "seventy": [least(K) for K in seeds],
    }
