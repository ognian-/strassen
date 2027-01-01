"""Reconstruct every assigned product and all four ordered contacts independently."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product

from ..fiftynine.addressjets import old
from ..sixtyone.horizons_meta import target
from ._write import emit

WINS = {
    (1, 55): [2, 630, 1130, 70, 4, 686, 484, 169, 1, 202, 40, 119, 17, 803, 793, 101],
    (1, 69): [24, 2, 233, 387, 0, 55, 56, 70, 103, 2, 180, 161, 59, 247, 208, 196],
    (2, 51): [62, 49, 69, 41, 68, 2, 332, 64, 0, 29, 95, 42, 631, 306, 644, 861],
    (2, 57): [18, 38, 230, 450, 3, 41, 194, 207, 27, 0, 89, 40, 3, 30, 44, 43],
    (3, 26): [2, 359, 294, 1, 414, 338, 60, 0, 65, 190, 66, 101, 0, 3452, 4174, 151],
    (3, 42): [2, 294, 439, 10, 13, 92, 3475, 1, 332, 358, 8, 447, 10, 9058, 2291, 5994],
    (6, 12): [1, 34, 61, 61, 104, 34, 27, 25, 23, 15, 407, 293, 60, 678, 420, 22],
    (6, 55): [54, 1353, 498, 35, 0, 443, 583, 31, 40, 58, 148, 190, 342, 47, 584, 711],
    (6, 69): [21, 103, 4, 271, 2, 60, 16, 221, 133, 38, 184, 178, 56, 228, 264, 371],
    (6, 82): [0, 1, 24, 5, 7, 220, 133, 338, 234, 0, 2, 45, 45, 2346, 678, 817],
    (8, 19): [141, 16, 6, 0, 87, 36, 18, 10, 48, 24, 15, 645, 449, 658, 1712, 4],
    (8, 57): [52, 72, 59, 24, 3, 5, 154, 47, 59, 71, 193, 7, 2, 65, 218, 368],
    (8, 65): [49, 20, 1472, 1472, 4, 8, 175, 25, 225, 512, 404, 6, 135, 366, 710, 559],
    (8, 90): [0, 1, 211, 2, 33, 46, 82, 91, 90, 376, 438, 7, 8, 1608, 2453, 2272],
}
VALUES = (0, 1, 2, 3, 9)
WIDTH = (0, 1, 1, 1, 2)
CENTER = ((0, 0), (1, 0), (0, 1), (1, 1), (1, 2))
EXTERIOR = [
    (u, v | (w << (2 * WIDTH[i])), WIDTH[i] + WIDTH[j])
    for i, u in enumerate(VALUES)
    for v in range(1 << (2 * WIDTH[i]))
    for j, w in enumerate(VALUES)
    if WIDTH[i] + WIDTH[j] <= 3
]


def trace(s, i, j, z):
    x = 1 << (95 + s)
    for h, k in product(range(4), repeat=2):
        if i >> h & i >> (4 + k) & 1:
            x ^= s << (4 * (4 * h + k))
    u, v, m = EXTERIOR[j]
    for h, b in product(range(m), range(4)):
        if u >> (2 * h + b // 2) & v >> (2 * h + b % 2) & 1:
            x ^= s << (64 + 4 * b)
    for b in range(4):
        if z % 5 == 3:
            x ^= (s & ((1 << b) | (1 << (b ^ 3)))) << (80 + 4 * b)
        z //= 5
    return x


def parity(x):
    return x.bit_count() & 1


def dual(cols):
    n = len(cols)
    y = [sum(parity(x & m) << j for j, m in enumerate(cols)) for x in range(1 << n)]
    if len(set(y)) == 1 << n:
        return tuple(y.index(1 << j) for j in range(n))


@lru_cache(None)
def images(m, w, u, v):
    out = []

    def act(a, C):
        return sum(
            parity(
                sum(((a >> (i * w + k)) & 1) * ((c >> j) & 1) for i, c in enumerate(C))
                % 2
            )
            << (w * j + k)
            for j, k in product(range(m), range(w))
        )

    for M in permutations(range(1, 1 << m), m):
        K = dual(M)
        if K:
            a, b = act(u, M), act(v, K)
            assert parity(a & b) == parity(u & v)
            out.append((a, b))
    return list(dict.fromkeys(out))


def options(l, r, i, j, z):
    Y = images(3, 2, *EXTERIOR[j][:2])
    a, b = 0, 0
    for p in (0, 3):
        x, y = CENTER[(z // (5**p)) % 5]
        shift = int(p == r and l != r)
        a |= x << shift
        b |= y << shift
    Z = images(2, 1, a, b) if l == r and l in (0, 3) else [(a, b)]
    return [(u | (x << 6), v | (y << 6)) for (u, v), (x, y) in product(Y, Z)]


def local(i, pair):
    u, v = pair
    return (u << 4) ^ (i & 15) ^ ((i & 1) << 2), (v << 4) ^ (i >> 4)


def orth(a, b):
    return not (parity(a[0] & b[1]) or parity(b[0] & a[1]))


def unpack(hexstream, n):
    x = int.from_bytes(bytes.fromhex(hexstream[8 * n : 8 * n + 8]), "little")
    return [x % 256, x // 256 % 256, x // 65536]


def verify(entry, counts):
    l, r, *rest = counts
    b, g, s, a, e, z, t = entry["old"][:7]
    h, j, c, y0, y1, z0, z1 = entry["pair"]
    assert rest[15:] == [s, a, e, z]
    x0 = options(l, r, a, e, z)[0]
    x1 = (y0 | (z0 << 6), y1 | (z1 << 6))
    assert x1 in options(l, r, h, j, c)
    A, B = local(a, x0), local(h, x1)
    assert orth(A, B)
    full = target(3, [int(l == i) + int(r == i) for i in range(4)], 3, rest[:15])
    need = full ^ trace(s, a, e, z) ^ trace(t, h, j, c)
    assert need == entry["goal"]
    picks = iter(WINS[b, g])
    freq = Counter([s, t])
    slots = []
    clouds = []
    for label, m, packed in entry["stock"]:
        for _ in range(m):
            k = next(picks)
            assert k * 8 < len(packed)
            i, j, q = unpack(packed, k)
            need ^= trace(label, i, j, q)
            freq[label] += 1
            X = []
            if parity(label & 9):
                for pair in options(l, r, i, j, q):
                    w = local(i, pair)
                    if orth(w, A) and orth(w, B):
                        X.append(w)
                assert X
                clouds.append((len(slots), X))
            slots.append([label, k, i, j, q, len(X), X[:1]])
    assert not need and [freq[i] for i in range(1, 16)] == rest[:15]
    # Do these particular choices permit even two more slots simultaneously?
    gaps = [
        [i, j]
        for (i, P), (j, T) in combinations(clouds, 2)
        if not any(orth(u, v) for u in P for v in T)
    ]
    return {"ledger": [b, g], "fixed": [A, B], "slots": slots, "mutual": gaps}


def run():
    data = old(65, "horizons_meta")
    out = [
        verify(entry, counts)
        for entry, counts in zip(data["studies"], data["counts"], strict=True)
        if tuple(entry["old"][:2]) in WINS
    ]
    assert len(out) == len(WINS)
    print([len(r["mutual"]) for r in out], flush=True)
    return out


if __name__ == "__main__":
    emit(run)
