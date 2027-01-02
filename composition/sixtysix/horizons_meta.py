"""All residues of active slots above a fixed trace and oriented pair."""

from functools import lru_cache
from itertools import combinations, product

from ..sixtyfive import horizons_exact as P
from ._write import emit

MORE = {
    (1, 66): [20, 119, 113, 45, 0, 0, 202, 189, 216, 125, 551, 564, 656, 282, 396, 755],
    (2, 65): [106, 111, 1697, 1469, 3, 224, 71, 186, 51, 491, 237, 7, 50, 587, 580, 84],
    (6, 34): [31, 77, 6, 0, 5, 102, 587, 546, 251, 70, 65, 59, 0, 329, 143, 305],
    (6, 65): [71, 124, 20, 3, 1, 11, 4, 104, 4, 7, 15, 82, 13, 2821, 2776, 2429],
    (8, 41): [77, 32, 30, 591, 553, 7, 5, 0, 2, 200, 39, 65, 51, 330, 2, 255],
    (1, 56): [0, 0, 70, 13, 0, 15, 0, 0, 50, 0, 523, 1, 41, 0, 113, 1373],
    (1, 65): [0, 4, 0, 13, 0, 6, 10, 0, 7, 120, 0, 2, 39, 5, 45, 133],
    (2, 53): [1, 0, 6, 0, 13, 3, 24, 2, 51, 0, 9, 71, 0, 0, 672, 904],
    (2, 63): [4, 0, 0, 0, 70, 15, 1, 51, 0, 0, 34, 3, 530, 17, 130, 1412],
    (6, 56): [0, 1, 63, 88, 1, 0, 0, 0, 0, 242, 0, 73, 0, 20, 48, 204],
    (8, 51): [5, 8, 12, 10, 126, 0, 0, 13, 0, 26, 55, 362, 537, 22, 50, 132],
    (8, 63): [115, 0, 16, 63, 4, 0, 7, 0, 0, 8, 3, 170, 0, 3, 312, 694],
    (6, 66): [44, 78, 124, 273, 186, 2, 7, 153, 39, 587, 381, 734, 224, 226, 851, 854],
}


@lru_cache(None)
def ext():
    a = {}
    for x, y in product(range(64), repeat=2):
        t = 0
        for k in range(3):
            u, v = x >> (2 * k) & 3, y >> (2 * k) & 3
            t ^= (v if u & 1 else 0) ^ ((v << 2) if u & 2 else 0)
        a.setdefault(t, []).append((x << 4, y << 4))
    return a


@lru_cache(None)
def choices(l, r, i, j, z):
    loc = [
        P.local(h, (0, 0))
        for h in range(256)
        if h == i or (not i % 16 or not i // 16) and (not h % 16 or not h // 16)
    ]
    mask = sum(bool(P.trace(1, 0, j, 0) >> (64 + 4 * b) & 1) << b for b in range(4))
    assert mask in ext()
    Z = []
    for u, v in product(range(4), repeat=2):
        if any((u | v) >> t & 1 for t, b in enumerate((l, r)) if b not in (0, 3)):
            continue
        if all(
            P.parity(u & v & sum(1 << a for a, d in enumerate((l, r)) if d == b))
            == int(z // (5**b) % 5 == 3)
            for b in (0, 3)
        ):
            Z.append((u << 10, v << 10))
    return [
        (x | a | c, y | b | d)
        for (a, b), (x, y), (c, d) in product(loc, ext()[mask], Z)
    ]


def mutual(pools):
    # Most obstructions occur at depth two. Stop as soon as one is certified.
    pools = sorted(pools, key=lambda c: len(c[1]))
    for (i, L), (j, R) in combinations(pools, 2):
        if not any(P.orth(u, v) for u in L for v in R):
            return [i, j]
    for (i, L), (j, R), (k, T) in combinations(pools[:6], 3):
        if len(L) * len(R) * len(T) > 200000:
            continue
        if not any(
            P.orth(u, v) and any(P.orth(t, u) and P.orth(t, v) for t in T)
            for u in L
            for v in R
        ):
            return [i, j, k]
    return None


def analyze(entry, counts):
    row = P.verify(entry, counts)
    A, B = row["fixed"]
    l, r = counts[:2]
    allslots = []
    clouds = []
    for n, (s, k, i, j, z, d, _) in enumerate(row["slots"]):
        if not d:
            continue
        V = choices(l, r, i, j, z)
        T = [v for v in V if P.orth(v, A) and P.orth(v, B)]
        assert len(T) >= d and tuple(row["slots"][n][-1][0]) in T
        allslots.append([n, len(V), len(T)])
        clouds.append((n, T))
    row["wide"] = allslots
    row["block"] = mutual(clouds)
    # Replace the previously fixed A by each placement of this same product,
    # keeping B where bought.
    _, _, _s, a, e, z, _t = entry["old"][:7]
    probes = []
    for y in P.options(l, r, a, e, z):
        U = P.local(a, y)
        if not P.orth(U, B) or A == U:
            continue
        v = []
        for n, _, _ in allslots:
            i, j, q = row["slots"][n][2:5]
            v.append(
                (
                    n,
                    [
                        x
                        for x in choices(l, r, i, j, q)
                        if P.orth(x, U) and P.orth(x, B)
                    ],
                )
            )
        stop = next(([n] for n, T in v if not T), None)
        bad = stop or mutual(v)
        probes.append([U, bad])
        if len(probes) == 2:
            break
    row["first"] = probes
    return row


def run():
    data = P.old(65, "horizons_meta")
    P.WINS.update(MORE)
    try:
        table = [
            analyze(entry, c)
            for entry, c in zip(data["studies"], data["counts"], strict=True)
            if tuple(entry["old"][:2]) in P.WINS
        ]
    finally:
        for i in MORE:
            del P.WINS[i]
    print([(x["ledger"], x["block"], len(x["first"])) for x in table], flush=True)
    return table


if __name__ == "__main__":
    emit(run)
