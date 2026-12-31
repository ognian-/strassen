"""First-return identifiability when an angular gain is fresh on each exposure."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from math import prod
from pathlib import Path

P = (2, 3, 5, 7, 11)
LAYERS = list(combinations(P, 2))
CLASSES = sorted(
    {tuple(x.count(p) + y.count(p) for p in P) for x, y in combinations(LAYERS, 2)}
)
U = (1 << len(CLASSES)) - 1


def mark(v, j):
    return prod(((p if j % p == 0 else 0) - 1) ** a for p, a in zip(P, v, strict=True))


def probes():
    table = {}
    for j in range(2, 129):
        labels = [mark(v, j) for v in CLASSES]
        for r in sorted(set(labels)):
            t = sum((x == r) << i for i, x in enumerate(labels))
            if t not in (0, U):
                table.setdefault(min(t, t ^ U), (j, r))
    return table


def least(cells, t):
    from math import comb

    w = 0
    for m in cells:
        n = m.bit_count()
        for i in range(t + 1):
            a = min(n, comb(t, i))
            w += i * a
            n -= a
            if n == 0:
                break
        else:
            return 10**9
    return w


def panel(T, d, cap):
    values = sorted(T, key=lambda m: (-min(m.bit_count(), 35 - m.bit_count()), T[m]))
    count = 0

    def rec(cells, t, rest):
        nonlocal count
        count += 1
        if count > cap:
            raise RuntimeError("cap")
        if not cells:
            return []
        if not t:
            return None
        w = least(cells, t)
        if w > 16 * t:
            return None
        leaders = []
        for m in rest:
            split = sum(min((m & a).bit_count(), (a & ~m).bit_count()) for a in cells)
            if split:
                leaders.append((split, m))
        leaders.sort(reverse=True)
        for k, (b, m) in enumerate(leaders):
            if sum(c for c, _ in leaders[k : k + t]) < w:
                break
            child = [s for a in cells for s in (a & m, a & ~m) if s.bit_count() > 1]
            z = rec(child, t - 1, [v for _, v in leaders[k + 1 :]])
            if z is not None:
                return [T[m], *z]
        return None

    try:
        out = rec([U], d, values)
    except RuntimeError:
        return "cap", count
    return out, count


def adaptive(T, d):
    @cache
    def visit(a, k):
        if a.bit_count() <= 1:
            return a.bit_length() - 1
        if a.bit_count() > 1 << k:
            return None
        for m in sorted(
            T, key=lambda m: (abs(2 * (m & a).bit_count() - a.bit_count()), T[m])
        ):
            q = m & a
            if q == a or not q:
                continue
            u = visit(q, k - 1)
            if u is not None:
                v = visit(a ^ q, k - 1)
                if v is not None:
                    return [T[m], u, v]
        return None

    return visit(U, d)


def received(panel, v):
    return sum((mark(v, j) == r) << i for i, (j, r) in enumerate(panel))


def direct(frequencies):
    return {
        sum((mark(v, j) == r) << i for i, v in enumerate(CLASSES)): (j, r)
        for j in frequencies
        for r in sorted({mark(v, j) for v in CLASSES})
    }


def twoway(T):
    from itertools import permutations

    basic = [(2, -1)] + [(j, q) for j in P[1:] for q in (1, (j - 1) ** 2)]
    old = [(j, q) for j in P[1:] for q in (1, 1 - j)]
    extra = [(j, (j - 1) ** 2) for j in P[1:]]

    def expand(i, s):
        x = CLASSES[i]
        return CLASSES.index((x[0], *(x[j] for j in s)))

    def orbit(i, k):
        return {
            tuple(sorted((expand(i, s), expand(k, s))))
            for s in permutations(range(1, 5))
        }

    def metrics(questions):
        y = [received(questions, v) for v in CLASSES]
        return {
            "questions": questions,
            "distance": min((i ^ j).bit_count() for i, j in combinations(y, 2)),
        }

    def charge(edges):
        ans = Counter()
        for m in T:
            ans[sum(w for (i, k), w in edges.items() if ((m >> i) ^ (m >> k)) & 1)] += 1
        return sorted(ans.items())

    pairs = {
        (x, y): w
        for (i, j, w) in ((0, 16, 2), (0, 31, 6), (13, 15, 1))
        for (x, y) in orbit(i, j)
    }
    assert len(pairs) == 36 and sum(pairs.values()) == 108
    oldpairs = {
        (1, 30): 2,
        (2, 16): 1,
        (2, 29): 1,
        (3, 33): 2,
        (10, 21): 1,
        (12, 31): 1,
    }
    r = metrics(old)
    assert all(
        (received(old, CLASSES[i]) ^ received(old, CLASSES[k])).bit_count() == 1
        for i, k in oldpairs
    )
    assert charge(pairs)[-1][0] == 24 and charge(oldpairs)[-1][0] == 2
    assert (
        r["distance"],
        metrics(basic)["distance"],
        metrics(old + extra)["distance"],
    ) == (1, 2, 2)
    assert all(metrics(basic[:k] + basic[k + 1 :])["distance"] == 1 for k in range(9))
    return {
        "first": r,
        "even": metrics(basic),
        "firstRetained": metrics(old + extra),
        "dual": [[i, k, w] for (i, k), w in sorted(pairs.items())],
        "dualTotals": charge(pairs),
        "retained": [[i, k, w] for (i, k), w in oldpairs.items()],
        "retainedTotals": charge(oldpairs),
    }


def state_tree():
    ordinary = direct(P)
    composite = {j: direct([j]) for j in (6, 10, 15, 30)}
    cachecounts = []
    tables = [()]

    @cache
    def search(a, b, h, menu, extra, allowed):
        """One replacement left on a, used on b. Extra stations with optional fixed timing."""
        if (a | b).bit_count() <= 1:
            return (a | b).bit_length() - 1
        n = a.bit_count()
        weight = (h + 1) * n + b.bit_count()
        if weight > 1 << h:
            return None
        options = tables[menu]
        if allowed >> (h - 1) & 1:
            options += tables[extra]
        # Both reply branches must fit their residual transcript capacity.
        # An uninformative reading can be replaced at the same clock tick
        # by a low informative test whose reply is ignored. The constant truthful
        # branch retains every possibility with its existing error budget.
        ranked = []
        for m, q in options:
            split = (h - 1) * (a & m).bit_count() + (b & m).bit_count() + n
            if max(split, weight - split) > 1 << (h - 1):
                continue
            if not (a | b) & m or not (a | b) & ~m:
                continue
            ranked.append((abs(2 * split - weight), q, m))
        ranked.sort()
        for _, q, m in ranked:
            w = allowed & ((1 << (h - 1)) - 1) if q[0] in P else 0
            x = extra if w else 0
            u = search(a & m, (b & m) | (a & ~m), h - 1, menu, x, w)
            if u is not None:
                v = search(a & ~m, (b & ~m) | (a & m), h - 1, menu, x, w)
                if v is not None:
                    return [q, u, v]
        return None

    def tree(h, odd=False, mixed=(), paid=(), times=()):
        """A mixed menu is unlimited. At most one extra paid reading on the named shots."""
        menu = tuple((m, q) for m, q in ordinary.items() if q[0] != 2 or not odd)
        for j in mixed:
            menu += tuple(composite[j].items())
        x = tuple(pair for j in paid for pair in composite[j].items())
        w = sum(1 << (h - t) for t in times)
        for entry in (menu, x):
            if entry not in tables:
                tables.append(entry)
        ans = search(U, 0, h, tables.index(menu), tables.index(x), w)
        cachecounts.append(search.cache_info().currsize)
        return ans

    assert tree(9) is None and tree(10, odd=True) is None
    ordinarytrees = [tree(10), tree(11, odd=True)]
    assert all(ordinarytrees)
    for j in (6, 15):
        assert tree(9, mixed=(j,)) is None
    full = range(1, 10)
    mixed = tree(9, paid=(6, 10), times=full)
    assert mixed
    # A pulse of frequency 30 cannot be confined to a single fixed date.
    for t in full:
        assert tree(9, paid=(30,), times=[t]) is None
    for t in (6, 7, 8):
        assert tree(9, paid=(30,), times=sorted({6, 7, 8, 9} - {t})) is None
    latest = tree(9, paid=(30,), times=(6, 7, 8))
    short = tree(9, paid=(30,), times=(5, 6))
    assert latest and short
    levels = sorted((r, m) for m, (_, r) in composite[30].items())
    K = 1 << len(levels)
    alllevels = (1 << K) - 1
    selecting = [
        sum(1 << u for u in range(K) if u >> i & 1) for i in range(len(levels))
    ]

    @cache
    def advance(a, b, h, times):
        """One bit per allowed set of levels, computed together."""
        if (a | b).bit_count() <= 1:
            return alllevels
        n = a.bit_count()
        weight = (h + 1) * n + b.bit_count()
        if weight > 1 << h:
            return 0
        if search(a, b, h, 1, 0, 0) is not None:
            return alllevels
        if not times:
            return 0
        mask = 0
        if times >> (h - 1) & 1:
            for i, (_, m) in enumerate(levels):
                if (
                    search(a & m, (b & m) | (a & ~m), h - 1, 1, 0, 0) is not None
                    and search(a & ~m, (b & ~m) | (a & m), h - 1, 1, 0, 0) is not None
                ):
                    mask |= selecting[i]
        times &= (1 << (h - 1)) - 1
        if times:
            for m in ordinary:
                split = (h - 1) * (a & m).bit_count() + (b & m).bit_count() + n
                if max(split, weight - split) > 1 << (h - 1):
                    continue
                if not (a | b) & m or not (a | b) & ~m:
                    continue
                x = advance(a & m, (b & m) | (a & ~m), h - 1, times)
                if x & ~mask:
                    mask |= x & advance(a & ~m, (b & ~m) | (a & m), h - 1, times)
        return mask

    assert tables[1] == tuple(ordinary.items())
    prices = []
    for times in (full, [5, 6], [6, 7, 8]):
        w = sum(1 << (9 - t) for t in times)
        choices = advance(U, 0, 9, w)
        good = [u for u in range(K) if choices >> u & 1]
        k = min(map(int.bit_count, good))
        candidates = [u for u in good if u.bit_count() == k]
        x = tuple(
            (m, (30, r)) for i, (r, m) in enumerate(levels) if candidates[0] >> i & 1
        )
        tables.append(x)
        selected = search(U, 0, 9, 1, len(tables) - 1, w)
        assert selected
        prices.append(
            {
                "times": list(times),
                "levels": [r for r, m in levels],
                "counts": sorted(Counter(map(int.bit_count, good)).items()),
                "minimal": candidates,
                "example": selected,
            }
        )
    advance.cache_clear()
    search.cache_clear()
    return {
        "parity": ordinarytrees[0],
        "odd": ordinarytrees[1],
        "cap11": mixed,
        "late": latest,
        "adjacent": short,
        "prices": prices,
        "cumulative_states": cachecounts,
    }


def replay(tree, errors=1):
    widths = Counter()
    dates = Counter()
    for i, x in enumerate(CLASSES):

        def walk(v, h, left, mixed, i=i, x=x):
            if isinstance(v, int):
                assert i == v
                widths[h] += 1
                dates[mixed] += 1
                return
            (j, r), yes, no = v
            if j not in P:
                mixed += ((h + 1, j, r),)
            if mark(x, j) != r:
                yes, no = no, yes
            walk(yes, h + 1, left, mixed)
            if left:
                walk(no, h + 1, left - 1, mixed)

        walk(tree, 0, errors, ())
    return {"widths": sorted(widths.items()), "dates": sorted(dates.items())}


def run():
    T = probes()
    assert (
        len(T) == 176 and max(min(m.bit_count(), 35 - m.bit_count()) for m in T) == 16
    )
    for p, q in combinations(P[1:], 2):
        assert (
            len({(1 - p) ** a * (1 - q) ** b for a in range(3) for b in range(3)}) == 9
        )
    for j in range(2, 30):
        assert sum(j % p == 0 for p in P) <= 2
    ex = [panel(T, d, 10000) for d in (6, 7)]
    assert all(v is None for v, _ in ex)
    clean = adaptive(direct(P[1:]), 6)
    assert clean
    r = state_tree()
    diagnostics = {"clean": replay(clean, 0)}
    for k in ("parity", "odd", "cap11", "late", "adjacent"):
        diagnostics[k] = replay(r[k])
    for k, row in enumerate(r["prices"]):
        g = replay(row["example"])
        assert all(len(s) <= 1 for s, _ in g["dates"])
        diagnostics["levels" + str(k)] = g
    return {
        "classes": CLASSES,
        "clean": clean,
        "errors": r,
        "checks": diagnostics,
        "fixed": twoway(T),
        "exclusions": ex,
        "questions": len(T),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n"
    )
