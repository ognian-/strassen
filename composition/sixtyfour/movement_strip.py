"""Price an invariant with real endpoint motion, all offsets and two fixed entries."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise

from ..sixtythree import movement_words as m
from ._write import emit

read = m.z.old.read
z = m.z
KEEP = (1, 3, 6, 10, 11, 19)


def expand(domain, delta):
    return [(a - delta, b + delta) for a, b in domain]


def lower(cells, dest, movement):
    src = expand(cells, -movement)
    R = m.allowed(expand(dest, movement))
    req, _ = m.compulsory(src, R)
    packed = []
    seen = set()
    for w in sorted(req, key=lambda v: (len(v), sorted(v))):
        if not w & seen:
            s, y = req[w]
            packed.append([s, y, sorted(w)])
            seen.update(w)
    return [len(req), len(packed), packed]


def limits(cells, charts):
    # Greatest uniform perturbation retaining each whole old chart.
    radius = Q(1)
    max_hi = 0
    min_lo = Q(2)
    for i, (l, h) in enumerate(cells):
        cover = sorted((Q(a), Q(b)) for k, _, a, b, *_ in charts if i == k)
        assert all(t < x for (a, x), (t, y) in pairwise(cover))
        radius = min(radius, l - cover[0][0], cover[-1][1] - h)
    for i, j, lo, hi, u, _, _, rank in charts:
        # Extrema throughout each forced parity prefix, in limiting height.
        l, h = Q(lo), Q(hi)
        for t in u:
            if t == "1":
                l *= 3
                h *= 3
            else:
                l -= 1
                h -= 1
            l /= 2
            h /= 2
            min_lo = min(min_lo, l)
            max_hi = max(max_hi, h)
        assert cells[j][0] < l < h < cells[j][1]
        radius = min(radius, l - cells[j][0], cells[j][1] - h)
    assert Q(1, 250) < min_lo < max_hi < Q("5.45") and radius > 0
    return [str(x) for x in (radius, min_lo, max_hi)]


def outputs(tails):
    ans = {}
    for i, (w, *_) in enumerate(tails):
        for v in range(512):
            y = sum((1 << j) * q for j, q in enumerate(w) if (v >> j) & 1) % 1024
            ans.setdefault(y, {})[i] = v
    return ans


@cache
def offsets(u, a, b, power):
    # All acceptable offsets at once for every geometric rival on this chart.
    n = len(u)
    x, t, *_ = z.library()[u]
    rivals = z.rivals(Q(a), Q(b), u)
    k = (1 << n) - 1
    V = 8 * power + 1
    import numpy as np

    cand = np.flatnonzero(z.weights(n) == t)
    for j, y, d in rivals:
        cand = cand[z.weights(j)[(cand + V * y) & ((1 << j) - 1)] < d]
    return frozenset((int(v) - V * x) & k for v in cand)


def transmit(charts):
    tables = outputs(read("observations_digits", 61)["tails"])
    groups = sorted(tables.items(), key=lambda z: (-len(set(z[1].values())), z[0]))
    hit = {}
    late = None
    for i, (_, _, a, b, u, *_) in sorted(enumerate(charts), key=lambda p: -p[1][5]):
        offsets.cache_clear()
        for y, row in groups[:12]:
            if late and len(hit) == 28:
                break
            if len(set(row.values())) < 2:
                continue
            if late is None and len(set(row.values())) < 7 and len(hit) == 28:
                break
            off = {h: offsets(u, a, b, v) for h, v in row.items()}
            assert all(off.values())
            for j, h in combinations(row, 2):
                if not off[j] & off[h]:
                    hit.setdefault((j, h), [i, y, row[j], row[h]])
            S = sorted(set(row.values()))
            if len(S) == 7 and late is None:
                sets = [offsets(u, a, b, v) for v in S]
                if all(not A & B for A, B in combinations(sets, 2)):
                    late = [i, y, S, [len(p) for p in sets]]
        if late and len(hit) == 28:
            break
    return {
        "early": [[j, k, *h] for (j, k), h in sorted(hit.items())],
        "late": late,
        "max": max(len(set(w.values())) for w in tables.values()),
    }


def run():
    data = read("movement_fifteen", 62)
    full = [(Q(a, m.D), Q(b, m.D)) for a, b in data["cells"]]
    cells = [full[i] for i in KEEP]
    starts = {row["sample"]["trail"][0][0] for row in data["entries"]}
    mandatory = lower(cells, full, Q(0))
    wider = lower(cells, cells, Q(1, 10000))
    print("disjoint", mandatory[:2], wider[:2], flush=True)

    def test(d):
        sources = expand(cells, d)
        R = m.allowed(expand(cells, -d))
        try:
            model, _ = m.compulsory(sources, R)
        except AssertionError as e:
            return [None, str(e)]
        selected = sorted(
            starts | set(m.solve([row for row in model if not row & starts]))
        )
        return [len(selected), selected]

    # Integer bisection. Every trial uses a whole perturbed strip,
    # including images after a change to the original heights.
    lo, hi = 0, 10000
    scale = 100000000
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        n, _ = test(Q(mid, scale))
        if n and n <= 33:
            lo = mid
        else:
            hi = mid
    delta = Q(lo, scale)
    count, words = test(delta)
    stop = test(Q(hi, scale))
    print("delta", str(delta), count, stop, flush=True)
    assert count == 33
    charts = m.certify(expand(cells, delta), words, m.allowed(expand(cells, -delta)))
    power = limits(cells, charts)
    print("intervals", len(charts), power, flush=True)
    roots = read("movement_entry", 58)["entrance"]["progressions"][-1][2]
    samples = []
    for row in data["entries"]:
        u, _, q = row["sample"]["trail"][0]
        assert cells[3][0] + delta < Q(row["height"]) < cells[3][1] - delta
        samples.append(m.prior.sample(row["entry"], roots[0][0], charts, (u, q), 32))
    channel = transmit(charts)
    print("channel", len(channel["early"]), channel["late"], flush=True)
    return {
        "mandatory": mandatory,
        "moving": wider,
        "movement": str(delta),
        "first_loss": stop,
        "margin": power,
        "menu": words,
        "charts": charts,
        "samples": samples,
        "channel": channel,
    }


if __name__ == "__main__":
    emit(run)
