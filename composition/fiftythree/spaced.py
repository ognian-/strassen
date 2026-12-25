"""Smallest-start guard, with isolated zeros and a uniform incoming bound."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache

from ..collatz_decision import offset, peak, walk, word
from ..fiftytwo.guard import from_bits, move
from .minimum import potential, preimage

BOTTOM = 6
SCALE = 10**8
LO = (13 * 3**BOTTOM + 9) // 10 - 1
HI = 42 * 3**BOTTOM // 5 - 1


def heights(w):
    u = hi = 1
    den = 1
    for b in map(int, w[::-1]):
        u = 2 * u + b * den
        den *= 3**b
        hi = max(3**b * hi, u)
    return Q(u, den), Q(hi, den)


def follow(k, r, w):
    c = []
    for b in map(int, w):
        (k, r), bit = move(k, r, b)
        assert k >= 0 and r >= 0
        c.append(str(bit))
    assert k == r == 0
    return "".join(c)


@cache
def base():
    """Find one witness per integer. Only the replay is needed in the proof."""
    A = [3**j for j in range(BOTTOM + 2)]
    pool = [(0, 0, 1, SCALE, "")]
    best = {(0, 0, 1): SCALE}
    needed = set(range(LO, HI + 1))
    found = {}
    progress = []
    for _ in range(55):
        pending = []
        for k, r, free, q, w in pool:
            if q != best[k, r, free]:
                continue
            for b in (1, 0) if free else (1,):
                y = (2 * q + SCALE + 2) // 3 if b else 2 * q
                if y >= 10 * SCALE:
                    continue
                for c in (0, 1):
                    j = k + b - c
                    if j < 0 or j > BOTTOM + 1:
                        continue
                    a = 2 * r - c + b * A[k]
                    if a < 0 or (c and a % 3):
                        continue
                    if c:
                        a //= 3
                    if y >= best.get((j, a, b), 10 * SCALE):
                        continue
                    best[j, a, b] = y
                    t = str(b) + w
                    pending.append((j, a, b, y, t))
                    if (
                        j == BOTTOM
                        and a in needed
                        and 100 * A[j] * y
                        <= SCALE * (111 * A[j] + 119 * (a + 1 - A[j]))
                    ):
                        needed.remove(a)
                        found[a] = t
        pool = pending
        progress.append(len(needed))
        if not needed:
            break
    assert not needed
    for r in range(LO, HI + 1):
        w = found[r]
        h = Q(r + 1, A[BOTTOM]) - 1
        q, maximum = heights(w)
        assert Q(3, 10) <= h <= Q(37, 5)
        assert "00" not in w and maximum < 10 and 100 * q <= 111 + 119 * h
        follow(BOTTOM, r, w)
    return found, progress


def choose(k, r):
    A = 3**k
    u = r + 1 - A
    if r % 2:
        first = 10 * u <= 49 * A
    elif 5 * u < 7 * A:
        first = True
    elif 10 * u > 21 * A:
        first = False
    else:
        first = (r & -r) > ((A - 1) & -(A - 1))
    return "1" if first else "01"


def route(K):
    """Emit the long tail and count all changes in the potential."""
    assert K > BOTTOM
    k = K
    r = 5 * 3**K - 1
    bits = []
    drops = Counter()
    while k > BOTTOM:
        j = k
        u = Q(r + 1, 3**k) - 1
        odd = False
        for b in map(int, choose(k, r)):
            odd |= bool(r % 2)
            (k, r), _ = move(k, r, b)
            bits.append(str(b))
            assert Q(6, 5) <= Q(r + 1, 3**k) <= Q(42, 5)
        v = Q(r + 1, 3**k) - 1
        assert Q(3, 10) <= v <= Q(37, 5)
        ratio = Q(153, 100) ** (k - j) * max(Q(63, 20), v) / max(Q(63, 20), u)
        assert ratio <= (Q(199, 200) if odd else 1)
        if odd:
            drops[j] += 1
    assert k == BOTTOM
    w = "".join(bits) + base()[0][r]
    assert w.startswith("0") and "00" not in w
    q, top = heights(w)
    assert 5 < q < 6 and top < 10
    c = follow(K, 5 * 3**K - 1, w)
    assert q - 5 == (heights(c)[0] - 1) / 3**K
    if K >= 14:
        n = K // 2
        assert w[:n].count("0") >= n // 9
        assert q - 5 <= 4 * (Q(7, 8) ** (n // 9) + Q(9 * n, 3 ** (K - n)))
    return w, r, q, top, drops


def accepting(w, K):
    # Artificial reference -5. Its affine terminal numerator must agree
    # with that of the artificial candidate -1 at the required weight.
    m = len(w)
    M = 1 << m
    s = w.count("1")
    B = offset(map(int, w)) - 5 * 3**s
    x = from_bits(w)
    assert (3**s * (x + 5) + B) % M == 0
    result = []
    u = x + 5
    for j in range(K + 1):
        y = (u - 1) % M
        z = y
        t = 0
        for _ in range(m):
            if z & 1:
                z = 3 * z + 1
                t += 1
            z >>= 1
        if t == s - j and M * z == 3**t * (y + 1) + B:
            result.append(j)
        u = 3 * u % M
    assert result and result[-1] == K and min(result) > 0
    return result


def lift(w, k, j):
    # The larger seeded lag k also has a minimum given by the least
    # accepted j. In the actual sharpness family we take k=j.
    c = follow(k, 5 * 3**k - 1, w)
    H = 5 + 3 * k
    seq = "10100110010" + "110" * k + w
    N = len(seq)
    v = 64 * from_bits("1" * H + c)
    u = v + 17
    least = v - 64 * ((1 << (k - j)) - 1)
    assert 0 < least <= v
    X = walk(u, N)
    Y = walk(least, N)
    assert word(X) == tuple(map(int, seq))
    expected = "0" * (6 + k - j) + "1" * (H - k + j) + follow(j, 5 * 3**j - 1, w)
    assert X[-1] == Y[-1] and word(Y) == tuple(map(int, expected))
    neg = [
        i
        for i, ((x, m), (y, n)) in enumerate(zip(X, Y, strict=True))
        if 3 ** max(0, m - n) * y < 3 ** max(0, n - m) * x
    ]
    i = neg[-1]
    lag = X[i][1] - Y[i][1]
    assert (i, lag) == (6, 3) if j == k else lag in (1, 2)
    gap = peak(word(X)) - 70
    assert gap == Q(1024, 81) * Q(8, 9) ** k * (heights(w)[0] - 5) > 0
    return [N, str(u), str(least), i, lag, str(gap)]


def certificate(k):
    w, r, q, top, drops = route(k)
    group = accepting(w, k)
    j = group[0]
    assert q - 5 >= Q(1, 3**j)
    return {
        "k": k,
        "base": r,
        "W": w,
        "height": str(q),
        "peak": str(top),
        "changes": sum(drops.values()),
        "per_level": max(drops.values()),
        "levels": group,
        "minimum": lift(w, j, j),
        "original": lift(w, k, j),
    }


def first_five():
    result = []
    assert 3**5 > 6**3
    for delta in range(1, 65):
        t, d = preimage(delta, 5)
        if d:
            assert Q(27) ** t * potential(d) > 6**3
        result.append([delta, t, d])
    return result


def fractions():
    # Exact endpoint estimates used in the two allowed moves.
    lo, hi, cost, margin = Q(3, 10), Q(37, 5), Q(63, 20), Q(49, 10)
    pivot = Q(153, 100)
    noise = Q(2, 1000)
    upper = Q(119, 100)
    flat = Q(111, 100)
    assert upper * hi + flat < 10 and upper * 4 + flat < 6
    assert (flat - 1) >= 3 * upper / 3**7
    assert upper * (1 - Q(1, 3**7)) >= flat
    assert Q(9, 4) / 3**7 < noise
    assert Q(7, 5) * Q(3, 2) == Q(21, 10) and Q(21, 10) * Q(3, 2) == cost
    assert Q(3, 4) * (Q(7, 5) - 1) == lo
    assert Q(3, 2) * margin + noise < hi
    tests = [
        pivot * cost / margin,
        pivot * (Q(3, 4) * (hi - 1) + noise) / hi,
        (Q(3, 2) + noise / lo) / pivot,
        1 / pivot,
    ]
    assert max(tests) < Q(199, 200)
    assert hi * (Q(199, 200)) ** 200 < cost
    assert Q(3, 2) ** 9 / 5 > hi
    return list(map(str, tests))


def run(times, inputs):
    w, sizes = base()
    return {
        "first": first_five(),
        "ratios": fractions(),
        "interval": [LO, HI],
        "counts": sizes,
        "words": [w[r] for r in range(LO, HI + 1)],
        "examples": [
            certificate(k)
            for k in (7, 8, 11, 13, 18, 42, 59, 94, 128, 202, 256, 512, 1024)
        ],
    }
