"""Enumerate realizable line arrangements and prefix covers in dual rank three."""

from functools import cache
from itertools import combinations, permutations, product

from ..context.driver.pilot import bits, labels


def subsets(g, k):
    return [sum(c) for c in combinations(bits(g), k)]


def designs(n):
    """Isomorphism by removing the entire relabelling orbit at each step."""
    u = (1 << n) - 1
    extra = [x for x in range(u) if x.bit_count() >= 3]
    stock = set()

    def insert(lines, after):
        stock.add(lines)
        for i in range(after, len(extra)):
            x = extra[i]
            if all((t & x).bit_count() < 2 for t in lines):
                insert((*lines, x), i + 1)

    insert((), 0)
    while stock:
        rep = min(stock, key=lambda a: (len(a), a))
        orbit = set()
        for perm in permutations(bits(u)):
            orbit.add(
                tuple(
                    sorted(sum(perm[j.bit_length() - 1] for j in bits(x)) for x in rep)
                )
            )
        assert orbit <= stock
        stock -= orbit
        yield rep, len(orbit)


def collinear(a, b, c):
    return (a[0] - b[0]) * (c[1] - b[1]) == (a[1] - b[1]) * (c[0] - b[0])


def realize(n, lines):
    forced = {
        tuple(t)
        for x in lines
        for t in combinations([i for i in range(n) if x >> i & 1], 3)
    }
    candidates = sorted(product(range(7), repeat=2), key=lambda p: (max(p), p))

    def extend(points):
        if len(points) == n:
            return points
        k = len(points)
        for p in candidates:
            if p not in points and all(
                collinear(points[i], points[j], p) == ((i, j, k) in forced)
                for i, j in combinations(range(k), 2)
            ):
                answer = extend((*points, p))
                if answer:
                    return answer
        return None

    # An affine translation fixes the first point. Try a short list
    # of positions for the second before exploring larger coordinates.
    for q in [(1, 0), (2, 0), (3, 0), (3, 3), (6, 0)]:
        answer = extend(((0, 0), q))
        if answer:
            return answer
    raise ValueError(lines)


def obligations(n, lines):
    u = (1 << n) - 1
    pairs = [p for p in subsets(u, 2) if not any(t & p == p for t in lines)]
    flats = [*bits(u), *pairs, *lines, u]

    def serves(p, f):
        t = f & ~p
        if f == u:
            return t.bit_count() >= 3 and not any(l & t == t for l in lines)
        return t.bit_count() >= min(2, f.bit_count())

    values = {
        p: sum(1 << j for j, f in enumerate(flats) if serves(p, f))
        for p in range(u + 1)
        if p.bit_count() <= n - 3
    }
    return values, values[0]


def rank_three(n, lines):
    return schedule(n, *obligations(n, lines))


def schedule(n, values, total):
    # A record is the list of bought-site masks for one disclosure date.
    levels = [[p for p in values if p.bit_count() == k] for k in range(n - 2)]

    def covers(menu):
        seen = 0
        for p in menu:
            seen |= values[p]
        return seen == total

    def minimum(pool):
        by = {v: tuple(p for p in pool if values[p] & v) for v in bits(total)}

        @cache
        def visit(need):
            if not need:
                return ()
            v = min(bits(need), key=lambda j: len(by[j]))
            return min(((p, *visit(need & ~values[p])) for p in by[v]), key=len)

        return visit(total)

    def extend(pool, parents):
        return [p for p in pool if any(p & q == q for q in parents)]

    plain = [len(minimum(pool)) for pool in levels]

    @cache
    def menus(k, count):
        return [row for row in combinations(levels[k], count) if covers(row)]

    reports = []
    for i, j in combinations(range(1, n - 2), 2):
        budgets = []
        for c in [plain[i], plain[i] + 1]:
            options = menus(i, c)
            candidates = []
            for earlier in options:
                answer = minimum(extend(levels[j], earlier))
                candidates.append((len(answer), earlier, answer))
                if len(answer) == plain[j]:
                    break
            if candidates:
                cost, a, b = min(candidates)
                budgets.append([c, cost, list(map(labels, a)), list(map(labels, b))])
        reports.append([i, j, budgets])

    # Lexicographic optima can insist on the smallest possible alphabet
    # at each stage. Earlier branches without descendants may be dropped.
    def chain(k, parents):
        if k == len(levels):
            return ()
        pool = extend(levels[k], parents)
        price = len(minimum(pool))
        best = None
        if k == len(levels) - 1:
            return (minimum(pool),)
        for menu in combinations(pool, price):
            if not covers(menu):
                continue
            path = (menu, *chain(k + 1, menu))
            if best is None or list(map(len, path)) < list(map(len, best)):
                best = path
            if list(map(len, best)) == plain[k:]:
                break
        return best

    best = chain(1, (0,))
    return {
        "single": plain[1:],
        "pairs": reports,
        "nested": [list(map(labels, m)) for m in best],
    }


def run(times, inputs):
    result = []
    for n in range(3, 7):
        for lines, orbit in designs(n):
            points = realize(n, lines)
            result.append(
                {
                    "n": n,
                    "lines": list(map(labels, lines)),
                    "orbit": orbit,
                    "points": points,
                    **rank_three(n, lines),
                }
            )
    return result
