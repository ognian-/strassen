"""Receive a universal policy in two parts with physical seating in between."""

import json
from argparse import ArgumentParser
from collections import Counter
from functools import reduce
from itertools import combinations, product
from operator import and_, or_
from pathlib import Path

from ..fiftyseven.rightsets import read

TAGS = (
    "1201012102000001",
    "2201112252010112",
    "2210100373111112",
    "1200100363120001",
    "2200111041011234",
    "0011000673011112",
    "1200000593120223",
    "1200012100010223",
    "0110100433101230",
    "0100111410100001",
    "2200112222000200",
    "0000111011000001",
    "12010006a3121004",
    "22101116a3121234",
    "1200100333100220",
    "1210110483121223",
)
CLIQUE = (
    112,
    140,
    200,
    392,
    600,
    808,
    840,
    992,
    1360,
    1504,
    1616,
    1760,
    1800,
    1840,
    1856,
    1952,
)
SEATS = (0, 8, 64)
MASKS = range(2048)


def masks(w):
    while w:
        b = w & -w
        yield b.bit_length() - 1
        w -= b


def maximal(free):
    return [
        t
        for t in MASKS
        if free[t] and not any(free[t | 1 << j] for j in range(11) if not t >> j & 1)
    ]


class Board:
    """Keep the original root lists. Only the six first-seat tables are compressed."""

    def __init__(self):
        seq = read("walkcellsseats", 60)
        source = read("retirement", 59)["stocks"]
        self.names = []
        active = {}
        self.index = []
        aliases = {tuple(key): label for key, label in seq["records"]}
        for i, r in enumerate(source):
            for j, k in enumerate(("hidden", "told")):
                for q, game in enumerate(r[k]):
                    R = tuple(game["minimal"])
                    self.names.append(R)
                    if i < 6:
                        c = aliases[min(i, 1), j, q]
                        assert not game["seat_full"] and active.get(c, R) == R
                        active[c] = R
                    else:
                        assert game["seat_full"]
                        c = -1
                    self.index.append(c)
        roots = {
            R: [all(t & v != v for v in R) for t in MASKS] for R in set(self.names)
        }
        self.conditions = sorted(R for R in roots if len(maximal(roots[R])) > 1)
        self.free = [roots[R] for R in self.conditions]
        self.top = [maximal(row) for row in self.free]
        self.active = [self.conditions.index(active[i]) for i in range(6)]
        self.open = [v["compressed"] for v in seq["tables"]]
        self.tables = [
            [k[t >> 3] if f[t] else 0 for t in MASKS]
            for k, f in zip(self.open, [self.free[i] for i in self.active], strict=True)
        ]
        self.legs = []
        for c, R in enumerate(self.tables):
            self.legs.append([maximal([bool(v & s) for v in R]) for s in (1, 2, 4)])
        self.served = []
        for key in TAGS:
            top = [M[int(h, 16)] for M, h in zip(self.top, key, strict=True)]
            self.served.append(
                sum(
                    1 << t
                    for t in MASKS
                    if all(
                        not f[t] or not (t & ~m)
                        for f, m in zip(self.free, top, strict=True)
                    )
                )
            )
        self.options = [
            sum(1 << i for i, v in enumerate(self.served) if v >> t & 1) for t in MASKS
        ]
        self.first = [min(masks(v)) for v in self.options]
        self.must = [next(t for t in CLIQUE if v >> t & 1) for v in self.served]
        assert len(set(self.must)) == 16

    def allowed(self, tasks):
        """Return the six permitted seat sets, or None on a full-policy conflict."""
        out = [reduce(or_, (t for t in tasks if f[t]), 0) for f in self.free]
        if any(not f[q] for f, q in zip(self.free, out, strict=True)):
            return None
        return tuple(self.tables[c][out[k]] for c, k in enumerate(self.active))

    def single(self, t):
        return tuple(v[t >> 3] for v in self.open)

    def column(self, i):
        """One of two kinds of tests, or no test, for game i (stock, loss, tariff)."""
        R = self.names[i]
        if R not in self.conditions:
            return None
        return self.conditions.index(R), self.index[i]

    def demands(self):
        return sorted(
            {v for i in range(len(self.names)) if (v := self.column(i)) is not None}
        )

    def maximum(self, h, c, e):
        """All inclusion-maximal unraised sets in a game at the specified seat."""
        return self.top[h] if c < 0 else self.legs[c][e[c].bit_length() - 1]


def fits(row, seat):
    return row is not None and all(x & y for x, y in zip(row, seat, strict=True))


def meet(rows):
    return tuple(reduce(and_, x) for x in zip(*rows, strict=True))


def verify(B, prefix, send, chosen=None):
    """For each leaf test unions, then intersect the seats across a prefix."""
    assert len(send) == len(MASKS) and set(send) == set(range(len(prefix)))
    cells = [[] for _ in prefix]
    for t, i in enumerate(send):
        cells[i].append(t)
    rows = [B.allowed(h) for h in cells]
    assert all(v is not None and all(v) for v in rows)
    groups = [
        [i for i, j in enumerate(prefix) if j == a] for a in range(max(prefix) + 1)
    ]
    permitted = [meet([rows[j] for j in g]) for g in groups]
    if chosen is None:
        chosen = [tuple(x & -x for x in v) for v in permitted]
    assert all(
        fits(v, e) and set(e) <= {1, 2, 4}
        for v, e in zip(permitted, chosen, strict=True)
    )
    return {
        "groups": groups,
        "seats": chosen,
        "leaf_sets": rows,
        "counts": list(map(len, cells)),
        "send_hex": "".join(f"{i:02x}" for i in send),
        "worst": max(map(len, groups)),
    }


def old(B):
    first = B.first
    moves = [(t, j) for a, j in [(264, 9), (776, 15)] for t in range(a, a + 8)]
    new = first.copy()
    for t, j in moves:
        assert first[t] == 8 and B.options[t] >> j & 1
        new[t] = j

    def check(groups, send):
        return verify(
            B,
            [next(j for j, g in enumerate(groups) if i in g) for i in range(16)],
            send,
        )

    published = check(
        ((2, 3, 6, 12), (8, 13, 14), (0, 5, 7), (1, 10), (4, 9, 11, 15)), first
    )
    flexible = check(
        ((2, 3, 6, 8, 12), (0, 5, 7, 14), (1, 10), (4, 9, 11, 13, 15)), new
    )

    def unchanged(H):
        x = meet([B.single(t) for t in H])
        assert B.allowed(H) == x
        return x

    advertised = [unchanged(list(masks(v))) for v in B.served]
    anchors = (0, 1, 2, 4, 8)
    buckets = {a: [] for a in anchors}
    for i, x in enumerate(advertised):
        (a,) = [j for j in anchors if fits(x, advertised[j])]
        buckets[a].append(i)
    assert all(all(meet([advertised[j] for j in g])) for g in buckets.values())
    fixed = [unchanged([t for t in MASKS if first[t] == i]) for i in range(16)]
    assert all(not fits(fixed[i], fixed[j]) for i, j in combinations(anchors, 2))
    splits = (
        ((0, 5, 7), (1, 10, 15), (2, 3, 6), (4, 9, 11), (8, 13, 14), (12,)),
        ((0, 5), (1, 7), (2, 3), (4, 9), (6, 12), (8, 14), (10, 13), (11, 15)),
    )
    for split in splits:
        assert sorted(i for g in split for i in g) == list(range(16))
        assert all(all(meet([fixed[i] for i in g])) for g in split)

    must = [[t for t in MASKS if B.options[t] == 1 << i] for i in range(16)]
    sig = [unchanged(H) for H in must]
    rivals = (2, 3, 6, 8, 12)
    assert list(masks(B.options[160])) == [0, 7]
    rivals160 = []
    for j in (0, 7):
        a = unchanged(must[j] + [160])
        rivals160.append(a)
        trio = [a, sig[10], sig[11]]
        assert all(not fits(x, y) for x, y in combinations(trio, 2))
        assert not any(fits(x, sig[i]) for x in trio for i in rivals)
    for t, _ in moves:
        assert not fits(unchanged(must[8] + [t]), sig[12])

    # Three-request separation, repeated for every moved mask and valid jointly.
    moved = [t for t, _ in moves]
    h = B.active[4]
    assert B.allowed([32, 128]) == (2, 7, 2, 7, 2, 7)
    assert B.single(32) == B.single(128) == (7,) * 6
    assert unchanged(moved) == (6, 6, 6, 6, 4, 4)
    assert all(
        B.free[h][t] and B.free[h][x] and not B.free[h][x | t]
        for t in moved
        for x in (32, 128)
    )
    assert all(B.single(t)[4] == 4 for t in moved)
    return {
        "published": published,
        "flexible": flexible,
        "further_splits": splits,
        "changed": moves,
        "forced_sets": sig,
        "receivers_160": rivals160,
        "fourth": rivals,
        "anchors": anchors,
        "advertised_groups": list(buckets.values()),
        "strict_timing": [[32, 128], moved],
    }


U = (2,) * 6
V = (4,) * 6
ANCHORS = (784, 136, 1440)
BOX_A = (U, V, (3, 4, 2, 6, 7, 7))
BOX_B = (U, (4, 4, 4, 4, 7, 7), (4, 4, 2, 6, 7, 7))
EIGHT = (160, 112, 1552, 600, 1360, 840, 808, 1312)
EIGHTEEN = (
    1504,
    1032,
    138,
    1760,
    1216,
    104,
    448,
    140,
    600,
    392,
    1840,
    1616,
    992,
    1952,
    808,
    840,
    1360,
    1856,
)
CHAIN = (
    104,
    138,
    1032,
    264,
    1160,
    1224,
    1288,
    1352,
    464,
    624,
    1216,
    1192,
    160,
    168,
    448,
    400,
    1056,
)
CHAIN4 = (
    104,
    138,
    1032,
    1160,
    1224,
    1288,
    1352,
    464,
    624,
    1216,
    1192,
    1248,
    1312,
    400,
    448,
    168,
    1056,
    1296,
    1344,
    1552,
    1608,
    1168,
    1824,
)


def triples(B):
    """Exactly three prefixes force one seat tuple for each of three witnesses."""
    anchors = list(map(B.single, ANCHORS))
    assert all(not fits(x, y) for x, y in combinations(anchors, 2))
    signatures = sorted({B.single(t) for t in MASKS})
    lists = [[] for _ in ANCHORS]
    for w in product((1, 2, 4), repeat=6):
        for j, r in enumerate(anchors):
            if fits(w, r):
                covered = sum(1 << i for i, s in enumerate(signatures) if fits(s, w))
                lists[j].append((w, covered))
    full = (1 << len(signatures)) - 1
    return [
        (u, v, t) for (u, a), (v, b), (t, c) in product(*lists) if a | b | c == full
    ]


def loose(B, H):
    """Check possible common policy and common first seat on *alternative* dates."""
    return B.allowed(H) is not None and any(
        fits(meet([B.single(t) for t in H]), e) for e in BOX_B
    )


def force(B, order, check):
    tags = [[t] for t in CLIQUE]
    trace = []
    for t in order:
        labels = [i for i, H in enumerate(tags) if check(B, [*H, t])]
        if not labels:
            assert t == order[-1]
            return tags, [*trace, (t, None)]
        (i,) = labels
        trace.append((t, i))
        tags[i].append(t)
    return tags, trace


def lower(B):
    Q = triples(B)
    cases = Counter()
    for triple in Q:
        a = triple[2][0] != 4
        box = BOX_A if a else BOX_B
        assert all(fits(e, s) for e, s in zip(triple, box, strict=True))
        cases["A" if a else "B"] += 1
    for t, u in combinations(EIGHTEEN, 2):
        assert B.allowed([t, u]) is None or not any(
            fits(meet([B.single(t), B.single(u)]), w) for w in BOX_A
        )
    for t in EIGHT:
        assert [i for i, w in enumerate(BOX_B) if fits(B.single(t), w)] == [0]
    assert all(B.allowed([t, u]) is None for t, u in combinations(EIGHT, 2))
    _tags, trace = force(B, CHAIN, loose)
    assert trace[-1][1] is None
    return {
        "cases": dict(cases),
        "boxes": [BOX_A, BOX_B],
        "eighteen": EIGHTEEN,
        "eight": EIGHT,
        "forced": trace,
    }


def split(B):
    """The other two-bit prefix option. Every group must be of size four."""
    cells, trace = force(B, CHAIN4, lambda B, H: B.allowed(H) is not None)
    assert trace[-1][1] is not None
    signatures = [meet([B.single(t) for t in H]) for H in cells]
    tests = []
    for t in (160, 1808, 856):
        P = [i for i, H in enumerate(cells) if B.allowed(H + [t]) is not None]
        tests.append((t, sum(1 << j for j in P)))
    candidates = [[] for _ in range(16)]
    for g in combinations(range(16), 4):
        row = meet([signatures[j] for j in g])
        if all(row):
            candidates[g[0]].append((sum(1 << j for j in g), row))

    def parts(left):
        if not left:
            yield []
        else:
            for g, row in candidates[next(masks(left))]:
                if g & left == g:
                    for R in parts(left ^ g):
                        yield [(g, row), *R]

    def conflict(G):
        held = [w for g, w in G]
        while True:
            changed = False
            for t, p in tests:
                possible = [
                    i
                    for i, (g, w) in enumerate(G)
                    if g & p and fits(held[i], B.single(t))
                ]
                if not possible:
                    return t
                if len(possible) == 1:
                    i = possible[0]
                    q = meet([held[i], B.single(t)])
                    if q != held[i]:
                        held[i] = q
                        changed = True
            assert changed

    counts = Counter(conflict(g) for g in parts(65535))
    return {
        "forced": trace,
        "tests": [(t, list(masks(m))) for t, m in tests],
        "failed": sorted(counts.items()),
        "partitions": sum(counts.values()),
    }


# Seeds of committed leaves. Complete each in the declared seats by the first
# maximal unraised set containing the union of its unraised seeds in each game.
TRIALS = [
    (
        (U, V, (4, 4, 2, 4, 1, 1)),
        [0, 1, 1, 1, 0, 0, 0, 0, 0, 2, 0, 2, 1, 0, 1, 2, 1],
        [
            [40, 104, 1384, 1352, 1128, 1096, 112, 1392],
            [424, 488, 140, 1000],
            [1160, 200, 138, 1224, 1480, 1256, 1512, 232, 1264, 240],
            [264, 392, 456],
            [72, 1608, 1624, 624, 1648, 600],
            [808, 872, 880],
            [584, 856, 840],
            [160, 480, 224, 992],
            [1360, 1808, 1872, 1296],
            [1504, 496, 144, 400, 464, 208],
            [1616, 1552, 1168, 1232],
            [192, 1248, 1760, 1216, 1768],
            [1800, 1288, 1032],
            [1824, 1312, 1056, 1832, 1840],
            [1856, 1088, 1344, 1864, 1992],
            [1952, 168, 1448, 1960, 1192],
            [448],
        ],
    ),
    (
        (U, V, (2, 4, 2, 2, 2, 2)),
        [0, 1, 1, 1, 0, 0, 2, 2, 0, 2, 2, 2, 1, 0, 0, 2, 1, 1],
        [
            [40, 104, 1384, 1352, 1128, 1096, 112, 1392],
            [1768, 140],
            [1216, 1512, 200, 1224, 1480, 232, 1264, 240],
            [264, 1448, 392, 424, 1960],
            [584, 72, 1608, 1624, 624, 1648, 600],
            [808, 856, 872, 880],
            [840],
            [992],
            [1360, 1808, 1872, 1296],
            [160, 480, 1504, 224, 496, 400, 464, 144, 208],
            [1616, 1552, 1168, 1232],
            [1248, 1760],
            [1800, 1288, 1992, 1032],
            [1824, 1312, 1056, 1832, 1840],
            [1856, 1088, 1344, 1864],
            [1952],
            [1160, 1192, 138, 1256, 168],
            [192, 448, 488, 456, 1000],
        ],
    ),
]


def upper(B, seats, prefix, seeds):
    send = [-1] * len(MASKS)
    for i, (j, H) in enumerate(zip(prefix, seeds, strict=True)):
        assert fits(B.allowed(H), seats[j])
        constraints = []
        for h, c in B.demands():
            f = B.free[h]
            val = reduce(or_, (t for t in H if f[t]), 0)
            bound = next(m for m in B.maximum(h, c, seats[j]) if not val & ~m)
            constraints.append((f, bound))
        for t in MASKS:
            if send[t] < 0 and all(not f[t] or not t & ~m for f, m in constraints):
                send[t] = i
    return verify(B, prefix, send, seats)


def run():
    B = Board()
    assert len(B.names) == 148 and B.allowed([144, 640])
    assert all(B.allowed([x, y]) is None for x, y in combinations(CLIQUE, 2))
    return {
        "tags": TAGS,
        "clique": CLIQUE,
        "games": len(B.names),
        "masks": len(MASKS),
        "active": B.active,
        "old": old(B),
        "lower": lower(B),
        "split": split(B),
        "certificates": [upper(B, *trial) for trial in TRIALS],
    }


def save(data):
    parser = ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parsed = parser.parse_args()
    parsed.out.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    save(run())
