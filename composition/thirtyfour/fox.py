"""Physical ambiguities at all residual punctures. Reprice signed amplitudes."""

from fractions import Fraction as F
from ..thirtytwo.rays import split, f, extra
from ..thirtythree.clocks import margins
from .common import get, past


def witness():
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    d, B = f.x.x.eliminate(
        list(map(list, zip(*(planes[0] + planes[1])))), list(range(6))
    )
    u = f.x.old.mv([-v[0] for v in B[:3]], planes[0])
    w = f.x.old.mv([v[0] for v in B[3:]], planes[1])
    assert min(u + w) > 0 and [b - a for a, b in zip(u, w)] == [d] + [0] * 5
    L = [d] * 3 + [0] * 3
    r = 1 + max(q // v for q, v in zip(L, u + w))
    y = [r * v - q for v, q in zip(w, L)]
    z = [r * v - q for v, q in zip(u, L)]
    assert min(y + z) > 0
    q = [
        sum(u[i] * y[j] - w[i] * z[j] for i, j in {(a - 1, b - 1), (b - 1, a - 1)})
        for a, b in f.x.f.MONOMIALS
    ]
    assert q == [d * d] * 3 + [0] * 18
    return [u, y, w, z, q]


def run(times, inputs):
    panel = get("net")
    seeds = past(32, "net")["supports"]
    bad = witness()
    other = [split(i, j) for i, j in [(0, 1), (1, 3)]]

    def bank(i, s):
        return f.bank() + extra(
            [(a, b, d) for (a, b, _), d in zip(seeds[i], s, strict=True)]
        )

    fails = []
    for i, signs, rows in get("exceptional"):
        if all(r[1] for r in rows):
            continue
        support = [k for k, v in enumerate(bank(i, signs)) if f.x.x.dot(v, bad[-1])]
        assert len(support) <= 4
        fails.append([i, signs, support])
    assert len(fails) == 40
    out = []
    for (i, s), *_ in panel["metrics"]:
        if len(out) == 44:
            break
        rows = bank(i, s)
        prices = []
        for u, y, w, z, q in [bad, *other]:
            a = [
                sum(u[i] * y[j] for i, j in {(a - 1, b - 1), (b - 1, a - 1)})
                for a, b in f.x.f.MONOMIALS
            ]
            b = [x - v for x, v in zip(a, q)]
            for ratio in [F(1, 2), F(1), F(2)]:
                v = sorted(
                    abs(f.x.x.dot(row, [x - ratio * t for x, t in zip(a, b)]))
                    for row in rows
                )
                prices.append(F(v[-5], v[-1]))
        out.append([i, s, str(min(prices)), prices.index(min(prices))])
    i, s, *_ = next(t for t in out if any(j < 0 for j in t[1]))
    a, b, _ = next(v for v, k in zip(seeds[i], s) if k < 0 and (v[0] - v[1]) % 3)
    contrast = (a % 3, b % 3)
    return dict(
        contrast=[i, s, contrast, margins(contrast)["simplex"]],
        witness=bad,
        failures=fails,
        finite=out,
        margin=margins()["simplex"],
    )
