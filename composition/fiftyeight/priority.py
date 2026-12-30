"""Which extra early observation and which priorities carry the deadlines?"""

from collections import Counter, defaultdict
from itertools import combinations, permutations

from ..fiftyseven._notices import RADII
from ..fiftyseven.contextdate import SETS, U, bits, labels, price, spans
from ..fortyseven.common import past


def decode(x):
    return sum(1 << (ord(c) - 97) for c in x)


def meaning():
    tree = past(57, "stagednotice")["stages"]
    menus = [[decode(s) for s in row] for row in tree]
    paths = []
    for p in menus[-1]:
        chain = [p]
        for earlier in reversed(menus[:-1]):
            chain.insert(0, next(q for q in earlier if chain[0] & q == q))
        paths.append(chain)
    assert all({p[i] for p in paths} == set(level) for i, level in enumerate(menus))
    groups = defaultdict(list)
    for r in SETS:
        t = tuple((r & x).bit_count() for x in RADII)
        best = [p for p in paths if price(U ^ r, p[-1]) == price(U ^ r)]
        assert best
        groups[t].append((r, {p[0] for p in best}))
    plan = []
    for t, values in sorted(groups.items()):
        costs = [sum(q not in choices for _, choices in values) for q in menus[0]]
        choice = min(range(2), key=costs.__getitem__)
        exceptions = [
            labels(r) for r, choices in values if menus[0][choice] not in choices
        ]
        plan.append([t, labels(menus[0][choice]), exceptions])
    return {"rules": plan, "parents": [list(map(labels, c)) for c in paths]}


def sort_six(order):
    """Three comparisons, sort the winners, then two bounded insertions."""
    rank = {x: j for j, x in enumerate(order)}
    count = 0

    def before(x, y):
        nonlocal count
        count += 1
        return rank[x] < rank[y]

    def insert(x, items, limit):
        lo, hi = 0, limit
        while hi > lo:
            mid = (lo + hi) // 2
            if before(x, items[mid]):
                hi = mid
            else:
                lo = mid + 1
        items.insert(lo, x)

    winners = []
    mate = {}
    for i in range(0, 6, 2):
        a, b = i, i + 1
        if before(a, b):
            a, b = b, a
        mate[a] = b
        insert(a, winners, len(winners))
    a, b, c = winners
    ans = [mate[a], a, b, c]
    for v in (c, b):
        insert(mate[v], ans, ans.index(v))
    assert tuple(ans) == order
    return count


def two_sites():
    subjects = [s for s in SETS if s.bit_count() == 2]
    replies = {
        p: tuple(price(s, p) for s in subjects) for p in SETS if p.bit_count() == 5
    }
    assert all(price(s, p) == 7 for p in SETS if p.bit_count() == 4 for s in subjects)
    types = Counter()
    examples = {}
    for base in SETS:
        if base.bit_count() != 6 or not spans(base):
            continue
        groups = defaultdict(list)
        for q in bits(base):
            groups[replies[base ^ q]].append(q)
        blocks = list(map(sum, groups.values()))
        installed = sum(
            1
            for x, y in combinations(bits(base), 2)
            if not any(z & x and z & y for z in blocks)
        )
        sig = (tuple(sorted(b.bit_count() for b in blocks)), installed)
        types[sig] += 1
        examples.setdefault(sig, [labels(base), list(map(labels, blocks))])
    return [[*sig, count, examples[sig]] for sig, count in sorted(types.items())]


def small_repeat():
    # Enumerate intact triple sites and price each indispensable protected site.
    answer = Counter()
    for s in SETS:
        best = 20
        for h in SETS:
            if s & h != s or not spans(h):
                continue
            extra = sum(not spans(h ^ i) for i in bits(s))
            best = min(best, h.bit_count() + extra)
        assert price(s) == best
        answer[s.bit_count(), best] += 1
    return [[a, b, c] for (a, b), c in sorted(answer.items())]


def run(times, inputs):
    result = meaning()
    result["sort"] = sorted(Counter(map(sort_six, permutations(range(6)))).items())
    result["pairs"] = two_sites()
    result["surcharge"] = small_repeat()
    return result
