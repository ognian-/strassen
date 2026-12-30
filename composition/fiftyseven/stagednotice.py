"""Do the optimal early alphabets fit inside one progressively refined menu?"""

from functools import cache
from itertools import combinations

from ._notices import NEEDS, RADII, covers
from .contextdate import SETS, U, bits, labels, price

ALL = (1 << len(NEEDS)) - 1
SIG = {
    p: sum(1 << j for j, t in enumerate(NEEDS) if covers(p, t))
    for p in SETS
    if p.bit_count() <= 6
}


def covers_all(row):
    x = 0
    for p in row:
        x |= SIG[p]
    return x == ALL


def extensions(row):
    return sorted({p | i for p in row for i in bits(U ^ p)})


def last_menu(pool):
    @cache
    def search(s):
        if not s:
            return ()
        j = s & -s
        return min(
            ((p,) + search(s & ~SIG[p]) for p in pool if SIG[p] & j),
            key=len,
            default=(0,) * 20,
        )

    return search(ALL)


def run(times, inputs):
    # For every same-radius pair one of two prefixes must avoid it.
    # Therefore the two prefixes have disjoint column supports.
    pairs = [
        p
        for p in combinations([x for x in SETS if x.bit_count() == 3], 2)
        if covers_all(p)
    ]
    start = RADII[:2]
    arbitrary = [
        p for p in SETS if p.bit_count() == 6 and any(p & q == q for q in start)
    ]
    best = last_menu(arbitrary)
    first = []
    for a, b in pairs:
        pool = [p for p in SETS if p.bit_count() == 6 and (p & a == a or p & b == b)]
        first.append([labels(a), labels(b), len(last_menu(pool))])
    paths = []
    for four in combinations(extensions(start), 3):
        if not covers_all(four):
            continue
        for five in combinations(extensions(four), 4):
            if not covers_all(five):
                continue
            six = last_menu(extensions(five))
            if len(six) < 20:
                paths.append((len(six), four, five, six))
    k, a, b, c = min(paths)
    for s in SETS:
        assert min(price(s, p) for p in c) == price(s)
    return {
        "start_menus": first,
        "three_to_six": list(map(labels, best)),
        "stages": [list(map(labels, q)) for q in (start, a, b, c)],
        "histories": len(paths),
        "minimum": k,
    }
