"""Price summary refresh before any posted value or raw input is revealed."""

from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fiftyfour._refresh import curves, groups
from ..fiftyfour.common import past
from ._registercpp import native

G = tuple(i for i in range(16) if 2 <= i.bit_count() <= 3)


def catches(post, S):
    return [g for g in G if not (post ^ g) & ~S and (post ^ g).bit_count() <= 1]


@cache
def roots(S, counts, exposed):
    # For each possible return record the summaries compatible at all / still
    # allowed one wrong answer. Collapse repeated equivalent roots.
    cuts = set()
    for post in range(1, 16):
        replies = defaultdict(int)
        for g in catches(post, S):
            v = 0
            for i, k in enumerate(counts):
                v = (v << k) | ((g >> i) & 1) * ((1 << k) - 1)
            replies[v] |= 1 << g
        ex = defaultdict(int)
        if exposed:
            for v, y in replies.items():
                for j in range(sum(counts)):
                    ex[v ^ (1 << j)] |= y
        for v in set(ex) | set(replies):
            x, u = replies[v] | ex[v], replies[v]
            cuts.add((x, u))
    return frozenset(cuts)


def menus():
    cases = {}
    for exposed in (False, True):
        for S in range(1, 16):
            for counts in product(range(4 if exposed else 2), repeat=4):
                if any(c and not (S >> i & 1) for i, c in enumerate(counts)):
                    continue
                cases[exposed, S, counts] = roots(S, counts, exposed)
    return cases


def package(rows, cases):
    R = sorted(set.union(*(set(v) for v in cases.values())))
    need = {}
    for x, u in R:
        post = next(
            p
            for p in range(1, 16)
            if all((g ^ p).bit_count() <= 1 for g in G if x >> g & 1)
        )
        need.setdefault(post, []).append((x, u))
    raw = []
    for unit in (True, False):
        for post, sets in sorted(need.items()):
            v = [
                (w, m if unit else 1 << b, groups(w))
                for w, b, m in rows
                if (groups(w) ^ post).bit_count() <= 1
            ]
            assert len(v) <= 192
            raw.append(f"{len(v)} {3 if unit else 2} {len(sets)}")
            raw.extend(f"{w} {a}" for w, a, g in v)
            raw.append(" ".join(str(g) for w, a, g in v))
            raw.extend(f"{x} {u}" for x, u in sets)
    return "\n".join(raw) + "\n", len(R)


def curve(D, cases, safe):
    fronts = {}
    for S in range(1, 16):
        by = {}
        for (exposed, K, z), pairs in cases.items():
            if exposed == safe or K != S:
                continue
            worst = max(D[row] for row in pairs)
            y = sum(z)
            if y not in by or by[y][0] > worst:
                by[y] = worst, z
        fronts[S] = [
            (a, *by[a])
            for a in sorted(by)
            if by[a][0] < min((b[0] for t, b in by.items() if t < a), default=100)
        ]
    return fronts


def code(allowed):
    # Compare no indication, one binary cut up to complement and full location.
    if 15 in allowed:
        return (0, 0, 15)
    for i in range(1, 8):
        if i in allowed and 15 - i in allowed:
            return (1, 2 if {7, 11, 13, 14} <= allowed else 3, i)
    assert all(v.bit_count() == 1 for v in allowed)
    return (2, 5, 0) if all(i in allowed for i in (1, 2, 4, 8)) else (-1, -1, 0)


def regions(fronts, safe, unit, single):
    profile = curves(safe, unit)
    lines = {(a, b) for x, a, b in profile}
    data = {
        S: [(c, n) for n, c, _ in v if not single or n <= 1] for S, v in fronts.items()
    }
    for v in data.values():
        lines.update(v)
    cuts = sorted(
        {Q(0)}
        | {Q(b - a, i - j) for a, i in lines for b, j in lines if i > j and b > a}
    )

    def price(p):
        a, b = [(a, b) for x, a, b in profile if x <= p][-1]
        ok = {S for S, v in data.items() if min(y + t * p for y, t in v) <= a + b * p}
        assert all(x in ok for y in ok for x in range(1, 16) if x & y == x)
        return code(ok)

    spans = []
    for x, t in zip(cuts, cuts[1:] + [cuts[-1] + 1], strict=True):
        here = price(x)
        right = price((x + t) / 2)
        if not spans or spans[-1][-1] != here or here != right:
            spans.append((str(x), here, right))
    return spans


def run(times, inputs):
    rows = past(54, "hubreads")["masks"]
    assert len(rows) == 336 and {m for w, b, m in rows} == {3, 5, 6, 7}
    cases = menus()
    raw, n = package(rows, cases)
    scores = [list(map(int, z.split())) for z in native("stalerows", [], raw)]
    assert len(scores) == 2 * n
    paid = []
    for offset, unit in ((0, True), (n, False)):
        D = {(x, u): d for x, u, d, t in scores[offset : offset + n]}
        assert len(D) == n
        for safe in (True, False):
            fronts = curve(D, cases, safe)
            paid.append(
                {
                    "verified": safe,
                    "unit": unit,
                    "costs": {str(k): v for k, v in fronts.items()},
                    "batch": regions(fronts, safe, unit, False),
                    "one": regions(fronts, safe, unit, True),
                }
            )
    return {
        "roots": n,
        "menus": len(cases),
        "histories": sum(z[-1] for z in scores),
        "curves": paid,
        "raw": scores,
    }
