"""A single deletion by name after the merge of interval jobs."""

from collections import Counter
from functools import cache
from math import comb, factorial, prod

from ..fiftyfive.overwrite import alphabet, bits
from ..fiftyfour._hall import slots
from ..fiftyfour.hallcut import combine, direct
from ._sources import count


def recover(rows, t, m, n):
    if any(x is None for x in rows):
        return None
    v = {}
    for i, (l, r) in enumerate(slots(m)):
        a = [x[i] for x in rows]
        v[l, r] = min(a) - int(max(a) == r - l + 2 - t)
    cap = n - t
    if min(v.values()) < 0:
        return None
    return tuple(
        min([cap] + [v[a, b] for a, b in v if a <= l and b >= r]) for l, r in v
    )


def dead(rows, t, m):
    total = int(t >= 3)
    for x in rows:
        if x is None:
            continue
        L = max(
            (r - l + 1 for d, (l, r) in zip(x, slots(m), strict=True) if not d),
            default=0,
        )
        total += sum(comb(t, i) for i in range(2, min(t, L + 1) + 1))
    return total


def orbit(m, n):
    base = alphabet(n, m)
    bank = [[direct((), m, n)]]
    literals = sorted({direct((x,), m, n) for x in slots(m)})
    for t in range(1, n + 1):
        bank.append(
            list(
                dict.fromkeys(
                    combine(m, n, t, x, j) for x in bank[-1] for j in literals
                )
            )
        )
    assert list(map(len, bank)) == base
    lookup = [{x: j for j, x in enumerate(z)} for z in bank]

    @cache
    def add(i, j, t):
        return lookup[t + 1][combine(m, n, t + 1, bank[t][i], literals[j])]

    states = [((0,), i) for i in range(base[1])]
    out = [[base[1], base[1], 0]]
    for t in range(2, n + 1):
        H = {}
        for L, w in states:
            for j in range(len(literals)):
                update = tuple(sorted([add(i, j, t - 2) for i in L] + [w]))
                x = add(w, j, t - 1)
                if update in H:
                    assert H[update] == x
                else:
                    H[update] = x
        census = Counter()
        for L, w in H.items():
            d = bank[t][w] is None
            if d:
                live = {x for x in L if bank[t - 1][x] is not None}
                assert len(live) <= 1
            if m <= 5:
                assert recover([bank[t - 1][x] for x in L], t, m, n) == bank[t][w]
            census[d] += factorial(t) // prod(factorial(r) for r in Counter(L).values())
        assert dead(bank[t - 1], t, m) == census[True]
        out.append([len(H), census[False], census[True]])
        states = H.items()
    add.cache_clear()
    return out


def charge(n, m, data):
    D = [1] + [a + b for _, a, b in data]
    B = alphabet(n, m)
    b = list(map(bits, B))
    l = B[1]
    conversion = comb(m + 1, 2) * b[1]
    append = [0, 0] + [l * D[i - 1] * bits(D[i]) for i in range(2, n + 1)]
    remove = [0] + [i * D[i] * b[i - 1] for i in range(1, n + 1)]
    ordinary = [0, 0] + [l * B[i - 1] * b[i] for i in range(2, n + 1)]
    total = conversion + sum(append) + sum(remove) + sum(ordinary)
    prior = []
    for t in (n - 1, n):
        prior.append(
            [
                t,
                t * D[t] * l ** (n + 1 - t),
                conversion + sum(append[: t + 1]) + remove[t] + sum(ordinary[t:]),
                bits(D[t]) + bits(t),
                bits(t * D[t]) + b[1] * (n + 1 - t),
            ]
        )
    return {
        "size": [n, m],
        "orbits_live_dead": data,
        "D": D,
        "B": B,
        "append": append,
        "remove": remove,
        "regular": ordinary,
        "literals": conversion,
        "all": total,
        "late": prior,
    }


def run(times, inputs):
    end = count(12)
    cases = []
    for m in range(2, 7):
        for n in range(2, m + 1):
            data = orbit(m, n)
            if m == n:
                assert data[-1][1:] == end[n - 1][3:5]
            cases.append(charge(n, m, data))
    return {
        "cases": cases,
        "end_fields": "n discrete no_inner_cut live dead D fused projection refill bits",
        "end": [
            x
            + [
                x[0] * x[-1] * comb(x[0] + 1, 2),
                x[0] * x[-1] * x[0],
                comb(x[0] + 1, 2) * (1 << x[0]),
                bits(x[-1]),
            ]
            for x in end[2:]
        ],
    }
