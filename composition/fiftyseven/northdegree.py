"""Exact top coefficient by pivot subsets on the literal 125 reports."""

from collections import Counter, defaultdict
from itertools import chain, combinations

from ..fiftysix.raystrip import AVOID, profile, strip
from .requesttypes import kind


def leaves(rows, precision=4):
    """Emit (mandatory ones, free bits) of disjoint boxes of feasible masks."""
    P = 5**precision
    power = [5**k for k in range(precision + 1)]

    def order(t):
        k = 0
        while k < precision and t % 5 == 0:
            t //= 5
            k += 1
        return k

    def rec(table, included):
        table.sort()
        free = 0
        for j, (k, i, x, y, f) in enumerate(table):
            if k == precision:
                if y == 0:
                    free |= 1 << i
                continue
            if y % power[k]:
                continue
            u = y // power[k] * pow(f // power[k], -1, P // power[k])
            tail = []
            for _, a, z, b, g in table[j + 1 :]:
                v = g * (z - x) % P
                t = (b - u * g) % P
                w = order(v)
                if not t % power[w]:
                    tail.append((w, a, z, t, v))
            yield from rec(tail, included | (1 << i))
        yield included, free

    yield from rec([(0, i, n % P, y % P, 1) for i, (*_, n, y) in enumerate(rows)], 0)


def bits(mask):
    while mask:
        b = mask & -mask
        yield b
        mask ^= b


def ball(rows, precision=4):
    n = len(rows)
    total = 0
    chosen = Counter()
    terms = []
    for a, b in leaves(rows, precision):
        e = 1 << b.bit_count()
        total += e
        for i in bits(a):
            chosen[i] += e
        for i in bits(b):
            chosen[i] += e // 2
        terms.append((a, b, (-1) ** a.bit_count()))
    support = [i for i in range(n) if chosen[1 << i] * 2 < total]
    assert all(v * 2 <= total for v in chosen.values())
    if not support:
        assert total == 1 << n
        return [n, total, 0, 0, 1, [], len(terms)]
    U = sum(1 << i for i in support)
    full = (1 << n) - 1
    for drop in range(min(4, len(support))):
        q = [
            (a, b & U, s)
            for a, b, s in terms
            if not (a & (full ^ U)) and (b & U).bit_count() <= drop
        ]
        for hurt in combinations(support, drop):
            e = sum(1 << i for i in hurt)
            lead = sum(s for a, b, s in q if not (a & e or b & ~e))
            if lead:
                d = len(support) - drop
                return [
                    n,
                    total,
                    len(support),
                    d,
                    (-1) ** d * lead,
                    [rows[j][:3] for j in support if j not in hurt],
                    len(terms),
                ]
    raise ValueError("deeper drop required")


def cover(rows):
    by = defaultdict(list)
    for x in rows:
        t = kind(x[3], x[4], 4)
        if t and t[0] == "small":
            by[("small", len(by[("small", 0)]) // 2)].append(x)
        elif t and t[0] in ("regular", "critical"):
            by[t].append(x)
        else:
            by[("zero",)].append(x)
    groups = list(by.values())
    if not all(profile(t, True) is not None for t in groups):
        raise ValueError(groups)
    force = {}
    for x in rows:
        t = kind(x[3], x[4], 4)
        force.setdefault(t if t and t[0] == "critical" else x[4] % 5, x)
    assert all(profile(list(t), True) is None for t in combinations(force.values(), 2))
    return list(force.values()), groups


def review(cuts):
    T = strip(cuts)
    bank = {i: [x for x in T if x[3] % 5 == i] for i in range(5)}
    by = [ball(t) for t in bank.values()]
    policies = [cover(t) for t in bank.values()]
    clique = max([c for c, _ in policies], key=len)
    num = max(len(u) for _, u in policies)
    assert num == len(clique)
    access = [
        list(chain.from_iterable(v[i] for _, v in policies if i < len(v)))
        for i in range(num)
    ]
    assert all(profile(t, True) is not None for t in access)
    H = profile(T)
    x = T[6]
    assert (x[0], x[2]) == (6, 1)
    j = x[3] % 5
    k = bank[j].index(x)
    bank[j].pop(k)
    U = T[:6] + T[7:]
    after = by.copy()
    after[j] = ball(bank[j])
    assert len(max([cover(t)[0] for t in bank.values()], key=len)) == num
    return {
        "sum": [[sum(t[2] for t in b), sum(t[3] for t in b)] for b in (by, after)],
        "before": by,
        "after": after[j],
        "length": [H, profile(U)],
        "site": x,
        "cover": num,
        "basis": clique,
        "assignments": [[T.index(q) for q in B] for B in access],
    }


def run(times, inputs):
    result = {}
    for label in ("fixed", "avoid"):
        for i in range(5):
            cuts = [i] * 25 if label == "fixed" else list(AVOID) * 5
            cuts[1] = i
            result[f"{label}/{i}"] = review(cuts)
    return result
