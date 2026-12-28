"""When can a request or a marked path actually pay for the signed repair?"""

import json
from functools import cache
from itertools import combinations, product

import sympy as sp

from .. import jones_degree as jd
from ..fiftyfive.contingent import difference
from ..fiftyfive.rayjoins import SITES, fit
from ..fiftyfive.returndigits import reading, unit_powers
from ..fiftyfour.common import past
from ..fiftyfour.corrections import difference as evaluate
from ..liv_pilot.shells import index

REQUIRES = ("jointread",)


def jones():
    h, v, w = sp.Rational(1, 8), sp.Rational(1, 16), sp.Rational(1, 4)
    u = 1 + v
    q = (1 + u * u * (u * u - 1)) ** 2 - 1
    H = sp.sqrt(1 + 4 * q)
    p = h * v
    d = [(sp.sqrt(4 + (2 * (H + u * m) * p + p * p) / q) - 2) / 20 for m in (0, w)]
    assert 0 < d[0] < d[1]
    widths = []
    truth = []
    mag = 2 * p * u * w
    for i in range(8):
        a, b, c = int(i & 1 > 0), int(i & 2 > 0), int(i & 4 > 0)
        e = {
            jd.u: 1 + b * v,
            jd.x: 1 - a * h,
            jd.s: a * h / 9,
            jd.c: b * (H - 1) / u + a * h + c * w,
        }
        y = (1 + b * v) * c * w
        target = {
            6: a * h * (2 - h),
            7: -b * v * (2 + v),
            11: -y * (2 * (1 + b * (H - 1)) + y),
        }
        masks = []
        vals = []
        for z in [a * d[0], a * d[1]]:
            row = evaluate({**e, jd.d: z})
            assert not (row.keys() - target.keys())
            err = {s: sp.simplify(row.get(s, 0) - t) for s, t in target.items()}
            assert not err[6] and not err[7]
            masks.append(sorted(row))
            vals.append(sp.cancel(err[11] / mag))
        assert vals[0] == -int(i == 7) and vals[1] == int(i == 3)
        assert masks[0] == [s for s, g in zip([6, 7, 11], [a, b, c], strict=True) if g]
        widths.append(masks)
        truth.append([int(r) for r in vals])
    return {
        "magnitude": str(mag),
        "offers": list(map(str, d)),
        "errors": truth,
        "masks": widths,
    }


def project(values, axes, offset=0):
    return [
        values[offset + sum(1 << j for i, j in enumerate(axes) if s >> i & 1)]
        for s in range(1 << len(axes))
    ]


def gates(y):
    d = difference(y)
    coeff = [i for i, c in enumerate(d) if c & 1 and i + 1 < len(y)]
    g = [v ^ (sum(t & s == t for t in coeff) & 1) for s, v in enumerate(y)]
    assert g == [int(i + 1 == len(y)) for i in range(len(y))]
    return {"values": y, "lower": coeff, "top": d[-1], "literal": y == g}


def paths():
    output = []
    for normalized, extra in product([0, 1], repeat=2):
        missing = {3, 4, 5}
        for n in range(3, 10):
            width = n + extra
            mod = 1 << width
            phases = unit_powers(n)
            marks = [(j, j + 1) for j in range(n)]
            f = [
                reading(int(f"{x:0{n}b}"[::-1], 2), n, marks, phases)[0]
                for x in range(1 << n)
            ]
            q = 1 << n
            assert all((v - f[0]) % q == 0 for v in f)
            u = pow((f[1] - f[0]) // q, -1, mod) if normalized else 1
            g = [((v - f[0]) // q * u) % mod for v in f]
            weights = [g[1 << i] for i in range(n)]
            assert all(
                v == sum(w for j, w in enumerate(weights) if i >> j & 1) % mod
                for i, v in enumerate(g)
            )
            gray = [v ^ (v >> 1) for v in g]
            for k in sorted(missing):
                for axes in combinations(range(n), k):
                    hits = [
                        b
                        for b in range(width)
                        if difference(project([(v >> b) & 1 for v in gray], axes))[-1]
                        & 1
                    ]
                    if not hits:
                        continue
                    y = [(v >> hits[-1]) & 1 for v in gray]
                    raw = gates(project(y, axes))
                    out = {
                        "normalized": normalized,
                        "extra": extra,
                        "width": width,
                        "k": k,
                        "bit": hits[-1],
                        "weights": weights,
                        "axes": axes,
                        "raw": raw,
                    }
                    # Clamp any extra axis high. This is the literal transfer without lower corrections.
                    out["restrictions"] = [
                        project(y, A, sum(1 << i for i in axes if i not in A))
                        for A in combinations(axes, 3)
                    ]
                    output.append(out)
                    missing.remove(k)
                    break
            if not missing:
                break
        assert not missing
    return output


def reports(cuts):
    nodes = []
    values = []
    origin = index(0, 0)
    for r, c in enumerate(cuts, 5):
        for i, (dx, dy) in enumerate(SITES):
            x, y = r * dx, r * dy
            physical = index(x, y)
            assert (
                max(abs(x), abs(y)) == r
                and physical > origin
                and max(abs(x), abs(y)) <= 6
            )
            nodes.append(physical + 8 * r * (i < c))
            values.append(x * x * y)

    def take(z, t):
        return [v for i, v in enumerate(z) if t >> i & 1]

    assert len(set(nodes)) == len(nodes)
    table = [
        1 - int(fit(take(nodes, t), take(values, t), 4)[0])
        for t in range(1 << len(nodes))
    ]
    return nodes, table


def minimal(y):
    return tuple(
        s
        for s, c in enumerate(y)
        if c and all(not y[s ^ 1 << i] for i in range(s.bit_length()) if s >> i & 1)
    )


@cache
def probes(masks):
    # Fair independent request bits. Return minimax depth and separately the
    # optimal expected number multiplied by all 2^k settings of relevant bits.
    mask = 0
    for m in masks:
        mask |= m
    if not mask or not masks[0]:
        return 0, 0, [], []

    def branch(a):
        return tuple(sorted(w for w in set(a) if all(t == w or t & w != t for t in a)))

    rows = []
    for i in range(mask.bit_length()):
        if mask >> i & 1:
            b = 1 << i
            kids = [
                branch([m for m in masks if not m & b]),
                branch([m & ~b for m in masks]),
            ]
            depth = 1 + max(probes(k)[0] for k in kids)
            total = 1 << mask.bit_count()
            for k in kids:
                used = 0
                for m in k:
                    used |= m
                total += probes(k)[1] << (mask.bit_count() - 1 - used.bit_count())
            rows.append([depth, total, i])
    d, c, _ = map(min, zip(*rows, strict=True))
    return d, c, [i for a, b, i in rows if a == d], [i for a, b, i in rows if b == c]


def inside(table, j):
    m = j.bit_count()
    if m < 3:
        return 0
    successes = 0
    for I in combinations([i for i in range(j.bit_length()) if j >> i & 1], 3):
        g = project(table, I, j - sum(1 << i for i in I))
        assert g == [0] * 7 + [1]
        successes += 1
    return successes


def run(times, inputs):
    face = jones()
    cube = past(55, "contingent")["examples"][1]
    assert len({str(t["incoming"]) for t in cube["lists"]}) == 8
    assert cube["branch"] == [-r[0] for r in face["errors"]]
    assert cube["coefficients"][-1] == 1 and cube["coefficients"][7] == -1
    quartics = paths()

    def probe(y):
        j = all(not row[v] for row, v in zip(face["errors"], y, strict=True))
        b = [
            a[cube["controller"][v]]
            for a, v in zip(cube["actual_bills_by_rank"], y, strict=True)
        ]
        r = b == cube["bills"][8:]
        return [int(j), int(r), int(y == cube["branch"])]

    scores = []
    for row in quartics:
        row["working"] = [probe(y) for y in row["restrictions"]]
    for i in range(256):
        y = [(i >> s) & 1 for s in range(8)]
        scores.append(
            (
                i,
                max(
                    (t.bit_count() for t, c in enumerate(difference(y)) if c % 2),
                    default=0,
                ),
                *probe(y),
            )
        )
    minima = []
    for task in range(2, 5):
        used = [(d, i) for i, d, *_ in scores if scores[i][task]]
        n = min(used)[0]
        minima.append([len(used), n, [i for d, i in used if d == n]])
    assert probe(cube["branch"]) == [1, 1, 1]

    tab = json.loads((inputs / "jointread.json").read_text())["tests"][0]
    assert len({str(r[1]) for r in tab["rows"]}) == 32
    fees = []
    direct = []
    for n in [1, 2]:
        for cuts in product(range(5), repeat=n):
            x, T = reports(cuts)
            fail = minimal(T)
            support = 0
            for m in fail:
                support |= m
            terms = difference(T)
            assert all(
                (any(m & s == m for m in fail)) == bool(v) for s, v in enumerate(T)
            )
            cases = sum(inside(T, j) for j in fail)
            row = {
                "cuts": cuts,
                "labels": x,
                "support": support,
                "triggers": fail,
                "triple": cases,
                "depth": probes(fail),
                "top": terms[-1],
                "degree": max(i.bit_count() for i, c in enumerate(terms) if c),
            }
            if n == 1:
                read = {str(t[1]): T[i] for i, t in enumerate(tab["rows"])}
                assert [read[str(t[1])] for t in tab["rows"]] == T
                direct.append([[i for i, w in enumerate(T) if w], row])
            else:
                fees.append(row)
    probes.cache_clear()
    return {
        "signed": face,
        "path": quartics,
        "selectors": minima,
        "five": direct,
        "ten": fees,
    }
