"""One more legal purchase after the installed literal binary openings."""

from fractions import Fraction
from functools import lru_cache
from itertools import product

from ..sixtyone import horizons_envelope as E
from ..sixtyone.horizons_flags import prune, small
from ._write import emit


def arm(data, index, old):
    A, T = E.ARMS[index]
    items = E.group(data, A)
    full = (1 << len(items)) - 1
    reject = sum(1 << j for j, (v, _) in enumerate(items) if not all(v))

    @lru_cache(None)
    def mass(h):
        return sum(items[i][1] for i in small(h))

    columns = [
        [sum(1 << j for j, (v, _) in enumerate(items) if v[i] == k) for k in range(5)]
        for i in range(7)
    ]
    flags = [
        (j, k, sum(columns[j][i + 1] for i in small(k)))
        for j in range(7)
        for k in range(1, 8)
    ]

    def hull(L):
        D = {(x, y): t for x, y, t in L}
        return [(x, y, D[x, y]) for x, y in prune(D)]

    @lru_cache(None)
    def tree(B, h, r):
        if not h & reject:
            return [(0, 0, "stop")]
        m = mass(h)
        choices = []
        if len(B) == 5:
            choices.append((0, m, "last"))
        else:
            for j in E.LATER:
                for x, y, p in tree((*B, j), h & ~columns[j][0], r):
                    choices.append((x, m + y, ["ordinary", j + 1, p]))
        if r == 1:
            for j in B:
                k = sum(
                    1 << a for a, G in enumerate(columns[j][1:]) if not h & reject & G
                )
                clean = sum(columns[j][1 + a] for a in small(k))
                if h & clean:
                    remaining = h & ~clean
                    pay = mass(remaining) + (
                        mass(remaining & ~columns[E.LATER[0]][0]) if len(B) == 4 else 0
                    )
                    choices.append((m, pay, [j + 1, k, "stop", "last"]))
        else:
            seen = set()
            for j, k, G in flags:
                if j not in B or not h & G or not h & ~G or min(h & G, h & ~G) in seen:
                    continue
                seen.add(min(h & G, h & ~G))
                for (u, v, p), (a, b, q) in product(
                    tree(B, h & G, r - 1), tree(B, h & ~G, r - 1)
                ):
                    choices.append((m + u + a, v + b, [j + 1, k, p, q]))
        return hull(choices)

    rows = []
    for mask in sorted({v[2] for v in old["hull"]}):
        yes = sum(
            1 << j
            for j, (v, w) in enumerate(items)
            if mask >> (4 * (v[T[0] - 1] - 1) + v[T[1] - 1] - 1) & 1
        )
        rows.extend(
            (x + u, y + v, [mask, p, q])
            for (x, y, p), (u, v, q) in product(tree(A, yes, 3), tree(A, full ^ yes, 3))
        )
    answer = hull(rows)
    assert min(y for x, y, t in answer) <= min(q[1] for q in old["hull"])
    tree.cache_clear()
    return answer


def run():
    data = E.old(56, "rankflag")["masses"]
    E.direct(data)
    old = E.old(61, "horizons_envelope")["arms"]
    W = [arm(data, i, u) for i, u in enumerate(old)]
    fronts = []
    for i, Q in enumerate(W):
        v = old[i]
        n = v["exposure"]
        for x, y, t in Q:
            fronts.append(
                (
                    Fraction(E.M * (v["baseline"] - y), n),
                    Fraction(E.M * x, n),
                    i,
                    x,
                    y,
                    t,
                )
            )
    lines = []
    for a, b, i, x, y, t in fronts:
        if any(c > a and d == b for c, d, *_ in fronts):
            continue
        lo = max([0] + [(c - a) / (d - b) for c, d, *_ in fronts if d > b])
        hi = min(((a - c) / (b - d) for c, d, *_ in fronts if d < b), default=None)
        if hi is None or lo < hi:
            lines.append([str(lo), str(hi), str(a), str(b), i, x, y, t])
    return {"fronts": [[[x, y, t[0]] for x, y, t in q] for q in W], "lines": lines}


if __name__ == "__main__":
    emit(run)
