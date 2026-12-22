"""Saturated fourteen-slot residual and the rank of the two removed terms."""

from .common import past
from ..thirtyeight.wires import line
from collections import Counter, defaultdict


def run(times, inputs):
    hist = Counter()
    examples = {}
    rows = []
    for A, panel in past(39, "wires"):
        chars = [tuple((-1) ** ((j & y).bit_count()) for j in A) for y in range(16)]
        for flag, pars, tests in panel:
            a, b, c, d = pars
            vals = [
                tuple(d * r - v * w for r, v in zip((x, y, z), pars))
                if flag
                else (b * x + a * y, d * z + c * w)
                for x, y, z, w in chars
            ]
            for mu, indices, block, odd, _, pairs in tests:
                if len(indices) != 2 or not pairs:
                    continue
                assert [i for i, t in enumerate(vals) if list(t) == mu] == indices
                G = defaultdict(list)
                for i, t in enumerate(vals):
                    v = tuple(x - y for x, y in zip(t, mu))
                    if any(v):
                        G[line(v)].append((i, v))
                bounds = []
                for direction, g in G.items():
                    n = len(g)
                    m = max(Counter(v for i, v in g).values())
                    # Contribution on this line is bounded both by complementary
                    # factor ranks and by deleting an equal-value block.
                    bounds.append([n, m, min(n // 2, n - m)])
                cap = sum(z for n, m, z in bounds)
                key = flag, cap
                hist[key] += 1
                examples.setdefault(
                    key, [A, pars, mu, indices, list(G.values()), bounds]
                )
                if cap >= 6:
                    rows.append([flag, A, pars, mu, indices, cap, bounds])
    return dict(
        counts=sorted(hist.items()),
        examples=[[k, v] for k, v in sorted(examples.items())],
        open=rows,
    )
