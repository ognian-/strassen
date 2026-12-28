"""One installed Walsh refresh list, reused with and without a fresh lie."""

from itertools import combinations, combinations_with_replacement, product

from ..fiftyfive.stalerows import groups, past


def requests(S, unit):
    if not unit:
        return S
    return min((S & 3, S & 12), key=int.bit_count)


def width(S, unit):
    return requests(S, unit).bit_count()


def tree(rows, depth):
    choices = 7
    for _, m in rows:
        choices &= m
    if choices:
        return ((choices & -choices).bit_length() - 1,)
    if depth == 0:
        return None
    for j in range(12):
        v = [[], []]
        for x, m in rows:
            v[x >> j & 1].append((x, m))
        if not v[0] or not v[1]:
            continue
        L = tree(v[0], depth - 1)
        if L:
            R = tree(v[1], depth - 1)
            if R:
                return (j, L, R)
    return None


def honest_lower(rows, d):
    # The truthful path on w must accept every word at distance zero or one.
    w = 115 if d == 1 else 118
    J = [(x ^ w, m) for x, m in rows if groups(x) == groups(w)]
    assert len(J) == 24 and any(v == 0 for v, m in J)
    checks = 0
    for coords in combinations_with_replacement(range(12), 2 * d - 1):
        m = 7
        for diff, a in J:
            if sum((diff >> i) & 1 for i in coords) <= 1:
                m &= a
        assert m == 0
        checks += 1
    return [w, groups(w), checks]


def raw(rows, unit):
    d = 2 - int(unit)
    words = [(w, m if unit else 1 << b) for w, b, m in rows]
    checks = honest_lower(words, d)
    plans = {}
    for mask in (3, 12) if unit else (15,):
        plans[mask] = {}
        for g in sorted({groups(w) & mask for w, m in words}):
            J = [(w, m) for w, m in words if groups(w) & mask == g]
            t = tree(J, d)
            assert t
            plans[mask][g] = t
            for w, m in J:
                x = t
                while len(x) > 1:
                    x = x[1 + (w >> x[0] & 1)]
                assert m >> x[0] & 1
    return [checks, plans]


def lists(words, b, flip):
    if flip:
        balls = {}
        for i, v in enumerate(words):
            for e in range(b + 1):
                y = v ^ ((1 << e) >> 1)
                balls[y] = balls.get(y, 0) | (1 << i)
        return sorted(set(balls.values()))
    cuts = set()
    for i, j in combinations(range(b), 2):
        holes = {}
        for k, w in enumerate(words):
            y = w & ~((1 << i) | (1 << j))
            holes[y] = holes.get(y, 0) | (1 << k)
        cuts.update(holes.values())
    return sorted(cuts)


def hints():
    out = []
    for b in range(2, 6):
        tails = product(range(1 << b), repeat=3) if b < 5 else [(7, 25, 30)]
        best = {}
        for t in tails:
            words = (0, *t)
            distinct = len(set(words)) == 4
            for flip in (False, True):
                L = lists(words, b, flip)
                for unit in (False, True):
                    v = max(width(S, unit) for S in L)
                    for need in range(1 + int(distinct)):
                        k = (int(flip), need, int(unit))
                        if k not in best or v < best[k][0]:
                            best[k] = [v, words, L]
        out.extend([[b, *k, *best[k]] for k in sorted(best)])
    return out


def run(times, inputs):
    rows = past(54, "hubreads")["masks"]
    old = past(55, "stalerows")
    assert len(rows) == 336 and old["menus"] == 704 and old["roots"] == 394
    assert {m for _, _, m in rows} == {3, 5, 6, 7}
    panels = []
    for item in old["curves"]:
        u = item["unit"]
        f = 1 if item["verified"] else 2
        menus = []
        for S in range(1, 16):
            vals = item["costs"][str(S)]
            h = requests(S, u)
            n = f * h.bit_count()
            d = 2 - int(u)
            assert vals[-1][:2] == [n, 2 * d + 1]
            if S == 15:
                assert vals[0][:2] == [0, 5 if u else 11] and vals[1][0] > 1
            keep = 15 ^ (S & ~h)
            assert (keep & 3 == 3 or keep & 12 == 12) if u else keep == 15
            menus.append([S, n, h, keep])
        panels.append([u, f, menus])
    return {
        "plans": [raw(rows, u) for u in (False, True)],
        "fronts": panels,
        "hints": hints(),
    }
