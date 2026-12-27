"""Signed lag and ordered transport, calibrated on the historical geometric data."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise, product
from time import perf_counter

from ..fiftyfour.tripleprobe import census
from ..liv_pilot.flows import cyclic, lags, punctures, switches, velocities, winding
from ._ulamsites import rounded
from .ulamsigns import rational_power


def binning(d, w):
    if w == 0:
        return 0
    return ((d > 0) - (d < 0)) * ((abs(d) + w - 1) // w)


def groups(rows, key):
    out = defaultdict(list)
    for x, r in rows.items():
        out[key(r)].append(x)
    return list(out.values())


def separation(rows, side):
    classes = groups(rows, side)
    spectrum = Counter()
    witness = {}
    possible = 0
    for g in classes:
        D = {rows[t].full[1][1] for t in g}
        possible = max(possible, len(D))
        for t, u in combinations(g, 2):
            d = abs(rows[t].full[1][1] - rows[u].full[1][1])
            if d:
                spectrum[d] += 1
                witness.setdefault(d, [t, u])
    return {
        "symbols": possible,
        "first": witness.get(min(spectrum, default=0)),
        "gap_hist": sorted(spectrum.items()),
    }


def triples(rows):
    def public(r):
        return r.public, r.full[0][0], r.full[1][0]

    def wind(r, m):
        return tuple(v for j, v in enumerate(r.five) if m >> j & 1)

    avail = [0, 31] + [31 ^ (1 << j) for j in range(5)]
    report = {
        "gaps": [
            separation(rows, lambda r, m=m: (public(r), wind(r, m))) for m in avail
        ]
    }
    M = max(abs(r.full[1][1]) for r in rows.values())
    report["max_det"] = M
    for w in [0, 32, 16, 8, 4, 2, 1]:

        def key(r, w=w):
            return public(r), binning(r.full[1][1], w)

        G = groups(rows, key)
        symbols = {binning(r.full[1][1], w) for r in rows.values()}
        cond = [
            (len({key(rows[t])[1] for t in g}) - 1).bit_length()
            for g in groups(rows, public)
        ]
        C = [sum(len({wind(rows[t], m) for t in g}) for g in G) for m in range(32)]
        cost = min(m.bit_count() for m, c in enumerate(C) if c == C[31])
        required = [m for m, c in enumerate(C) if c == C[31] and m.bit_count() == cost]
        # One reported copy failure, including failures at physical duplicates.
        options = []
        for mult in product(range(3), repeat=5):
            n = sum(mult)
            A = sum(1 << j for j, z in enumerate(mult) if z)
            if C[A] != C[31]:
                continue
            if all(C[A ^ (1 << j)] == C[31] for j, z in enumerate(mult) if z == 1):
                options.append((n, mult))
        H = sum(len({rows[t].field for t in g}) for g in G)
        max_left = max(len(g) for g in G)
        assert w < 32 or symbols <= {-1, 0, 1}
        report[str(w)] = {
            "lag_prices": [
                (len(symbols) - 1).bit_length(),
                max(cond),
                sum(
                    len(g) * p for p, g in zip(cond, groups(rows, public), strict=True)
                ),
            ],
            "classes": [C[m] for m in avail],
            "worst": max_left,
            "field": H,
            "minimum": required,
            "one_loss": min(options),
        }
    return report


def integer_read(values, pairs):
    idx = sorted(range(len(values)), key=values.__getitem__)
    low, high = values[idx[0]], values[idx[-1]]

    def estimate(ps):
        diffs = [(abs(values[a] - values[b]), a, b) for a, b in ps]
        D, a, b = min(diffs)
        return [
            sum(values[u] == values[v] for u, v in pairs)
            if ps is pairs
            else len(set(values)),
            str(D),
            a,
            b,
        ]

    return {
        "range": [str(low), str(high)],
        "classes_adjacent_gap": estimate(pairwise(idx)),
        "tied_partners_gap": estimate(pairs),
    }


def binaryprice(values, pairs, bound):
    """Signed-independent offset, bins across [0,bound), all integer arithmetic."""
    assert min(values) >= 0 and max(values) < bound
    row = []
    for b in range(64):
        v = [(x << b) // bound for x in values]
        loss = sum(v[i] == v[j] for i, j in pairs)
        row.append([b, len(set(v)), loss])
        if row[-1][1] == len(v):
            break
    assert row[-1][1] == len(v)
    return row


def turns(k):
    spectra = defaultdict(list)
    unpadded = defaultdict(list)
    line = set()
    flow = set()
    winding_words = set()
    affine = []
    packed = []
    power = []
    J = []
    hamming = []
    for i, w in enumerate(product((-1, 1), repeat=k)):
        ids, parents, z = switches(w)
        x = [0]
        for j, h in enumerate(parents, 1):
            x.append(x[h] + ids[j] - ids[h])
        line.add(tuple(x))
        T = velocities(z)
        F = lags(T)
        spectra[F].append(i)
        unpadded[cyclic(F)].append(i)
        P = tuple((a, b) for a, b in pairwise(z))
        flow.add(tuple(sorted(P)))
        signs = tuple(2 * winding(z, p) + 1 for p in punctures(k))
        assert w == signs
        winding_words.add(signs)
        assert all(
            (((4 * j + 1, 0), (4 * j + 3, 2)) in P) == (s == 1) for j, s in enumerate(w)
        )
        J.append(sum((1 << min(j, k - 1 - j)) * s for j, s in enumerate(w)))

        def direct(t, T=T):
            # exact reduction modulo b^4=t, coefficients increasing by degree
            r = [0] * 4
            for dx, _ in T:
                r = [dx + t * r[-1], *r[:-1]]
            assert r[0] == r[3] == (t**k - 1) // (t - 1)
            assert r[1] + r[2] == 2 * r[0]
            return r[2] // 2

        a = direct(16)
        p = direct(2)
        assert p == i
        # The full product at b=2 gives the same scalar after offset and division.
        h = 0
        for dx, _ in T:
            h = 2 * h + dx
        assert h == 13 * ((16**k - 1) // 15) + 4 * a
        affine.append(a)
        packed.append(p)
        power.append(rational_power([complex(*q) for q in T] + [-4 * k + 0j], 4))
    pairs = [tuple(g) for g in spectra.values() if len(g) > 1]
    for i, j in pairs:
        assert J[i] == -J[j] != 0
        assert j == (2**k - 1) ^ int(f"{i:0{k}b}"[::-1], 2)
        hamming.append((i ^ j).bit_count())
    assert len(affine) == len(flow) == len(winding_words) == 1 << k
    assert len(line) == 1
    # Public unit [0,(11k)^2) normalization for chord power, safe by path length.
    scale = (11 * k) ** 2 * 17 ** (4 * k)
    V = {
        "integer": (affine, (16**k - 1) // 15 + 1),
        "algebraic": (packed, 1 << k),
        "angle": (power, scale),
    }
    out = {
        "full": [len(spectra), len(pairs)],
        "periodic": [len(unpadded), max(map(len, unpadded.values()))],
        "line": len(line),
        "winds": len(winding_words),
        "flows": len(flow),
        "distances": sorted(Counter(hamming).items()),
        "phase": integer_read(J, pairs),
        "angle_bound": str(scale),
    }
    for t, (X, B) in V.items():
        data = integer_read(X, pairs)
        data["uniform"] = binaryprice(X, pairs, B)
        gap = int(data["classes_adjacent_gap"][1])
        g = int(data["tied_partners_gap"][1])
        data["absolute_half_gap"] = [rounded(gap / (2 * B)), rounded(g / (2 * B))]
        data["adversarial_bits"] = [(2 * B // u).bit_length() for u in (gap, g)]
        out[t] = data
    return out


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    rows = census()
    result["charts"] = {mode: triples(data) for mode, data in rows.items()}
    times["charts"] = perf_counter() - stamp
    stamp = perf_counter()
    result["switches"] = turns(12)
    times["switches"] = perf_counter() - stamp
    return result
