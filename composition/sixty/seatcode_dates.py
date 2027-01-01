"""When and which information will become available to the policy encoder?"""

from functools import cache, reduce
from itertools import combinations, product
from operator import or_

from .seatcode import MASKS, Board, U, V, fits, masks, save, triples


def columns(B, games):
    return tuple(sorted({p for i in games if (p := B.column(i)) is not None}))


def prune(rows):
    maximal = []
    for r in sorted(set(rows), key=lambda q: (-q.bit_count(), q)):
        if not any(r & w == r for w in maximal):
            maximal.append(r)
    return maximal


def one_letter(B, H, e, cols):
    """In every possible game independently choose a maximal unraised set."""
    options = [(1 << len(H)) - 1]
    for h, c in cols:
        E = [
            sum(1 << i for i, t in enumerate(H) if not B.free[h][t] or not t & ~m)
            for m in B.maximum(h, c, e)
        ]
        options = prune(x & y for x in options for y in E)
    return options


def combine(rows, must):
    """All maximal unions by five letters subject to compulsory requests."""

    @cache
    def step(rem, k):
        if not k:
            return [] if rem else [0]
        candidates = (
            rows
            if not rem
            else min(([v for v in rows if v >> j & 1] for j in masks(rem)), key=len)
        )
        return prune(x | y for x in candidates for y in step(rem & ~x, k - 1))

    return step(must, 5)


COMPULSORY = (895, 1407, 1663, 1847, 1879)
TARIFF = (138, 1032, 1216, 448, 264, 140)
CORE = (
    1360,
    1872,
    1616,
    1856,
    1312,
    1288,
    112,
    392,
    840,
    1648,
    808,
    880,
    1840,
    448,
    1160,
    1352,
    1216,
    1608,
    480,
    1248,
    1192,
    1952,
    992,
    400,
)


def possible(B, t, E):
    return [i for i, e in enumerate(E) if fits(B.single(t), e)]


def lower(B):
    six = []
    h = B.active[0]
    assert set(COMPULSORY + (167,)) <= set(B.top[h])
    for E in triples(B):
        assert all(possible(B, t, E) == [0] for t in COMPULSORY)
        if possible(B, 167, E) != [0]:
            six.append(E)
    assert len(six) == 6
    moves = columns(B, range(0, 148, 2))
    assert all(possible(B, t, E) == [1] for E in six for t in TARIFF)
    assert all(
        any(B.free[g][t] and B.free[g][u] and not B.free[g][t | u] for g, _ in moves)
        for t, u in combinations(TARIFF, 2)
    )

    # Receiving only the shortest ABABA stock, or learning second loss is hidden.
    # No other announcements are needed for the negative certificate.
    ababa = columns(B, range(4))
    hidden = columns(B, [i for i in range(148) if i % 4 < 2])
    by_case = []
    for E in six:
        assert E[:2] == (U, V)
        legal = [
            sum(1 << j for j, t in enumerate(CORE) if fits(B.single(t), e)) for e in E
        ]
        menus = []
        for i, e in enumerate(E):
            forced = legal[i] & ~(legal[(i + 1) % 3] | legal[(i + 2) % 3])
            families = []
            for bundle in ababa, hidden:
                rows = prune(v & legal[i] for v in one_letter(B, CORE, e, bundle))
                families.append(combine(rows, forced))
            menus.append(prune(x & y for x, y in product(*families)))
        best = max((u | v | w).bit_count() for u, v, w in product(*menus))
        assert best < len(CORE)
        by_case.append({"third": E[2], "sizes": list(map(len, menus)), "maximum": best})
    return {
        "ababa": COMPULSORY,
        "extra": 167,
        "tariff": TARIFF,
        "core": CORE,
        "cases": by_case,
    }


def packet(B, H, e, cols):
    """Find a five-letter code for given seeds. Extend its rows to all masks."""
    rows = one_letter(B, H, e, cols)

    @cache
    def trace(I, k):
        if not I:
            return ()
        if not k:
            return None
        candidates = min(([x for x in rows if x >> i & 1] for i in masks(I)), key=len)
        for x in candidates:
            out = trace(I & ~x, k - 1)
            if out is not None:
                return (x,) + out
        return None

    witness = trace((1 << len(H)) - 1, 5)
    assert witness
    supports = []
    for x in witness:
        allowed = (1 << len(MASKS)) - 1
        for h, c in cols:
            f = B.free[h]
            val = reduce(or_, (H[i] for i in masks(x) if f[H[i]]), 0)
            bound = next(m for m in B.maximum(h, c, e) if not val & ~m)
            allowed &= sum(1 << t for t in MASKS if not f[t] or not t & ~bound)
        supports.append(allowed)
    return [
        next((i for i, q in enumerate(supports) if q >> t & 1), None) for t in MASKS
    ]


STOCK = (
    [
        1360,
        1872,
        1616,
        1808,
        1296,
        1552,
        1824,
        1856,
        624,
        600,
        1312,
        112,
        584,
        1344,
        104,
        40,
        1056,
        72,
        1392,
        1384,
        840,
        1088,
        1648,
        808,
        1624,
        856,
        872,
        880,
        1840,
        1352,
        1128,
        1608,
        1096,
        1864,
        1832,
        496,
        400,
        464,
        1264,
        240,
        1168,
        1232,
        144,
        208,
    ],
    [
        1800,
        140,
        138,
        1288,
        264,
        1032,
        392,
        448,
        1160,
        1216,
        456,
        1480,
        200,
        1224,
        424,
        168,
        1192,
        1448,
        1992,
        488,
        1256,
        1512,
        1960,
        232,
        1768,
        1000,
    ],
    [160, 192, 480, 1504, 1248, 224, 1952, 1760, 992],
)
TIMING = (
    [
        1360,
        1872,
        1808,
        1296,
        1824,
        624,
        600,
        1312,
        112,
        104,
        40,
        1056,
        72,
        1392,
        1384,
        1648,
        808,
        1624,
        856,
        872,
        880,
        1840,
        1352,
        1128,
        1608,
        1096,
        1832,
        1952,
        1760,
        992,
    ],
    [
        1800,
        140,
        138,
        1288,
        192,
        264,
        1032,
        392,
        448,
        1160,
        1216,
        456,
        1480,
        200,
        1224,
        424,
        168,
        1192,
        1448,
        1992,
        488,
        1256,
        1512,
        1960,
        232,
        1768,
        1000,
        496,
        1264,
        240,
    ],
    [
        1616,
        1552,
        1856,
        160,
        584,
        1344,
        840,
        1088,
        480,
        1504,
        1864,
        1248,
        224,
        400,
        464,
        1168,
        1232,
        144,
        208,
    ],
)


def upper(B, stock):
    E = (U, V, (2, 4, 2, 2, 2, 1 if stock else 2))
    seeds = STOCK if stock else TIMING
    blocks = (
        [columns(B, range(i, i + 4)) for i in range(0, 148, 4)]
        if stock
        else [columns(B, [i for i in range(148) if i // 2 % 2 == r]) for r in (0, 1)]
    )
    bundles = sorted(set(blocks))
    packets = [
        [packet(B, H, e, X) for H, e in zip(seeds, E, strict=True)] for X in bundles
    ]
    first = [
        next(j for j in possible(B, t, E) if all(P[j][t] is not None for P in packets))
        for t in MASKS
    ]
    # The receiver sees the announcement type from the contract and its value
    # from the known game. A letter can have a different meaning for each.
    second = []
    for cols, P in zip(bundles, packets, strict=True):
        suffix = [P[j][t] for t, j in enumerate(first)]
        for j, e in enumerate(E):
            for r in range(5):
                S = [t for t in MASKS if first[t] == j and suffix[t] == r]
                for h, c in cols:
                    z = reduce(or_, (t for t in S if B.free[h][t]), 0)
                    assert B.free[h][z] and (c < 0 or B.tables[c][z] & e[c])
        second.append("".join(map(str, suffix)))
    return {
        "seats": E,
        "first": "".join(map(str, first)),
        "bundle": [bundles.index(X) for X in blocks],
        "suffix": second,
    }


def run():
    B = Board()
    return {"lower": lower(B), "stock": upper(B, True), "timing": upper(B, False)}


if __name__ == "__main__":
    save(run())
