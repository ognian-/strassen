"""Price the terminal level of a synchronized shortcut block."""

from fractions import Fraction as Q
from functools import cache

from ..fiftysix import macroblocks as M
from .movement import read


@cache
def weights(m):
    if not m:
        return [0]
    q = weights(m - 1)
    return [
        (x & 1) + q[(3 * x + 1 if x & 1 else x) // 2 % len(q)]
        for x in range(2 * len(q))
    ]


def floor_drop(m, s, r):
    a, b, c = r
    d = 0
    while d < 17:
        # c * (s log_2(3)-m) >= (d+1)*(a log_2(3)-b)
        x, y = s * c - a * (d + 1), m * c - b * (d + 1)
        if 3 ** max(x, 0) * 2 ** max(-y, 0) < 2 ** max(y, 0) * 3 ** max(-x, 0):
            break
        d += 1
    return d


@cache
def rows(m, r, cap):
    return [
        (w, x, s - min(cap, floor_drop(m, s, r)), l, h)
        for w, x, _, l, h in M.offers()[m]
        if (s := w.count("1"))
    ]


def cover(r, cap):
    active = [(1, 0, M.D, M.TOP)]
    out = []
    for m in range(1, 18):
        step = 1 << (m - 1)
        pool = rows(m, r, cap)
        W = weights(m)
        tail = []

        def remove(v, p, l, h, pos, W=W, pool=pool, tail=tail):
            for i in range(pos, len(pool)):
                _, x, t, left, right = pool[i]
                if left >= h or right <= l or W[(v * x + p) % len(W)] < t:
                    continue
                if l < left:
                    remove(v, p, l, left, i + 1)
                if h <= right:
                    return
                l = right
            tail.append((v, p, l, h))

        for v, p, l, h in active:
            for z in (v,) if m in (1, 3) else (v, v + step):
                remove(z, p, l, h, 0)
                remove(z, p + step, l, h, 0)
        active = tail
        out.append(len(tail))
        if m == 15:
            pen = tail
        if len(tail) > 5000:
            return out, None, None
    return out, active, pen


RATE = (4, 5, 2)


def contact(k, p, h):
    """Necessary upper cover for one explicit free entrance of height approximately h."""
    V = 3**k
    ideal = h.numerator * V // h.denominator + V - 1
    R = ideal + (p - ideal) % 131072
    assert (
        0 < abs((R + 1 - V) * h.denominator - h.numerator * V) < 131072 * h.denominator
    )
    x = Q(R + 1 - V, V)
    out = []

    def visit(w, s, m, t, z, level):
        if z < Q(399, 100000) or z > Q(545, 100):
            return
        if (
            w.endswith("1")
            and Q(99999, 100000) <= z <= Q(9, 5)
            and 3 ** (40 * s) >= 1 << (40 * m + 3 * (s + m))
        ):
            d = s - t
            # positive iff strict improvement in the local coefficient
            lhs, rhs = 2 * s - 4 * d, 2 * m - 5 * d
            a, b = (
                3 ** max(lhs, 0) * 2 ** max(-rhs, 0),
                3 ** max(-lhs, 0) * 2 ** max(rhs, 0),
            )
            out.append([w, s, t, d, (a > b) - (a < b)])
        if m == 17:
            return
        for b in (1,) if w.endswith("0") else (1, 0):
            r, v = level
            c = (r ^ b) & 1
            q = (v * 3**c * pow(3, -b, 131072)) % 131072
            a = (r * 3**c + c - q * b) // 2
            visit(w + str(b), s + b, m + 1, t + c, (z * 3**b + b - 1) / 2, (a, q))

    visit("", 0, 0, 0, x, (p, V % 131072))
    return {
        "level": k,
        "v": V % 131072,
        "p": p,
        "h": str(h),
        "offset": R - ideal,
        "words": out,
    }


def signals(P):
    witnesses = []
    for v, z, l, h in P:
        W = sorted(
            (x, y, M.admitted(m, j, t, v, z))
            for m in (16, 17)
            for _, j, t, x, y in rows(m, RATE, 6)
            if x < h and y > l
        )
        failed = []
        for need in [15, 5, 10, 9, 6, 2, 4]:
            a = l
            for b, c, f in W:
                if f & need == need and b <= a:
                    a = max(c, a)
            if a < h:
                failed.append(need)
        assert not set(failed) & {9, 2, 4, *((5, 10) if M.raw_digit(v) else (9, 6))}
        if failed:
            witnesses.append([v, z, str(Q(l, M.D)), str(Q(h, M.D)), failed])
    return witnesses


def dates():
    from itertools import accumulate, combinations, product

    from ..fiftysix import hysteresis as H

    original = read("hysteresis")
    assert original["rotation"] == H.rotation()
    assert original["old_ninetyfour"] == H.old_controls()
    assert original["neutral"] == [H.neutral(c) for c in (1, 4, 16)]
    w = read("deadline", 55)["scales"][1]["word"]
    keys = {}
    for t in range(13):
        y = H.levels.direct("110" * t + w)
        assert y == [24 - t, 25 - t]
        keys[t] = y
    outcomes = []
    for rates in product(range(1, 4), repeat=4):
        t = list(accumulate(rates))
        x = [0, 44, 44]
        for a in rates:
            x = [0] + [
                min(j * a + max(x[b], 4 * (14 - j) + x[b - 1]) for j in range(4))
                for b in (1, 2)
            ]
        hits = sum(1 << j for j in t[:-1])
        outcomes.append([list(rates), t[-1], hits, x[2]])
    edges = {}
    for a, b in combinations(outcomes, 2):
        if a[1] == b[1] and a[3] != b[3]:
            edges.setdefault(a[2] ^ b[2], [a, b])
    good = []
    for k in range(10):
        for S in combinations(range(1, 10), k):
            m = sum(1 << q for q in S)
            if all(x & m for x in edges):
                good.append(list(S))
        if good:
            break
    oldmiss = [v for e, v in edges.items() if not e & ((1 << 2) | (1 << 6))]
    return {
        "pairs": list(keys.values()),
        "policies": good,
        "missed": len(oldmiss),
        "examples": oldmiss[:2],
        "obligations": len(edges),
        "guards": original["old_ninetyfour"],
    }


def directories():
    """With a fixed page bank, refit every record for a positive directory tariff."""
    from ..fiftysix import mixbank as A

    data = read("mixbank")
    W = A.groups()[0][2]
    base = next(
        r
        for r in data["policies"]
        if r["train"] == 2 and r["cap"] == 1488 and r["menu"] == "mixed"
    )
    P = {tuple(s) for s in base["pages"]}

    def walk(k, d):
        if k[:2] in P:
            return 1
        e = A.kids(k)
        if len(e) == 2 and d:
            return 1 + walk(e[int(d[0])], d[1:])
        return 1 + sum(walk(a, d) for a in e)

    walk = cache(walk)
    options = []
    for k, q in sorted(W.items()):
        if q < 2:
            continue
        n = walk(k, "")
        if n < 2:
            continue
        v, _, _, forks = A.tree(k)
        s = forks[-1][0] if forks else ""
        choices = [((35 + (3 ** k[0]).bit_length() + 7) // 8, 0, 1)]
        for t in (5, 6):
            w = s[: 8 * t - 35]
            if len(w) > max(0, 8 * t - 43):
                choices.append((t, int("1" + w, 2), walk(k, w)))
        if any(q * (n - c) > n for _, _, c in choices):
            options.append((k, q, n, v, choices))
    size = A.OVERHEAD + 8 * ((sum((3**m).bit_length() * 3**s for m, s in P) + 7) // 8)
    basecost = A.price(W, P, [])[-1]
    result = []
    for cap in (1424, 1488):
        limit = (cap - size) // 8
        for rebuild in (False, True):
            for price in range(10):
                best = [(0, ())] * (limit + 1)
                for k, q, n, v, C in options:
                    charge = n if rebuild else v
                    for j in reversed(range(5, limit + 1)):
                        for t, a, c in C:
                            if j < t:
                                continue
                            gain = q * (n - c - price) - charge
                            if gain > 0:
                                g, w = best[j - t]
                                best[j] = max(best[j], (g + gain, w + ((*k, a),)))
                g, w = best[-1]
                built, vis, hits, _, b = A.price(W, P, w)
                credit = (
                    sum(A.tree(k[:3])[0] - walk(k[:3], "") for k in w) if rebuild else 0
                )
                assert basecost - g == b + price * hits - credit
                if not (price or rebuild):
                    assert b == next(
                        r["bills"][-1][-1]
                        for r in data["policies"]
                        if r["train"] == 2 and r["cap"] == cap and r["menu"] == "mixed"
                    )
                result.append(
                    [cap, rebuild, price, basecost - g, built - credit, vis, hits, w]
                )
    assert len(W) == 2580 and sum(W.values()) == 17986
    return {
        "page_bill": basecost,
        "page_bits": size,
        "candidates": len(options),
        "rows": result,
    }


def run(times, inputs):
    z, R, P = cover(RATE, 6)
    assert not R
    a, b, _ = cover(RATE, 5)
    assert len(b) == 1 and b[0][:2] == (124105, 68631)
    C = contact(7026, 68631, Q("1.746"))
    E = contact(24946, 64535, Q("1.755"))
    assert [w[:4] for w in C["words"] if w[-1] >= 0] == [["0111011111101111", 13, 7, 6]]
    assert [w[:4] for w in E["words"] if w[-1] >= 0] == [["0111011111", 8, 4, 4]]
    assert all(w[-1] <= 0 for w in E["words"])
    witness = signals(P)
    old = read("macroblocks")
    assert witness == old["rights"]
    assert old["direct"][:2] == [9298, 5823]
    assert len(old["impossible"]) >= 2
    from math import log2

    r = 2 * log2(3) - 2.5
    u = 4 * log2(3) / 107
    eta = (u + u / r * log2(9 / 8)) / (1 + 5 * u / r)
    return {
        "level6": z,
        "level5": a,
        "sharp": [C, E],
        "signals": witness,
        "price": [r, (127 / 4) / r, eta],
        "date": dates(),
        "directory": directories(),
    }
