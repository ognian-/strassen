"""A uniform cost potential, a rate interval and finite witnesses."""

import json
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

from ..fiftythree import spaced
from .levels import singles
from .spacing import continue_tail


def abstract():
    # i names [i,i+1) in hundredths. The omitted correction in hundredths
    # is positive or zero and less than 1/4. Use closed upper endpoints.
    for i in range(3, 541):
        for j in range((6 * i) // 4, min(540, (6 * i + 6) // 4) + 1):
            if i < 104:
                yield i, j, 0, 2
            if i < 360:
                yield i, j, -1, 2
        if i >= 156:
            for j in range(3 * (i - 100) // 4, 3 * (i - 99) // 4 + 1):
                yield i, j, 0, 3
                yield i, j, -1, 3
                if i >= 360:
                    yield i, j, 1, 3
        if 104 <= i < 156:
            for j in range(3, 353):
                yield i, j, -1, 3


def table():
    edges = list(abstract())
    p = [0] * 541
    for _ in range(len(p)):
        previous = p.copy()
        for i, j, d, c in edges:
            p[i] = max(p[i], p[j] + 32 * d + c)
        if p == previous:
            break
    assert max(p) == 59
    assert all(p[i] - p[j] >= 32 * d + c for i, j, d, c in edges)
    assert (Q(2, 3) ** 6 * Q(150001, 100000) ** 5) ** 25 * 2**12 < 1
    assert (64 * Q(408, 1000) ** 5) ** 25 * 2**6 < 1
    return [len(edges), [(i, v) for i, v in enumerate(p) if i >= 3 and v != p[i - 1]]]


def choice(k, r):
    a = 3**k
    z = r + 1 - a
    if r % 2:
        first = 5 * z <= 18 * a
    elif 25 * z < 26 * a:
        first = True
    elif 25 * z > 39 * a:
        first = False
    else:
        first = (r & -r) > ((a - 1) & -(a - 1))
    return "1" if first else "01"


def uniform(K):
    k, r = K, 5 * 3**K - 1
    prefix = []
    visits = Counter()
    steps = []
    on = False
    while k > 14:
        a = 3**k
        assert 3 * a <= 100 * (r + 1 - a) < 541 * a
        middle = 26 * a <= 25 * (r + 1 - a) <= 39 * a
        if middle and not on:
            visits[k] += 1
            on = True
        decision = choice(k, r)
        for b in map(int, decision):
            steps.append((k, b))
            if r % 2:
                on = False
            (k, r), _ = spaced.move(k, r, b)
            assert 2 * 3**k <= 100 * (r + 1 - 3**k) <= 541 * 3**k
        prefix.append(decision)
    assert k == 14 and max(visits.values(), default=0) <= 2
    for i in range(7):
        a = 3**k
        if 10 * (r + 1 - a) >= 3 * a:
            break
        assert i < 6
        prefix.append("1")
        (k, r), _ = spaced.move(k, r, 1)
    assert 8 <= k <= 14 and 10 * (r + 1 - 3**k) >= 3 * 3**k
    price = slack = 0
    for j, b in reversed(steps):
        price += 1 + b
        slack = max(slack, price - 42 * j)
    assert slack <= 100
    return "".join(prefix) + continue_tail(k, r), [
        price,
        slack,
        max(visits.values(), default=0),
    ]


def certificate(w, K):
    q, M = spaced.heights(w)
    assert w.startswith("01") and "00" not in w and M < 10 and 5 < q < 6
    m, s = len(w), w.count("1")
    levels, _ = singles(w, [3**i for i in range(s + 1)], True, False)
    assert K in levels
    j = levels[0]
    meeting = spaced.lift(w, j, j)
    excess = Q(meeting[-1])
    bits = excess.denominator.bit_length() - excess.numerator.bit_length()
    if excess * 2**bits > 1:
        bits -= 1
    assert excess * 2**bits <= 1 < excess * 2 ** (bits + 1)
    shortcut = 11 + 3 * j + m
    ordinary = 16 + 5 * j + m + s
    assert excess >= 96 * Q(2, 3) ** (5 + 3 * j)
    assert excess >= Q(16, 9) * Q(2 ** (5 + 3 * j + m), 3 ** (2 + 2 * j + s))
    return {
        "word": w,
        "seed": K,
        "levels": levels,
        "m": m,
        "s": s,
        "meeting": meeting,
        "shortcut": shortcut,
        "ordinary": ordinary,
        "bits": bits,
        "rate": [str(Q(bits, shortcut)), str(Q(bits, ordinary))],
    }


def run(times, inputs):
    priced = []
    for K in (15, 21, 32, 55, 96, 189, 256, 512, 1024):
        w, f = uniform(K)
        priced.append(dict(cost=f, **certificate(w, K)))
    records = json.loads(Path(__file__).with_name("_fast.json").read_text())
    empirical = [
        dict(beam=[width, alpha], **certificate(w, K)) for K, width, alpha, w in records
    ]
    return {"potential": table(), "control": priced, "beam": empirical}
