"""LX. Sharp relative height drift at any specified set of clock positions."""

from functools import cache
from itertools import combinations

from mpmath.ctx_iv import MPIntervalContext

from ..fiftynine.detune import LOG, ORD, PI, S
from .markedmotion import ledger, step
from .walkcells import save

D = 10**12


def rate(samples, intervals):
    # Approximate logarithms L/D with error at most 1/D. Round up each
    # edge (error at most 1/D more). Return the best loop and its choices.
    winner = None
    for start in samples[0]:
        table = {start: (0, [start[0]])}
        for m, current in enumerate([*samples[1:], [start]]):
            gap = 6 * intervals[m]
            nxt = {}
            for y in current:
                nxt[y] = min(
                    (max(v, (abs(y[1] - x[1]) + gap - 1) // gap), w + [y[0]])
                    for x, (v, w) in table.items()
                )
            table = nxt
        result = table[start][0], table[start][1][:-1]
        if winner is None or result < winner:
            winner = result
    return winner


def catalogue(iv):
    _, letters, _, values = ledger(iv, ORD)
    pi = iv.mpf([PI.lo, PI.hi]) / S
    L = iv.mpf([LOG.lo, LOG.hi]) / S
    factor = (pi + 2 * L) / (pi - 2 * L)

    @cache
    def rays(u, v):
        A = []
        for j in (-1, 0, 1):
            t = (abs(values[u] / values[v]) if u != v else iv.mpf(1)) * factor**j
            if t > 8 or t * 8 < 1:
                continue
            assert 1 < t * 8 and t < 8
            y = iv.ln(t) * D
            z = round(float(y.a))
            assert z - 1 < y < z + 1, (u, v, t, y, z)
            A.append((j, z))
        return A

    def panel(sites):
        gaps = [t - s for s, t in zip(sites, [*sites[1:], 12], strict=True)]
        groups = {}
        for u in letters:
            for d in (-1, 1):
                order = tuple(step(u, d * i) for i in sites)
                groups.setdefault(tuple(letters[k] for k in order), []).append(
                    (u, d, order)
                )
        best = {}
        for group in groups.values():
            for (u, s, U), (v, t, V) in combinations(group, 2):
                q = [rays(a, b) for a, b in zip(U, V, strict=True)]
                if not all(q):
                    continue
                score, pick = rate(q, gaps)
                item = (score, [*u, s, *v, t], pick)
                for mode in (
                    ["oriented"]
                    + (["word"] if u[0] != v[0] else [])
                    + (["positive"] if u[0] != v[0] and s == t == 1 else [])
                ):
                    if mode not in best or item < best[mode]:
                        best[mode] = item
        record = {}
        for k, (w, pair, pick) in best.items():
            value = iv.exp(iv.mpf([w - 2, w + 2]) / D) * 10**9
            l = int(value.a)
            if w <= 2:
                assert k == "oriented" and sites == [0, 6] and pair[:2] == pair[3:5]
                l = 10**9
            else:
                assert 10**9 < l and value < l + 1, (w, k, pair, l, value)
            record[k] = [l, pair, pick]
        return record

    return panel


def run():
    iv = MPIntervalContext()
    iv.dps = 35
    panel = catalogue(iv)
    return {
        "adjacent": [panel(list(range(r))) for r in range(2, 13)],
        "pairs": [panel([0, d]) for d in range(1, 7)],
    }


if __name__ == "__main__":
    save(run())
