"""Twelve-step disclosure from actual ray paths and compulsory single-cell swaps."""

from collections import Counter, defaultdict
from time import perf_counter

from ..fiftyfour._walkmenus import mask
from ..liv_pilot.punctures import (
    balanced,
    cells,
    conjugacy,
    necklace,
    ray_reader,
    reduce_word,
    spatial,
)
from ._motionmenus import dual

BANK3 = [
    [
        20,
        24,
        25,
        50,
        51,
        52,
        53,
        54,
        55,
        56,
        57,
        66,
        67,
        68,
        69,
        70,
        71,
        72,
        73,
        82,
        83,
        84,
        85,
        86,
        87,
        88,
        89,
    ],
    [
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        18,
        19,
        20,
        21,
        22,
        23,
        24,
        25,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        41,
        50,
        53,
        54,
    ],
    [
        1,
        2,
        3,
        4,
        17,
        18,
        19,
        20,
        24,
        33,
        34,
        35,
        36,
        49,
        50,
        51,
        52,
        54,
        65,
        66,
        67,
        68,
        81,
        82,
        83,
        84,
        86,
    ],
]


def bank4():
    # Three sectors and two rotations, plus the next inner cap.
    rows = list(cells(4))
    A = {p: i for i, (p, *_) in enumerate(rows, 1)}
    rot = {i: A[-y, x - y] for i, ((x, y), *_) in enumerate(rows, 1)}
    names = [[i for i, (*_, r, o) in enumerate(rows, 1) if r < 4 and i <= 48]]
    for _ in range(2):
        names.append(sorted(rot[i] for i in names[-1]))
    names.append(
        [i for i, (*_, r, o) in enumerate(rows, 1) if r <= 2 or i in (5, 53, 69)]
    )
    return names


def traces(n):
    read = ray_reader(n, [p for p, *_ in cells(n)])
    groups = defaultdict(list)
    for i, w in enumerate(balanced(n)):
        E = spatial(w)
        groups[tuple(sorted(E))].append((i, read(E), necklace(E)))
    return groups


def hits(rows, U, free):
    found = {}
    for i, w, F in rows:
        restricted = (t for t in w if abs(t) in U)
        key = conjugacy(restricted) if free else reduce_word(restricted)
        target = F if free else i
        if key in found and found[key][0] != target:
            return [found[key][1], i]
        found[key] = (target, i)


def disclosure(groups, bank, free, I):
    assert all(len(U) <= 27 and mask(U) & I == mask(U) for U in bank)
    by = Counter()
    witness = None
    for rows in groups.values():
        for i, U in enumerate(bank):
            if hits(rows, set(U), free) is None:
                by[i] += len(rows)
                break
        else:
            assert free and len(bank) == 3
            if witness is None:
                witness = [hits(rows, set(U), True) for U in bank]
            by[-1] += len(rows)
    return sorted(by.items()), witness


def graph(groups, n, free):
    triple = defaultdict(list)
    for edge, S in dual(n).items():
        for i in S:
            triple[i].append(edge)
    assert all(len(q) == 3 for q in triple.values())
    D = defaultdict(int)
    obligations = set()
    U = set(triple)
    supports = {j: U - {j} for j in U}
    for E, rows in groups.items():
        if len(rows) < 2 or free and len({F for _, _, F in rows}) == 1:
            continue
        edge = set(E)
        compulsory = []
        for j, q in triple.items():
            if (
                q[0] in edge
                and q[1] in edge
                and q[2] in edge
                and hits(rows, supports[j], free)
            ):
                compulsory.append(j)
        if compulsory:
            block = mask(compulsory)
            obligations.add(block)
            for x in compulsory:
                D[x] |= block
    return D, obligations


def saturated(D, cap):
    # Unions of closed neighborhoods. Eligible singletons are then forced.
    A = {0}
    for d in D.values():
        A.update(u | d for u in list(A) if (u | d).bit_count() <= cap)
    U = [(mask(k for k, d in D.items() if not d & ~a), a) for a in A]
    return sorted([(p.bit_count(), p, a) for p, a in U], reverse=True)


def conflict(D, cap):
    U = saturated(D, cap)
    sizes = Counter(p for p, _, _ in U)
    tried = 0
    survivors = 0
    total = 2 * len(D) - 3 * cap
    assert total > 2 * max(sizes)  # all three private sets must be nonempty
    for i, (r, p, a) in enumerate(U):
        if r * 3 < total:
            break
        smaller = [
            (s, t, b)
            for s, t, b in U[i + 1 :]
            if not (a & t or p & b) and 2 * r + s >= total
        ]
        for j, (s, t, b) in enumerate(smaller):
            if r + 2 * s < total:
                break
            for z, u, c in smaller[j + 1 :]:
                if z + s + r < total:
                    break
                tried += 1
                if b & u or t & c or (a & b & c).bit_count() > z + s + r - total:
                    continue
                survivors += 1
    return {
        "neighborhoods": sorted(Counter(x.bit_count() for x in D.values()).items()),
        "singletons": sorted(sizes.items()),
        "tried": tried,
        "survivors": survivors,
    }


def run(times, inputs):
    stamp = perf_counter()
    G = traces(4)
    assert sum(map(len, G.values())) == 34650
    result = {"count_tables": len(G), "based": BANK3, "free": bank4()}
    times["rays"] = perf_counter() - stamp
    I = mask(i for i, (*_, r, o) in enumerate(cells(4), 1) if r < 4)
    for free in [False, True]:
        stamp = perf_counter()
        D, obs = graph(G, 4, free)
        assert mask(D) == I and len(D) == 54
        cert = conflict(D, 27)
        if free:
            assert not cert["survivors"]
        mode = "cyclic" if free else "marked"
        cert["obligations"] = len(obs)
        cert["assignments"] = disclosure(
            G, result["free" if free else "based"], free, I
        )
        if free:
            cert["based_control"] = disclosure(G, BANK3, True, I)
        result[mode] = cert
        times[mode] = perf_counter() - stamp
    return result
