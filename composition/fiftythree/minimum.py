"""Short incoming ones and globally minimal starts for finite synchronized words."""

from fractions import Fraction as Q

from .. import collatz_decision as pilot
from ..collatz_decision import minimum_control, offset, peak, walk, word
from ..collatz_decision import witness as previous
from ..fiftytwo.guard import close, from_bits, verify
from ._ending import advance, ending


def potential(d):
    # Cube of P(d), including the exact values on the three-cycle.
    return {2: Q(64, 3), 5: Q(1728, 9), 4: Q(1000, 9), 6: Q(1000, 3)}.get(
        d, (d + 1) ** 3
    )


def growth():
    result = []
    for d in range(2, 32):
        h = advance(d)
        assert d**3 <= potential(d) <= (d + 1) ** 3
        assert 27 ** (d % 2) * potential(h) >= 3 * potential(d)
        result.append([d, h, str(potential(d))])
    assert 13**3 > 3 * 9**3
    return result


def floor_at(H):
    return 3 ** (H // 3) * (5, 7, 10)[H % 3]


def three_blocks():
    # At H=5, Z=4. Each nonzero return takes three steps and one odd
    # deficit. Thus the same ratios repeat for every Z >= 4.
    assert 14**3 > 3**7
    rows = []
    for start in range(1, 14):
        d = start
        t = 0
        for _ in range(5):
            t += d % 2
            d = advance(d)
        if d:
            assert 2**t * (d + 1) >= 2**4
            x = d
            c = 0
            for _ in range(3):
                c += x % 2
                x = advance(x)
            assert x == d and c == 1
        rows.append([start, t, d])
    return rows


PAD = {1: 12, 2: 18, 5: 20, 10: 42, 20: 73, 50: 208, 100: 437, 512: 2270}


def shorten(k):
    tail, other, q, _, _, _ = close(k)
    W = "01010" + "0110010" + "110" * (k - 1) + tail
    Z = W.count("0")
    H = PAD[k]
    proof = ending(W, H, 128 if k == 512 else 48, 0)
    assert not proof["passed"] and H < 3 * Z - 7
    seq = "1" * H + W
    u = from_bits(seq)
    P = walk(u, len(seq))
    assert u > 3 and word(P) == tuple(map(int, seq))
    exact = peak(word(P))
    assert exact == 94 + Q(4096, 243) * Q(8, 9) ** (k - 1) * (q - 5) < 142
    for d in (1, 2, 3):
        T = walk(u - d, len(seq))
        assert P[-1] == T[-1]
        assert P[H][1] - T[H][1] == (1 if d == 1 else 2)
        assert word(T[H + 5 :]) == tuple(map(int, "1" * (3 * k + 4) + other))
        bad = [
            i
            for i, ((x, j), (y, t)) in enumerate(zip(P, T, strict=True))
            if 3**j * y < 3**t * x
        ]
        assert bad == list(range(H + 6))
    # A direct comparison with the old recipe.
    old = previous(k)
    assert old["initial_ones"] == 3 * Z and Q(old["peak_excess"]) == exact - 94
    return [k, Z, 3 * Z, H, len(seq), str(u), str(exact - 94), proof]


def preimage(delta, H):
    # Use any representative v=64*(2^H m-1). The deficit is
    # invariant under translation by 64*2^H, so six bits suffice.
    scale = delta + 2
    b, j = walk(64 * (scale - 1) - delta, 6)[-1]
    d = 3**j * scale - 1 - b
    assert d > 0 and d * 64 >= delta * 3**j
    t = -j
    for _ in range(H):
        t += d % 2
        d = advance(d)
    return t, d


# Exploratory selection. All acceptance tests below use the word itself.
CHOSEN = (
    "100101111111110101111111110111111111111111111111111101101111111111101111"
    "111011111101110111110111111111110110111111111111111111111110101111111101"
    "111011111111111111111101010111111111111111111111111110111111011111111111"
    "111111101111111111111111001111011111111110111111111111101111101111111010"
    "111111011111111101111111110111111011111111111111101111111111111011110101"
    "111110111111111111111111111011011011110111111111111111110101111111110011"
    "1111101"
)


def example(k, w, c, q):
    H = 5 + 3 * k
    seq = "10100110010" + "110" * k + w
    v = 64 * from_bits("1" * H + c)
    u = v + 17
    N = len(seq)
    x = walk(u, N)
    y = walk(v, N)
    assert word(x) == tuple(map(int, seq)) and word(y) == tuple(
        map(int, "0" * 6 + "1" * H + c)
    )
    assert x[-1] == y[-1]
    bad = [
        i
        for i, ((n, j), (b, t)) in enumerate(zip(x, y, strict=True))
        if 3**j * b < 3**t * n
    ]
    assert bad[-1] == 6 and x[6][1] - y[6][1] == 3
    gap = peak(word(x)) - 70
    assert gap == Q(1024, 81) * Q(8, 9) ** k * (q - 5) > 0
    return {
        "k": k,
        "zeros": c.count("0"),
        "H": H,
        "deadline": N,
        "u": str(u),
        "v": str(v),
        "gap": str(gap),
        "tail": w,
        "other": c,
    }


def minimum():
    k = 202
    w = CHOSEN
    c, q, _ = verify(k, 5 * 3**k - 1, w)
    result = example(k, w, c, q)
    assert Q(result["gap"]) < Q(5, 10**62)
    H = result["H"]
    check = ending(c, H, 128, 6)
    hits = check["passed"]
    assert hits and all(d for t, d in hits)
    limit = max(int(Q(64, 6) * Q(3) ** (t - k) * (d + 1)) for t, d in hits)
    assert limit == 64
    goal = walk(int(result["v"]), result["deadline"])[-1]
    for delta in range(1, limit + 1):
        assert list(preimage(delta, H)) not in hits
        assert walk(int(result["v"]) - delta, result["deadline"])[-1] != goal
    return dict(result, proof=check, limit=limit)


def failed_candidate():
    # This exhibits smaller arrivals. No exclusion outside this list is claimed.
    k = 120
    w, c, q, *_ = close(k)
    result = example(k, w, c, q)
    v, n = int(result["v"]), result["deadline"]
    goal = walk(v, n)[-1]
    smaller = [6, 8, 11, 12, 16]
    for d in smaller:
        assert walk(v - d, n)[-1] == goal
        assert preimage(d, result["H"]) == (k, 6)
    return dict(result, smaller=smaller)


def run(times, inputs):
    return {
        "shortest": [shortest(k) for k in (1, 2, 3, 5, 7, 10)],
        "incoming": pilot.lower(),
        "prefix": pilot.initial_ones(),
        "potential": growth(),
        "three": three_blocks(),
        "old": minimum_control(),
        "small": [shorten(k) for k in PAD],
        "negative": failed_candidate(),
        "minimum": minimum(),
    }


def shortest(k):
    """Shortest leading block for the supplied suffix and its three named histories."""
    W = previous(k)["suffix"]
    cache_sizes = 0
    data = []

    def best(n, s, r):
        nonlocal cache_sizes
        cache_sizes += 1
        if not s:
            return 0
        b = 1 << (n - 1)
        top = -1
        if (r - b) % 3 == 0:
            x = best(n - 1, s - 1, (r - b) // 3 % (3 ** (s - 1)))
            if x >= 0:
                top = 3 * x + b
        if n > s:
            top = max(top, best(n - 1, s, r))
        return top

    for h in range(3 * W.count("0") + 1):
        p = "1" * h + W
        v = offset(map(int, p))
        m = 3 ** p.count("1")
        u = from_bits(p)
        X = walk(u, len(p))
        ok = []
        for d in (1, 2, 3):
            Y = walk(u - d, len(p))
            if X[-1] == Y[-1]:
                a = max(
                    i
                    for i, ((x, j), (y, t)) in enumerate(zip(X, Y, strict=True))
                    if 3**j * y < 3**t * x
                )
                if a == h + 5 and X[a][1] - Y[a][1] == 3:
                    ok.append(d)
        if len(ok) < 3:
            data.append([h, ok, None])
            continue
        r = best(len(p), p.count("1"), v % m)
        delta = (r - v) // m
        assert r == v + delta * m and u > delta >= 3
        assert walk(u - delta, len(p))[-1] == X[-1]
        data.append([h, ok, delta])
        if delta == 3:
            return [k, h, cache_sizes, data]
    raise AssertionError
