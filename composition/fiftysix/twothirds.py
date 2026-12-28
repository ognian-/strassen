"""Cyclic decks, paired slope-two readings, and legal switches of one tour."""

from collections import Counter
from itertools import combinations

BASE = "ENNDED"
ALT = "NDENED"
DIG = {"E": 1, "N": -1, "D": 0}
VEL = {"E": 1, "N": 1j, "D": -1 - 1j}


def pair(h):
    def make(x):
        return "".join(ALT if j in (0, h - 1, x) else BASE for j in range(3 * h))

    return make(2 * h - 1), make(2 * h)


def jets(w, p=2, q=1):
    n = len(w)
    x = sum(DIG[c] * p**j * q ** (n - 1 - j) for j, c in enumerate(w))
    M = p**n - q**n
    out = []
    for c in w:
        out.append(x)
        x, r = divmod(x * q + M * DIG[c], p)
        assert not r
    assert x == out[0]
    return out


def start(w):
    a = jets(w)
    n = len(w)
    mod = 2**n - 1
    r = [x % mod for x in a]
    c = [int(x < 0) for x in a]
    assert all(0 < u < mod for u in r)
    assert all(DIG[w[i]] == r[i] % 2 + c[i] - 2 * c[(i + 1) % n] for i in range(n))
    return min(i for i in range(1, n + 1) if r[0] == r[i % n])


def deck(a, k):
    b = list(a) * 2
    return Counter(tuple(b[i : i + k]) for i in range(len(a)))


def powers(w):
    v = [VEL[x] for x in w]
    return [
        sum(
            int(a.real) * int(b.real)
            + int(a.imag) * int(b.imag)
            + 1j * (int(a.real) * int(b.imag) - int(a.imag) * int(b.real))
            for a, b in zip(v, v[k:] + v[:k], strict=True)
        )
        for k in range(len(w))
    ]


def check(h):
    u, v = pair(h)
    assert powers(u) == powers(v)
    a, b = jets(u), jets(v)
    assert start(u) == start(v) == 6
    n = len(u)
    checks = []
    for seq, other, target in [
        (a, b, 12 * h - 7),
        (list(zip(u, a, strict=True)), list(zip(v, b, strict=True)), 12 * h - 8),
        (u, v, 12 * h - 8),
    ]:
        assert deck(seq, target - 1) == deck(other, target - 1)
        assert deck(seq, target) != deck(other, target)
        checks.append(target)
    diff = [i for i in range(n) if a[i] != b[i]]
    assert len(diff) == 4
    comparisons = []
    for p, q in [(3, 1), (3, 2), (4, 3), (-3, 2), (1, 2), (-2, 1), (-1, 2)]:
        overlap = sum((Counter(jets(u, p, q)) & Counter(jets(v, p, q))).values())
        if abs(p) > 2 or q > 2:
            assert not overlap
        comparisons.append([p, q, overlap])
    return {"size": n, "thresholds": checks, "marked": diff, "slopes": comparisons}


def shadow(n):
    # Simultaneously check all possible alphabets by the finest allowed colouring.
    count = 0
    L = (2 * n + 2) // 3
    for a, b, c in combinations(range(1, n), 3):
        colours = list(range(n))

        def join(i, j, colours=colours):
            x, y = colours[i % n], colours[j % n]
            if x != y:
                colours[:] = [x if z == y else z for z in colours]

        for j in range(L):
            join(j, j + b)
            join(a + j, c + j)
        w = bytes(colours)
        assert w[:a] + w[c:] + w[b:c] + w[a:b] in w + w
        count += 1
    return count


def run(times, inputs):
    return {
        "words": [check(h) for h in (2, 3, 4, 5, 7, 10)],
        "switches": [[n, shadow(n)] for n in range(4, 21)],
    }
