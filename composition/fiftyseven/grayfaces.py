"""All first Gray five-faces, corrected and uncorrected, in four charts."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyfive.contingent import difference
from ..fiftyfive.returndigits import reading, unit_powers
from ..fiftysix.returnface import project
from ..fortyseven.common import past


def table(n, unit, extra):
    marks = [(j, j + 1) for j in range(n)]
    P = unit_powers(n)
    v = [reading(int(f"{j:0{n}b}"[::-1], 2), n, marks, P)[0] for j in range(1 << n)]
    m = 1 << (n + extra)
    assert all((u - v[0]) % (1 << n) == 0 for u in v)
    q = pow((v[1] - v[0]) >> n, -1, m) if unit else 1
    y = [((t - v[0]) >> n) * q % m for t in v]
    assert len({k % (1 << n) for k in y}) == len(y)
    return [t ^ (t >> 1) for t in y]


def expand(v):
    x = 1
    while x < len(v):
        for i in range(len(v)):
            if i & x:
                v[i] ^= v[i ^ x]
        x *= 2
    return v


def inverse(y, n, w):
    if len(set(y)) != 1 << n:
        return None
    if n == w:
        x = [0] * len(y)
        for i, t in enumerate(y):
            x[t] = i
        return max(j.bit_count() for j, t in enumerate(expand(x)) if t)

    # Columns of the Boolean evaluation matrix packed along the legal inputs.
    def layer(t):
        return sum((1 << i) for i, u in enumerate(y) if u & t == t)

    basis = {}

    def reduce(c):
        while c and c.bit_length() in basis:
            c ^= basis[c.bit_length()]
        return c

    targets = [sum(1 << i for i in range(1 << n) if i >> j & 1) for j in range(n)]
    for d in range(w + 1):
        for a in combinations(range(w), d):
            v = reduce(layer(sum(1 << i for i in a)))
            if v:
                basis[v.bit_length()] = v
        if not any(map(reduce, targets)):
            return d
    raise AssertionError


@cache
def cheapest(t):
    Y = expand(list(t))
    choices = [[], [], []]
    for mask in range(256):
        s = [mask >> i & 1 for i in range(8)]
        moves = [i for i, v in enumerate(expand(s.copy())) if v != Y[i]]
        if s[3] == 0 and s[7] == 1:
            choices[0].append((len(moves), moves))
            if s[1] == s[5] == 0:
                choices[1].append((len(moves), moves))
                if mask == 128:
                    choices[2].append((len(moves), moves))
    return list(map(min, choices))


def faces(n, w, y, d):
    for axes in combinations(range(n), d):
        zero = sum(1 << j for j in axes)
        for x in range(1 << n):
            if x & zero:
                continue
            bits = project(y, axes, x)
            mixed = expand(bits.copy())[-1]
            for j in range(w):
                if mixed >> j & 1:
                    v = [(t >> j) & 1 for t in bits]
                    yield axes, x, j, v


def inspect(n, w, y, d):
    best = []
    count = 0
    hits = [0] * 3
    costs = [Counter() for _ in range(3)]
    full = Counter()
    for axes, x, j, v in faces(n, w, y, d):
        count += 1
        coeff = difference(v)
        other = [i for i, a in enumerate(coeff[:-1]) if a % 2]
        full[len(other), coeff[-1]] += 1
        best.append((len(other), axes, x, j, v, other))
        for A in combinations(range(d), 3):
            offset = ((1 << d) - 1) ^ sum(1 << b for b in A)
            u = tuple(project(v, A, offset))
            for k, (price, _) in enumerate(cheapest(u)):
                hits[k] += int(not price)
                costs[k][price] += 1
    if not count:
        return None
    cost = min(t[0] for t in best)
    winning = [t for t in best if t[0] == cost]
    frontier = []
    seen = set()
    if d == 5:
        for price, axes, x, j, v, other in winning:
            tag = (axes, j, tuple(other))
            if tag in seen:
                continue
            seen.add(tag)
            C = []
            for b, t in enumerate(y):
                h = sum(1 << k for k, u in enumerate(axes) if b >> u & 1)
                z = sum((h & m) == m for m in other) & 1
                C.append(t ^ (z << j))
            assert [v >> j & 1 for v in project(C, axes, x)] == [0] * 31 + [1]
            deg = max(i.bit_count() for i, c in enumerate(expand(C.copy())) if c)
            frontier.append([axes, x, j, other, deg, inverse(C, n, w)])
    return {
        "n": n,
        "paid": w,
        "cases": count,
        "signed": [[*k, v] for k, v in sorted(full.items())],
        "uncorrected": hits,
        "cost": [sorted(x.items()) for x in costs],
        "min": cost,
        "ties": len(winning),
        "winner": min(winning),
        "inverse": frontier,
        "baseline": inverse(y, n, w),
    }


def additional(n, w, y):
    # Finite difference using one extra physical switch and two views.
    menu = []
    for axes, x, j, v in faces(n, w, y, 6):
        for i in range(6):
            a = [v[t] ^ v[t | (1 << i)] for t in range(64) if not t >> i & 1]
            old = expand(a.copy())
            assert old[-1] == 1
            terms = [j for j, t in enumerate(old[:-1]) if t]
            menu.append([len(terms), axes, x, j, i, terms, a])
    return {"count": len(menu), "winner": min(menu) if menu else None}


def run(times, inputs):
    result = {}
    controls = past(56, "returnface")
    assert all(
        r["working"] and not any(any(t) for t in r["working"])
        for r in controls["path"]
        if r["k"] == 4
    )
    for unit, extra in product((0, 1), repeat=2):
        data = {}
        for n in range(5, 11):
            w = n + extra
            y = table(n, unit, extra)
            if "first" not in data:
                row = inspect(n, w, y, 5)
                if row is not None:
                    data["first"] = row
            if n >= 6:
                q = additional(n, w, y)
                if q["count"]:
                    data["sixth"] = [n, q, inspect(n, w, y, 5)]
                    break
        assert "sixth" in data
        result[f"{unit}/{extra}"] = data
    return result
