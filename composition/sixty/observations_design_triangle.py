"""Private rematching costs after adding one genuine parent on three triangles."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyseven.choicesbase import past

LINES = ("cd", "be", "af", "ce", "cf", "ef", "abc", "ade", "bdf")
BASE = (3, 12, 9, 18, 10, 33)
LETTERS = [a for a in range(64) if a.bit_count() == 2]
WORDS = [a for a in range(64) if a.bit_count() == 3]
ASKS = [sum(1 << (ord(x) - 97) for x in t) for t in LINES]
ANS = {
    p: sum(1 << j for j, v in enumerate(ASKS) if (v & ~p).bit_count() >= 2)
    for p in LETTERS + WORDS
}


def prepare():
    match = {}
    tag = {}
    for i, p in enumerate(BASE):
        exclusive = ANS[p] & ~ANS[BASE[i ^ 1]]
        cells = [j for j in range(9) if exclusive >> j & 1]
        assert len(cells) == 3
        # The second type has two compulsory spokes and a third
        # request attainable with either of them.
        for q in LETTERS + WORDS:
            match[p, q] = sum(
                1 << k for k, j in enumerate(cells[: 3 - i % 2]) if ANS[q] >> j & 1
            )
        full = {ANS[q] & exclusive for q in WORDS if p & q == p}
        maximal = {m for m in full if all(x & m != m or x == m for x in full)}
        if i % 2:
            assert maximal == {(1 << cells[2]) | (1 << a) for a in cells[:2]}
        else:
            assert maximal == {exclusive ^ (1 << j) for j in cells}
        tag[p] = int(i % 2 == 0)
    return match, tag


MATCH, TAG = prepare()


@cache
def rect(x, y, z):
    return sum(
        1 << (9 * i + 3 * j + k)
        for i in range(3)
        if x >> i & 1
        for j in range(3)
        if y >> j & 1
        for k in range(3)
        if z >> k & 1
    )


FULL = [rect(*([7] * i + [3] * (3 - i))) for i in range(4)]
TILES = [
    [rect(*w) for w in product(*([(3, 5, 6)] * i + [(1, 2)] * (3 - i)))]
    for i in range(4)
]
BY = [[[t for t in group if t >> k & 1] for k in range(27)] for group in TILES]


@cache
def due(i, r):
    if not r:
        return 0
    j = (r & -r).bit_length() - 1
    return 1 + min(due(i, r & ~x) for x in BY[i][j])


@cache
def chart(p):
    seq = sorted(range(3), key=lambda j: -TAG[p[j]])
    a, b, c = (p[j] for j in seq)
    i = sum(TAG[x] for x in p)

    def lookup(w):
        return rect(MATCH[a, w[seq[0]]], MATCH[b, w[seq[1]]], MATCH[c, w[seq[2]]])

    return i, lookup


def table(w, keys):
    i, f = chart(w)
    return [due(i, FULL[i] & ~f(k)) for k in keys]


def configs():
    yield from (
        tuple(zip(*c, strict=True)) for c, _, _ in past(59, "triangles")[-1]["classes"]
    )


def examine():
    P = list(product(LETTERS, repeat=3))
    W = list(product(WORDS, repeat=3))
    C = list(configs())
    U = {q for t in C for q in t}
    T = {q: table(q, P) for q in U}
    V = {q: table(q, W) for q in U}
    stats = Counter()
    for c in C:
        A = Counter(map(sum, zip(*(T[p] for p in c), strict=True)))
        B = Counter(map(sum, zip(*(V[p] for p in c), strict=True)))
        stats[min(A), min(B)] += 1
    return [[a, b, c] for (a, b), c in sorted(stats.items())]


@cache
def leaves(t):
    return tuple(product(*([q for q in WORDS if p & q == p] for p in t)))


def candidates():
    P = list(product(LETTERS, repeat=3))
    C = list(configs())
    U = {q for t in C for q in t}
    T = {q: table(q, P) for q in U}
    for idx, c in enumerate(C):
        m = [due(chart(p)[0], FULL[chart(p)[0]]) for p in c]
        for j, k in enumerate(P):
            if k in c:
                continue
            u = [T[p][j] for p in c]
            if sum(u) <= 48:
                w = sorted(
                    ((a - b, p) for a, b, p in zip(m, u, c) if a > b), reverse=True
                )
                yield idx, c, k, w


@cache
def bitfields(i, g, Q):
    m = due(i, FULL[i]) - g
    cards = {}
    for j, u in enumerate(Q):
        cards[u] = cards.get(u, 0) | (1 << j)
    good = free = 0
    for x, bits in cards.items():
        ok = junk = 0
        for y, T in cards.items():
            a = due(i, FULL[i] & ~(x | y))
            if a <= m:
                ok |= T
            if a <= m + 1:
                junk |= T
        while bits:
            b = bits & -bits
            shift = 64 * (b.bit_length() - 1)
            good |= ok << shift
            free |= junk << shift
            bits -= b
    return good, free


bench = (1 << 4096) - 1


def check(Q, w):
    a = bench
    b = bench if sum(v for v, p in w) == 8 else 0
    for goal, p in w:
        if goal > 3:
            return 0
        i, f = chart(p)
        x, y = bitfields(i, goal, tuple(f(q) for q in Q))
        a, b = a & x, (b & x) | ((a & y) if sum(v for v, p in w) == 8 else 0)
        if not a | b:
            break
    return int(bool(a | b))


SCHEDULE = """
ababab abdabfabe abeabdabe abeabfabf abfabeabd
ababcd abeabfcdf abfabeacd abdabfbcd abeabdbcd abfabecde
abcdab abdacdabd abecdfabe abfacdabf abecdeabe abfcdeabd
abcdcd abdacdcdf abeacdcdf abdacdcde abecdfbcd abfcdecdf abecdebcd abfcdecde
adbdaf adebdeadf adfbdeabf adfbdfadf
cdabab cdfabeabd cdfabfabe bcdabdabf bcdabeabd cdeabfabe
cdabcd cdfabecdf cdfabecde cdfabfbcd bcdabdcdf bcdabfcdf bcdabdcde cdeabfbcd
cdcdad acdacdadf cdfacdacd cdfcdeacd bcdcdfadf cdeacdabd bcdcdeacd bcdcdeadf
cdcdbe acdacdbef cdfacdbde acdcdebde cdeacdbef cdecdfbce bcdcdebef cdecdebde
"""


def fixed():
    paths = []
    all_cases = 0
    outside = 0
    for line in SCHEDULE.strip().splitlines():
        p, *Q = line.split()
        P = [p[i : i + 2] for i in range(0, 6, 2)]
        if p == "adbdaf":
            outside += len(Q)
        for word in Q:
            W = [word[i : i + 3] for i in range(0, 9, 3)]
            assert all(
                len(set(a)) == 2 and len(set(b)) == 3 and set(a) < set(b)
                for a, b in zip(P, W, strict=True)
            )
            paths.append([P, W])
            tags = [
                {j for j, t in enumerate(LINES) if len(set(t) - set(q)) >= 2} for q in W
            ]
            all_cases |= sum(1 << (81 * i + 9 * j + k) for i, j, k in product(*tags))
    assert outside == 3 and len(paths) == 50 and all_cases == (1 << 729) - 1
    assert len({tuple(p) for p, q in paths}) == 9
    return {"parents": 9, "leaves": 50, "paths": paths}


def census():
    hist = Counter()
    for c in configs():
        assert all(
            any(BASE[BASE.index(a) ^ 1] == b for a, b in zip(x, y, strict=True))
            for x, y in combinations(c, 2)
        )
        assert sum(due(chart(p)[0], FULL[chart(p)[0]]) for p in c) == 55
        assert all(
            any(all(ANS[p] >> j & 1 for p, j in zip(w, row, strict=True)) for w in c)
            for row in product(range(9), repeat=3)
        )
    for p in BASE:
        assert all(MATCH[p, q].bit_count() <= 1 + TAG[p] for q in WORDS)
    for i, c, k, w in candidates():
        assert not check(leaves(k), w)
        hist[(sum(t for t, p in w), max(t for t, p in w))] += 1
    return [[x, y, w] for (x, y), w in sorted(hist.items())]


def slice_types():
    groups = Counter()
    for p in WORDS:
        v = ANS[p]
        tag = tuple(((v >> i) & 7).bit_count() for i in (0, 3, 6))
        groups[tag] += 1
    regular = [p for p in WORDS if ANS[p] & 7 and ANS[p] & 56 or ANS[p] & 56 == 56]
    for x, y in combinations(regular, 2):
        if (x & y).bit_count() >= 2:
            assert ANS[x] & ANS[y] & 63
    return [[list(k), v] for k, v in sorted(groups.items())]


def run():
    return {
        "columns": slice_types(),
        "optional": examine(),
        "grants": census(),
        "controller": fixed(),
    }
