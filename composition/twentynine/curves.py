"""Attained continuations, smooth affine lift and exact tangent comparisons."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..piecewise_rdic_pilot import solver
from .rdic import engine, reach


def run(times, inputs):
    rows, probes, opt = engine()
    keys = reach(rows, probes)

    def offers(k):
        for x, c, u, v, ts in probes(k):
            yield x, c, u, v, *ts

    menu, path, suffixes = solver(offers, opt, keys)

    @cache
    def lift(k, r, x, y, a, b):
        f, u, v = menu(k, r)[x]
        m = u if a else v
        g = menu(m, r - a)[y & m[0]][0]
        return f.need, f.spent + g.need

    def sign(n):
        return (n > 0) - (n < 0)

    @cache
    def measure(f, g, p, q, minimum, reserves):
        answer = Counter()
        z0 = minimum
        for scale in (1, 2):
            A = sum(1 << (scale * t) for t in p)
            B = sum(1 << (scale * t) for t in q)
            a, b = 1 << (scale * f.spent), 1 << (scale * g.spent)
            # d/dz log(Z): compare slopes by cross multiplication.
            pred = sign(a * B - b * A)
            for z in reserves:
                u, v = f.at(z), g.at(z)
                left = A + (a << (scale * z))
                right = B + (b << (scale * z))
                assert max(p) == f.need and max(q) == g.need
                if scale == 2:
                    assert (left.bit_length() - 1) // scale == u
                    assert (right.bit_length() - 1) // scale == v
                tag = str(1 << scale)
                answer[tag + "/observations"] += 1
                if u != v:
                    answer[tag + "/strict_wrong_or_tied"] += int(
                        sign(left - right) != sign(u - v)
                    )
                else:
                    answer[tag + "/tie_split"] += int(left != right)
                if z > z0 and f.need == g.need and u != v:
                    answer[tag + "/decided"] += 1
                    answer[tag + "/derivative_error"] += int(pred != sign(u - v))
        return answer

    counts = Counter()
    examples = {}
    for (k, i), bits in keys.items():
        for r, bs in enumerate(bits):
            if not bs:
                continue
            maxb = bs.bit_length() - 1
            first = sorted(x for x, (f, _, _) in menu(k, r).items() if f.need <= maxb)
            for x, y in combinations(first, 2):
                for a, b in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                    if a + b > r:
                        continue
                    l = path(k, r, x, y, a, b)
                    if not l or l[0].need > maxb:
                        continue
                    h = path(k, r, y, x, b, a)
                    if not h or h[0].need > maxb:
                        continue
                    f, end = l
                    g, other = h
                    assert other == end
                    group = str(a + b)
                    counts["cases/" + group] += 1
                    p = lift(k, r, x, y, a, b)
                    q = lift(k, r, y, x, b, a)
                    floor = opt(end, r - a - b)[0]
                    allz = suffixes(end, r - a - b)
                    zs = tuple(
                        sorted(z for z in allz if z <= maxb - min(f.spent, g.spent))
                    )
                    assert zs and zs[0] == floor
                    counts.update(measure(f, g, p, q, floor, zs))
                    if f == g:
                        continue
                    common = bs & (-1 << max(f.need, g.need))
                    for z in zs:
                        u, v = f.at(z), g.at(z)
                        hit = common & ((1 << max(u, v)) - (1 << min(u, v)))
                        if hit and (u - v) * (f.need - g.need) < 0:
                            counts["reversal/" + group] += 1
                            if group not in examples:
                                examples[group] = [
                                    i,
                                    k,
                                    r,
                                    (hit & -hit).bit_length() - 1,
                                    x,
                                    y,
                                    a,
                                    b,
                                    f,
                                    g,
                                    z,
                                    allz[z],
                                ]
                            break
    return dict(counts=dict(sorted(counts.items())), examples=examples)
