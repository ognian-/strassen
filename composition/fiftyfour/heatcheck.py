"""Direct price replay of every fee vertex. All arithmetic after scaling is integral."""

from collections import Counter
from fractions import Fraction
from math import lcm

from ..fortyseven.common import get
from ._warmfees import bounds, height, vertices
from ._warmplans import source
from .feeplanes import families


def direct(game, word, P):
    states, bit, _ = game[0]
    scale = lcm(*(x.denominator for x in P))
    r, w, p = (int(x * scale) for x in P)
    it = iter(word)
    events = Counter()

    def terminal(S, i):
        return any(all(B >> j & 1 for j in S) for B in game[i][2])

    def read(S, i, d, due, used, warm, cert):
        code = next(it)
        if i == 2 and (terminal(S, 2) or terminal(S, 3)):
            assert code == -2
            return max(read(S, j, d, due, used, warm, cert) for j in (0, 1))
        if i != 2 and terminal(S, i):
            assert not code
            return 0
        assert code > 0 and d > 0
        x, k = divmod(code, 4)
        J = {}
        mask = bit >> 1
        for z in S:
            mask |= states[z] ^ states[S[0]]
            J.setdefault((states[z] & x).bit_count(), []).append(z)
        assert not x & ~mask and len(J) > 1
        reset = bool(used & x)
        assert not reset or d <= 2
        n = sum(1 << j for j in range(2) if x & (bit >> j))
        fresh = (n | k) & ~warm
        renewal = (n | k) & warm & ~cert if reset else 0
        waiver = int(due == d and not n & 2)
        release = int(bool(n) and not k)
        preload = (fresh & k & ~n).bit_count()
        events[0] += renewal.bit_count()
        events[1] += waiver + release + preload
        events[2] |= (release + 2 * waiver + 4 * bool(preload)) << (3 if i != 2 else 0)
        charge = scale * (
            x.bit_count() + bool(n | k) + fresh.bit_count() + renewal.bit_count()
        )
        charge += r * release + w * waiver + p * preload
        c = k & (warm & ~cert if reset else cert)
        quota = max(0, due - int(bool(n & 2)) - waiver)
        return charge + max(
            read(J[j], i, d - 1, quota, x if reset else used | x, k, c)
            for j in sorted(J)
        )

    H = read(list(range(len(states))), 2, 4, 3, 0, 1, 0)
    assert next(it, None) is None
    return Fraction(H, scale), [events[i] for i in range(3)]


def run(times, inputs):
    T = families(inputs)
    D = get("feeplanes", inputs)["regions"]
    game, _ = source()
    totals = []
    for k, L in T.items():
        use = Counter()
        for a, u, c, B, word in L:
            for P in vertices(bounds(B)):
                h, Q = direct(game, word, P)
                assert h == height(B, P) <= 18 and Q == [a, u, c]
                use["vertices"] += 1
                use["tight"] += h == 18
        assert use["vertices"] == D[k]["tested"]
        for m, e, j, U, p, I, best, row in D[k]["strict"]:
            for P in [tuple(map(Fraction, p))] + ([tuple(I)] if I is not None else []):
                a, u, c, B, word = L[j]
                assert (
                    direct(game, word, P) == (height(B, P), [a, u, c])
                    and height(B, P) <= 18
                )
                use["strict"] += 1
        totals.append([k, sorted(use.items())])
    return totals
