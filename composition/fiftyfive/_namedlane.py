"""Literal prearranged calendars with physical lanes. Separate disclosure times."""

from functools import cache
from itertools import combinations, permutations

from ..fiftyfour.lanenames import orders
from ..fiftyfour.repairs import layout

ZERO = (0, 0, 0)
INF = (1000, 1000, 1000)


def add(cost, moved, mark):
    if cost[0] >= 1000:
        return INF
    n = moved.bit_count()
    return cost[0] + n, cost[1] + (moved & ~mark).bit_count(), max(cost[2], n)


def step(a, b, m):
    return sum(1 << j for j, (x, y) in enumerate(zip(a, b[:m], strict=True)) if x != y)


def prices(w, h, mix, plans=True, boundary=None):
    labels, _ = layout(mix)
    n = len(w)
    r = len(labels) - 1
    layers = []
    allorders = []
    active = ""
    for letter in w:
        if letter.islower():
            active = ""
        active = (active + letter)[-h:]
        layers.append(active.upper())
        allorders.append(orders(labels, active.upper()))

    def choices(t, dead):
        yield ()
        for date in range(t, n):
            for i in range(r):
                if not dead >> i & 1:
                    yield ((date, i),)

    @cache
    def legal(t, dead):
        return [q for q in allorders[t] if not any(dead >> i & 1 for i in q)]

    def shift(t, a, m, dead, code):
        if t == n - 1:
            return boundary.get(dead, ZERO) if boundary is not None else ZERO
        d = len(a) + 1 - len(layers[t + 1])
        return day(t + 1, a[d:], m >> d, dead, code)

    @cache
    def hit(t, p, m, dead, x, tail):
        best = INF
        remain = dead | 1 << x
        for q in legal(t, remain):
            b = step(p, q, len(p))
            c = add(shift(t, q, m | b, remain, tail), b, m)
            best = min(c[0], best[0]), min(c[1], best[1]), min(c[2], best[2])
        return best

    @cache
    def phase(t, p, m, dead, code):
        if isinstance(code, tuple):
            if code and code[0][0] == t:
                return hit(t, p, m, dead, code[0][1], code[1:])
            return shift(t, p, m, dead, code)
        worst = shift(t, p, m, dead, code)
        for i in range(r):
            if dead >> i & 1:
                continue
            outcomes = (
                choices(t + 1, dead | 1 << i)
                if code == "reveal"
                else (("hidden" if not dead else ()),)
            )
            for future in outcomes:
                c = hit(t, p, m, dead, i, future)
                worst = max(c[0], worst[0]), max(c[1], worst[1]), max(c[2], worst[2])
        return worst

    @cache
    def day(t, q, m, dead, code):
        best = INF
        for p in legal(t, dead):
            if not dead and q != p[:-1]:
                continue
            b = step(q, p, len(q))
            c = add(phase(t, p, m | b, dead, code), b, m)
            best = min(c[0], best[0]), min(c[1], best[1]), min(c[2], best[2])
            if boundary is None and best == ZERO:
                break
        return best

    def value(code):
        return day(0, (), 0, 0, code)

    def route(code, k):
        dead = m = 0
        q = ()
        path = []
        for t in range(n):
            bound = day(t, q, m, dead, code)[k]
            assert bound < 1000
            for p in legal(t, dead):
                if not dead and q != p[:-1]:
                    continue
                b = step(q, p, len(q))
                residual = phase(t, p, m | b, dead, code)
                if add(residual, b, m)[k] == bound:
                    break
            else:
                raise AssertionError
            m |= b
            branches = []
            if isinstance(code, tuple):
                if code and code[0][0] == t:
                    branches.append((code[0][1], code[1:]))
            else:
                for i in range(r):
                    if dead >> i & 1:
                        continue
                    future = (
                        choices(t + 1, dead | 1 << i)
                        if code == "reveal"
                        else (("hidden" if not dead else ()),)
                    )
                    branches.extend((i, f) for f in future)
            for i, f in branches:
                if hit(t, p, m, dead, i, f)[k] != residual[k]:
                    continue
                dead |= 1 << i
                code = f
                for z in legal(t, dead):
                    j = step(p, z, len(p))
                    if add(shift(t, z, m | j, dead, code), j, m)[k] == residual[k]:
                        break
                else:
                    raise AssertionError
                m |= j
                path.append([p, i, z])
                break
            else:
                assert shift(t, p, m, dead, code)[k] == residual[k]
                z = p
                path.append([z, None, z])
            if t + 1 < n:
                d = len(z) + 1 - len(layers[t + 1])
                q = z[d:]
                m >>= d
        return path

    if boundary is not None:
        out = {
            d: day(0, (), 0, d, "hidden" if d.bit_count() < 2 else ())
            for d in range(1 << r)
            if d.bit_count() <= 2
        }
        out[16] = value("reveal")
    else:
        out = [value("hidden"), value("reveal")]
    if plans and boundary is None:
        single = {k: value(k) for k in choices(0, 0)}
        rows = []
        for a, b in combinations(range(n), 2):
            for i, j in permutations(range(r), 2):
                k = ((a, i), (b, j))
                base = tuple(map(max, zip(single[k[:1]], single[k[1:]], strict=True)))
                rows.append([k, base, value(k)])
        out.extend([tuple(map(max, zip(*(t[2] for t in rows), strict=True))), rows])
        out.append(
            [
                [
                    route(code, k)
                    for code in (
                        "hidden",
                        "reveal",
                        max(rows, key=lambda y, k=k: y[2][k])[0],
                    )
                ]
                for k in range(3)
            ]
        )
    hit.cache_clear()
    legal.cache_clear()
    day.cache_clear()
    phase.cache_clear()
    return out
