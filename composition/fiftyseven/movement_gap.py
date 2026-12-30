"""One free site, one optional named deletion and arbitrary refills."""

import json
from collections import Counter
from functools import cache
from itertools import pairwise
from math import comb, factorial
from pathlib import Path

from ..fiftyfive.overwrite import alphabet, bits

BASE = Path(__file__).resolve().parents[2] / "artifacts"


def add(C, x, scale=1):
    for k, v in x.items():
        C[k] += v * scale


def product(a, b, scale):
    for (p, q), k in a.items():
        for (u, v), t in b.items():
            yield (p + u, q + v), k * t * scale


@cache
def block(d):
    # The first and last positions are in one marked source component.
    n = len(d) - 1
    if n == 1:
        return 1
    ans = 0
    for m in range(1 << (n - 2)):
        t = factorial(n) // factorial(2 + m.bit_count())
        marked = [1] + [i + 2 for i in range(n - 2) if m >> i & 1] + [n]
        for a, b in pairwise(marked):
            t //= factorial(b - a - 1)
            t *= sum(count(d[a:b]).values())
        ans += t
    return ans


@cache
def extend(d, left, right):
    C = Counter()
    for (p, q), w in count(d).items():
        for i in range(1, p + 1) if left else [p]:
            for j in range(1, q + 1) if right else [q]:
                C[i, j] += w
    return C


@cache
def before(d):
    # Leading gap, or remove one more marked block with alternating sign.
    n = len(d) - 1
    y = extend(d, False, True).copy()
    for i in range(1, n + 1):
        for k, w in product(prefix(d[: i + 1]), extend(d[i:], True, True), -comb(n, i)):
            y[k] += w
    assert min(y.values()) >= 0
    return +y


@cache
def prefix(d):
    n = len(d) - 1
    out = Counter()
    for i in range(n):
        add(out, before(d[: i + 1]), comb(n, i) * block(d[i:]))
    return out


@cache
def count(d):
    n = len(d) - 1
    if not n:
        return Counter({d[0]: 1})
    C = Counter()
    for i in range(1, n + 1):
        for k, w in product(prefix(d[: i + 1]), extend(d[i:], True, False), comb(n, i)):
            C[k] += w
    assert min(C.values()) >= 0
    return +C


def patterns(n, g):
    # At active gap i, options beyond its right end come from T_(i+1).
    # Opposite extensions into the same T stand two boundaries apart.
    seq = Counter({(0, (), ()): 1})
    for j in range(g + 2):
        new = Counter()
        for (k, p, q), w in seq.items():
            for t in range(n - 1 - g - k + 1):
                if j == g + 1 and k + t != n - 1 - g:
                    continue
                scale = w * comb(k + t, t)
                for (a, b), c in count(((1, 1),) * (t + 1)).items():
                    new[
                        k + t,
                        p + (a if j > 1 else 1,) if j else p,
                        q + (b if j < g else 1,) if j <= g else q,
                    ] += scale * c
        seq = new
    for (k, p, q), w in seq.items():
        yield tuple(zip(p, q, strict=True)), w * comb(n - 1, g)


def alive(n, g):
    return sum(w * sum(count(d).values()) for d, w in patterns(n, g))


def dead(n):
    # After one deletion, holes occur on an ordered set with a partition
    # into at least two consecutive blocks. Only tight run length matters.
    d = Counter({(0, 0, 0): 1})
    for j in range(n):
        nex = Counter()
        for (a, r, L), v in d.items():
            nex[a + 1, 0, L] += v
            nex[a, r + 1, max(L, r + 1)] += v
        d = nex
    return int(n >= 4) + sum(
        v * ((1 << (a - 1)) - 1) * sum(comb(n - 1, s) for s in range(2, min(n, L + 2)))
        for (a, r, L), v in d.items()
        if a >= 2
    )


def study(n):
    row = [alive(n, g) for g in range(n)]
    death = dead(n)
    D = sum(row) + death
    B = alphabet(n, n)
    l = B[1]
    end = json.loads((BASE / "campaign56/onedelete.json").read_text())["end"][n - 3]
    assert end[0] == n
    f = end[5]
    assert sum(count(((1, 1),) * (n + 1)).values()) == end[3]
    l0 = (n - 1) * D * l * l
    l1 = n * f * l
    # Compare only the different terms, discarding common installed tables.
    i0 = (n - 1) * D * bits(B[n - 2]) + l * B[n - 2] * bits(B[n - 1])
    i1 = l * D * bits(f) + n * f * bits(B[n - 1])
    return {
        "n": n,
        "live_by_gaps": row,
        "live": sum(row),
        "dead": death,
        "D": D,
        "widths": [bits(D), bits(f)],
        "lookup": [l0, l1],
        "installed_suffix": [i0, i1],
        "ordinary": B,
    }


def tiny(n):
    from itertools import combinations as choose
    from itertools import product as prod

    from ..fiftyfour._hall import slots
    from ..fiftyfour.hallcut import direct
    from ..fiftysix.onedelete import recover

    D = next(
        a["D"]
        for a in json.loads((BASE / "campaign56/onedelete.json").read_text())["cases"]
        if a["size"] == [n, n]
    )
    # Each entry is one ordinary refill language, expressed by its Hall profile.
    literals = list(slots(n))
    l = len(literals)
    D2 = [1, D[1]]
    for t in range(2, n + 1):
        bank = set()
        ordinary = {}

        def code(x, ordinary=ordinary):
            k = tuple(sorted(x))
            if k not in ordinary:
                ordinary[k] = direct(k, n, n)
            return ordinary[k]

        for x in prod(literals, repeat=t):
            single = tuple(code(x[:i] + x[i + 1 :]) for i in range(t))
            assert recover(single, t, n, n) == code(x)
            pairs = tuple(
                code(x[:i] + x[i + 1 : j] + x[j + 1 :]) for i, j in choose(range(t), 2)
            )
            if t >= 3:
                for i in range(t):
                    Q = [
                        c
                        for c, (j, k) in zip(pairs, choose(range(t), 2), strict=True)
                        if i in (j, k)
                    ]
                    assert recover(Q, t - 1, n, n) == single[i]
            bank.add(pairs if t >= 3 else single)
        D2.append(len(bank))
    # Pay two deletions as a single unordered request and refill the job list.
    B = alphabet(n, n)

    def cost(t):
        single = comb(t, 2) * D2[t] * l ** (n + 2 - t)
        install = l * bits(l) + sum(
            l * D2[i - 1] * bits(D2[i]) for i in range(2, t + 1)
        )
        install += comb(t, 2) * D2[t] * bits(B[t - 2])
        install += sum(l * B[i - 1] * bits(B[i]) for i in range(max(t - 1, 2), n + 1))
        return [single, install]

    return [n, D2, cost(n - 1), cost(n)]


def collect():
    old = json.loads((BASE / "campaign56/onedelete.json").read_text())["cases"]
    data = [study(n) for n in range(3, 13)]
    for case in old:
        n, m = case["size"]
        if m == n and n >= 3:
            u = data[n - 3]
            assert u["D"] == case["D"][-2]
            assert [u["live"], u["dead"]] == case["orbits_live_dead"][-2][1:]
            assert u["lookup"] == [z[1] for z in case["late"]]
            assert (
                u["installed_suffix"][1] - u["installed_suffix"][0]
                == case["late"][1][2] - case["late"][0][2]
            )
    return {"gaps": data, "two": [tiny(t) for t in (3, 4)]}


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))


def run(times, inputs):
    y = collect()
    for f in (count, extend, before, block, prefix):
        f.cache_clear()
    return y
