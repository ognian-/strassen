"""Physical slice queries disjoint from all four-box training keys."""

from functools import cache
from itertools import combinations, product
from math import gcd

from ..fortysix.boxes import basis
from .common import past

FRAMES = 1344
DISTINCT = list(combinations(range(7), 3))
PAIRS = [(p, p, r) for p, r in product(range(7), repeat=2) if p != r]
TRIPLES = [(p, p, p) for p in range(7)]
MENU = DISTINCT + PAIRS + TRIPLES
assert len(MENU) == 84
LANES = [[(0, 14)], [(14, 84)], [(14, 35), (35, 77), (77, 84)], [(0, 14)]]


def addresses(lane):
    for lo, hi in LANES[lane]:
        N = (hi - lo) * 2 * FRAMES
        assert gcd(104729, N) == 1
        for i in range(N):
            yield lo * 2 * FRAMES + (104729 * i + 53) % N, False
            if lane == 0 and i >= 192 and (i - 192) % 8 == 0:
                yield (104729 * (i - 192) + 53) % N, True
        if lane == 0:
            for j in range(N - 192, N, 8):
                yield (104729 * j + 53) % N, True


@cache
def frames():
    V = []
    for a in range(1, 15):
        for b in range(1, 15):
            if b in (a, 15 ^ a):
                continue
            for c in range(1, 15):
                if c not in (a, 15 ^ a, b, 15 ^ b, a ^ b, 15 ^ a ^ b):
                    V.append((15, a, b, c))
    assert len(V) == FRAMES
    return V


def physical(z, variant=False):
    code, frame = divmod(z, FRAMES)
    i, h = divmod(code, 2)
    tags = (7, *MENU[i])
    U = frames()[frame]
    S = []
    for j, (u, p) in enumerate(zip(U, tags, strict=True)):
        lift = sum((u << (4 * k)) for k in range(4) if (1 + 2 * p) >> k & 1)
        if j == 2 and h:
            lift ^= sum(
                U[1] << (4 * (k + 1)) for k in range(3) if (7 ^ tags[1]) >> k & 1
            )
        S.append(lift)
    if variant:
        S[3] ^= S[0]
    return S


def hot(rows):
    return len({tuple((u >> (4 * k)) & 15 for u in rows) for k in range(4)}) <= 2


def key(span):
    # The first nibble is a bijection. The all-ones image supplies
    # the fourth column after the other three have been specified.
    return sum((u >> 4) << (12 * i) for u in span for i in range(3) if u % 16 == 1 << i)


def expand(q):
    images = [(1 << j) | ((q >> (12 * j) & 4095) << 4) for j in range(3)]
    return [*images, 65535 ^ images[0] ^ images[1] ^ images[2]]


def product_vector(u):
    v = [(u >> (4 * j)) & 15 for j in range(4)]
    return len(set(v) - {0}) == 1


def direct(S):
    return len(basis([u for u in S if product_vector(u)])) == 16


def old_queries():
    data = past(45, "boxes4")
    T = set(data["singletons"] + data["corrections"])
    for d in range(4):
        for e in combinations(range(64), d):
            v = T.symmetric_difference(e)
            for k in range(3):
                r = [0] * 4
                for z in v:
                    u = ((z >> 2 * k) | (z << (6 - 2 * k))) & 63
                    r[u & 3] ^= 1 << (u >> 2)
                S = basis(r)
                if len(S) != 16:
                    continue
                yield d, r, S
                if not direct(S):
                    break
