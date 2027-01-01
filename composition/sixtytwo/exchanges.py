"""Two simultaneous changes to a trade, with fresh integer repair on FIRST."""

from itertools import combinations
from math import comb

from composition.sixtyone.triples import PANEL, checks, retire, revisit, scan

from ._write import emit
from .jones import ADVANCED, FIRST, WORDS, installation, mask

NEW = "0345 0534 3104 3425 5104 5423 o0134 o0145"


def local(ws, terms, rows):
    groups, cuts = installation(ws, rows)
    terms = terms.split()
    pairs = [
        (i, j)
        for g in groups
        for i, j in combinations(range(72), 2)
        if g >> i & 1 and g >> j & 1
    ]
    full = (1 << len(WORDS)) - 1
    splits = []
    for i, j in pairs:
        splits.append(
            sum(
                1 << l for l, w in enumerate(WORDS) if (cuts[w] >> i ^ cuts[w] >> j) & 1
            )
        )
    avail = full
    for t in terms:
        avail ^= 1 << WORDS.index(t)
    old = [
        sum(1 << l for l, t in enumerate(terms) if (cuts[t] >> i ^ cuts[t] >> j) & 1)
        for i, j in pairs
    ]
    extra = set()
    for a, b in combinations(range(8), 2):
        s, t = WORDS.index(terms[a]), WORDS.index(terms[b])
        use = avail | (1 << s) | (1 << t)
        keep = 255 ^ (1 << a) ^ (1 << b)
        single = []
        for d, c in zip(old, splits):
            n = (d & keep).bit_count()
            if n == 0:
                use &= c
            elif n == 1:
                single.append(c)
        while use:
            bit = use & -use
            use ^= bit
            possible = use
            for cut in single:
                if not cut & bit:
                    possible &= cut
                    if not possible:
                        break
            while possible:
                col = possible & -possible
                possible ^= col
                x = [w for j, w in enumerate(terms) if j not in (a, b)] + [
                    WORDS[bit.bit_length() - 1],
                    WORDS[col.bit_length() - 1],
                ]
                extra.add(tuple(sorted(x)))
    return sorted(extra)


def run():
    rows = {w: mask(w) for w in WORDS}
    nearby = [
        local(ws, t, rows)
        for ws, t in [(FIRST, PANEL[0]), (FIRST, NEW), (ADVANCED, PANEL[1])]
    ]
    h, m = checks(FIRST, NEW)
    bad, _ = scan(h)
    assert len(bad) == 3 and {t[-1] for t in bad} == {3}
    cuts = revisit(h, FIRST, bad)
    assert cuts[0] == "o0124"
    full = NEW + " " + cuts[0]
    h, m = checks(FIRST, full)
    later, count = scan(h)
    assert not later and sum(count.values()) == comb(81, 3)
    peak = max(abs(u) for row in h for u in row)
    return {
        "nearby": nearby,
        "new": NEW,
        "bad": bad,
        "cover": cuts,
        "installed": full,
        "peak": peak,
        "section": m,
        "height": 2 * m + 256 * comb(10, 2) * m * peak**4,
        "retirement": retire(h),
        "tests": sum(count.values()),
    }


if __name__ == "__main__":
    emit(run)
